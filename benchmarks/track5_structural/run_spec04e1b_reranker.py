"""Offline frozen-pool reranking with durable atomic checkpoints."""
import fcntl
import json
import os
from pathlib import Path
import resource
import subprocess
import tempfile
from time import perf_counter

from build_isolated_index import HERE, ROOT, file_hash, fingerprint
from run_spec04e1 import MODEL_FILES, SNAPSHOT, fuse
from run_spec04e_preflight import preflight
from run_spec03c import GOLD, context, inputs, read_rows, score, sha
from run_spec03d import TRACE


def atomic_write(path, value):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=path.name + ".", delete=False) as out:
        temporary = Path(out.name)
        try:
            os.fchmod(out.fileno(), 0o644)
            json.dump(value, out, ensure_ascii=False, allow_nan=False)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
            os.replace(temporary, path)
            directory = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    model_hashes = {name: file_hash((SNAPSHOT / name).resolve(strict=True)) for name in MODEL_FILES}
    preflight()
    _, chunks, qrels = inputs()
    rows = read_rows(TRACE.read_bytes())
    gold_rows = read_rows(subprocess.check_output(["git", "show", f"HEAD:{GOLD}"], cwd=ROOT))
    questions = {row["candidate_id"]: row["evaluation_content"]["question"] for row in gold_rows}
    for row in rows:
        quota, top = fuse(row["hybrid100"], row["onnx100"], row["character800"])
        if quota != row["quota100"] or top != row["final"]["top10"]:
            raise ValueError("Frozen fusion replay differs")
        if sha(context(top, chunks).encode()) != row["context_sha256"]:
            raise ValueError("Frozen Context replay differs")
    checkpoint = HERE / "spec04e1b_reranker_checkpoint.json"
    identity = dict(trace_sha256=sha(TRACE.read_bytes()), model_sha256=model_hashes,
                    runner_sha256=sha(Path(__file__).read_bytes()), torch=torch.__version__)
    saved = (json.loads(checkpoint.read_bytes()) if checkpoint.exists()
             else dict(identity=identity, rows=[], warmup_ms=[]))
    if saved["identity"] != identity:
        raise ValueError("Checkpoint identity differs")
    observations = saved["rows"]
    if len(observations) > len(rows):
        raise ValueError("Checkpoint exceeds locked cohort")
    for row, previous in zip(rows, observations):
        key = row["candidate_id"]
        if (previous["candidate_id"] != key or set(previous["reranked"]) != set(row["hybrid100"])
                or len(previous["reranked"]) != 100):
            raise ValueError("Checkpoint candidate identity differs")
        _, top = fuse(row["hybrid100"], previous["reranked"], row["character800"])
        if (previous["final"] != top or previous["metrics"] != score(top, qrels[key][0])
                or previous["context_sha256"] != sha(context(top, chunks).encode())):
            raise ValueError("Checkpoint result differs")
    if len(observations) == len(rows):
        return
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    start = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(SNAPSHOT, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(
        SNAPSHOT, local_files_only=True, use_safetensors=True).eval()
    startup_ms = (perf_counter() - start) * 1000
    print(f"Loaded local model in {startup_ms:.1f} ms", flush=True)

    def evaluate(row):
        key = row["candidate_id"]
        question = questions[key]
        gold, question_hash = qrels[key]
        if sha(question.encode()) != question_hash:
            raise ValueError("Question identity mismatch")
        start = perf_counter()
        hybrid = row["hybrid100"]
        pair_scores = {}
        with torch.inference_mode():
            for offset in range(0, len(hybrid), 4):
                batch = hybrid[offset:offset + 4]
                tokens = tokenizer([question] * len(batch), [chunks[cid]["content"] for cid in batch],
                                   padding=True, truncation=True, max_length=512, return_tensors="pt")
                values = model(**tokens).logits.reshape(-1)
                if len(values) != len(batch) or not torch.isfinite(values).all():
                    raise ValueError("Invalid reranker scores")
                pair_scores.update(zip(batch, map(float, values), strict=True))
        reranked = sorted(hybrid, key=lambda cid: (-pair_scores[cid], cid))
        _, top = fuse(hybrid, reranked, row["character800"])
        context_hash = sha(context(top, chunks).encode())
        total_ms = (perf_counter() - start) * 1000
        return dict(candidate_id=key, final=top, reranked=reranked,
                    context_sha256=context_hash, metrics=score(top, gold), total_ms=total_ms,
                    peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1_000_000)

    saved["warmup_ms"].append(evaluate(rows[0])["total_ms"])
    atomic_write(checkpoint, saved)
    for row in rows[len(observations):]:
        result = evaluate(row)
        observations.append(result)
        atomic_write(checkpoint, saved)
        print(f"{len(observations)}/{len(rows)} {result['total_ms']:.1f} ms committed", flush=True)


if __name__ == "__main__":
    with (HERE / "run_spec04e1b_reranker.py").open("rb") as runner:
        fcntl.flock(runner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        main()
