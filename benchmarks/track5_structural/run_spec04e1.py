"""Offline reranker replay on the ordered clean Frozen V4 Hybrid100."""
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import subprocess
from time import perf_counter

from build_isolated_index import HERE, ROOT, fingerprint, file_hash
from run_spec04e_preflight import preflight
from run_spec03c import GOLD, canonical, context, inputs, read_rows, score, sha, statistics_ms
from run_spec03d import TRACE

CACHE = ROOT / "artifacts/phase2/quality_improvement/NB22E.C055"
REVISION = "953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e"
SNAPSHOT = Path.home() / ".cache/huggingface/hub/models--BAAI--bge-reranker-v2-m3/snapshots" / REVISION
MODEL_FILES = ("config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "sentencepiece.bpe.model", "model.safetensors")


def cache_metadata():
    records = {}
    for path in sorted(CACHE.rglob("*")):
        info = path.lstat()
        if stat.S_ISREG(info.st_mode):
            records[str(path.relative_to(CACHE))] = (
                stat.S_IMODE(info.st_mode), info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        elif not stat.S_ISDIR(info.st_mode):
            raise ValueError("Unexpected C055 file type")
    return records


def fuse(hybrid, reranked, character):
    hr = {cid: i for i, cid in enumerate(hybrid, 1)}
    lr = {cid: i for i, cid in enumerate(reranked, 1)}
    derived = sorted(hybrid, key=lambda cid: (-(0.75 / (10 + lr[cid]) + 0.25 / (10 + hr[cid])), cid))
    first = []
    newcomer_used = False
    for cid in derived:
        if hr[cid] > 50:
            if newcomer_used:
                continue
            newcomer_used = True
        first.append(cid)
        if len(first) == 10:
            break
    selected = set(first)
    quota = first + [cid for cid in derived if cid not in selected]
    scores = defaultdict(float)
    for order, weight in ((quota, 0.75), (character, 0.25)):
        for rank, cid in enumerate(order, 1):
            scores[cid] += weight / (10 + rank)
    return quota, sorted(scores, key=lambda cid: (-scores[cid], cid))[:10]


def main():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    cache_before = cache_metadata()
    protected_before = fingerprint()
    model_hashes = {name: file_hash((SNAPSHOT / name).resolve(strict=True)) for name in MODEL_FILES}
    control = preflight()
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

    warmup = evaluate(rows[0])
    print(f"Warmup {warmup['total_ms']:.1f} ms", flush=True)
    observations = []
    for row in rows:
        result = evaluate(row)
        observations.append(result)
        print(f"{len(observations)}/{len(rows)} {result['total_ms']:.1f} ms", flush=True)
    control_metrics = control["control_n100"]
    keys = control_metrics["final"]
    from statistics import mean
    metrics = {key: mean(row["metrics"][key] for row in observations) for key in keys}
    healthy_drops = [new["candidate_id"] for old, new in zip(rows, observations, strict=True)
                     if old["final"]["metrics"]["Recall@10"] == 1 and new["metrics"]["Recall@10"] < 1]
    new_tops = {row["candidate_id"]: set(row["final"]) for row in observations}

    def recovered(pairs):
        return sum(pair["chunk_id"] in new_tops[pair["candidate_id"]] for pair in pairs)

    audit = json.loads((TRACE.parent / "spec03d_coverage_audit.json").read_text())
    outside = audit["outside_pairs"]
    cache_after = cache_metadata()
    protected_after = fingerprint()
    if cache_before != cache_after or protected_before != protected_after:
        raise ValueError("Read-only input changed")
    passing = not healthy_drops and metrics["Recall@10"] > control_metrics["final"]["Recall@10"]
    result = dict(
        spec="SPEC-04E-1", paid_api_calls=0, verdict="HOLD_BASELINE",
        control_n100=control_metrics,
        part_a=dict(status="BLOCKED_0600", collection=None, metrics=None, chunk_count_verified=None,
                    dimension_verified=None, query_coverage={str(n): None for n in (100, 299, 399)}),
        part_b=dict(status="COMPLETE", revision=REVISION, framework=f"PyTorch {torch.__version__} CPU FP32",
                    model_sha256=model_hashes, batch_size=4, max_length=512, threads=4,
                    hybrid100=control_metrics["hybrid100_recall"], final=metrics, healthy_n=59,
                    healthy_drops=healthy_drops, initial_slice_recovered=recovered(control["slice"]["initial_misses"]),
                    final_slice_recovered=recovered(control["slice"]["final_misses"]),
                    outside_channel_slice_recovered=recovered(outside),
                    initial_slice_n=40, final_slice_n=28, outside_channel_slice_n=len(outside),
                    latency_scope="Frozen rank replay from pair tokenization through Context hash",
                    latency_ms=statistics_ms([row["total_ms"] for row in observations]),
                    peak_rss_mb=max(row["peak_rss_mb"] for row in observations),
                    startup_ms=startup_ms, warmup_ms=warmup["total_ms"], rows=observations),
        validation=dict(passed_n100_gate=passing, n299=None, n399=None, healthy_n399=212,
                        reason="C055 coverage on disjoint questions is unverified" if passing else "N=100 gate failed"),
        cleanup=dict(isolated_collection_created=False, isolated_scratch_created=False,
                     reference_hashes_before=protected_before, reference_hashes_after=protected_after,
                     reference_hashes_matching=len(protected_before),
                     c055_metadata_files=len(cache_before),
                     c055_0600_files=sum(record[0] == 0o600 for record in cache_before.values()),
                     c055_metadata_sha256_before=hashlib.sha256(canonical(cache_before)).hexdigest(),
                     c055_metadata_sha256_after=hashlib.sha256(canonical(cache_after)).hexdigest(),
                     c055_file_content_hashes_verified=0))
    (HERE / "spec04e1_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
