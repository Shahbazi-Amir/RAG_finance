"""Run the SHA-pinned NB23 private V4 retrieval and context path offline."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
import math
import os
from pathlib import Path
import platform
import shlex
import statistics
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "_RAG_finance_NB22E_v4_outputs"
ENGINE = ROOT.parent / (
    "_RAG_finance_NB23_speed_quality_outputs/"
    "NB23_PERF_CACHE01_TRIGRAM_PRIVATE_V4/private_char_cache_engine.py"
)
ENGINE_SHA = "91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e"
C056_SHA = "ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22"
C011_SHA = "a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80"
BASE_SHA = "1e43edcab922f143e2314f171f641f6235330e6a"
CUTS = (1, 3, 5, 10)
# Boundaries in the verified retrieve_context body, in execution order.
BOUNDARIES = {
    '    embedder = _d08_worker_state["embedder"]': "embedding",
    '    dense_path = root / "data/phase2/index/dense_index_v1/qdrant"': "dense",
    '    digit_map = str.maketrans(': "preprocess",
    '    documents = list(rows(docs_path))': "sparse",
    '    fused = collections.defaultdict(float)': "hybrid_fusion",
    '    tokenizer = _d08_worker_state["tokenizer"]': "rerank",
    '    char_scores = collections.defaultdict(float)': "char",
    '    final_scores = collections.defaultdict(float)': "char_fusion",
    '    context_parts = []': "context_build",
    '    receipt = {': None,
}
RETRIEVAL = ("dense", "sparse", "hybrid_fusion", "char", "char_fusion")
STAGES = (*[name for name in BOUNDARIES.values() if name], "retrieval",
          "llm_total", "llm_ttft", "total", "unaccounted")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return raw


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def jsonl(raw):
    return map(json.loads, raw.splitlines())


def unique_index(rows):
    result = {}
    for row in rows:
        key = row["candidate_id"]
        if key in result:
            raise ValueError(f"Duplicate candidate {key}")
        result[key] = row
    return result


def load_dataset():
    receipt = ROOT / (
        "reports/phase2/release/NB22.C056.retrieval_verification/"
        f"C056.independent_retrieval_metric_verification.{C056_SHA}.json"
    )
    verified = json.loads(pinned(receipt, C056_SHA))
    pins = verified["input_file_receipts"]
    golden = unique_index(jsonl(pinned(ROOT / pins["golden"]["path"],
                                      pins["golden"]["file_bytes_sha256"])))
    split = unique_index(verified["per_query_results"])
    if golden.keys() != split.keys():
        raise ValueError("C056 split membership and Golden Set differ")
    counts = dict(Counter(row["split"] for row in split.values()))
    if counts != verified["split_counts"]:
        raise ValueError("C056 split counts differ")
    locators = defaultdict(set)
    for chunk in jsonl(pinned(ROOT / pins["chunks"]["path"],
                              pins["chunks"]["file_bytes_sha256"])):
        for member in chunk["member_locators"]:
            locators[canonical(member["locator"])].add(chunk["chunk_id"])
    digest = hashlib.sha256()
    development = []
    for key, row in sorted(golden.items()):
        relevant = set().union(*(locators[canonical(e["source_locator"])]
                                 for e in row["evidence_locators"]))
        if not relevant or len(relevant) != split[key]["relevant_chunk_count"]:
            raise ValueError(f"Invalid C056 gold mapping for {key}")
        encoded = canonical({"candidate_id": key, "relevant_chunk_ids": sorted(relevant)})
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
        if split[key]["split"] == "development":
            development.append((key, row["evaluation_content"]["question"], relevant))
    if digest.hexdigest() != verified["gold_mapping"]["recomputed_sha256"]:
        raise ValueError("C056 logical gold mapping changed")
    if any(not isinstance(q, str) or not q.strip() for _, q, _ in development):
        raise ValueError("Missing development question")
    return development, {
        "golden": pins["golden"],
        "split_receipt": {"path": str(receipt.relative_to(ROOT)), "sha256": C056_SHA},
        "split_counts": counts,
        "split": "development",
        "development_ids_sha256": sha(canonical([key for key, _, _ in development])),
        "gold_mapping_sha256": digest.hexdigest(),
        "question_field": "evaluation_content.question",
        "source_has_split_field": any("split" in row for row in golden.values()),
    }


def select_locked_queries(dataset, path):
    lock = json.loads(path.read_bytes())
    ids = lock["candidate_ids"]
    if (len(ids) != 100 or len(set(ids)) != 100
            or sha(canonical(ids)) != lock["candidate_ids_sha256"]):
        raise ValueError("Invalid ordered 100-query lock")
    index = {row[0]: row for row in dataset}
    return [index[key] for key in ids]


def load_engine():
    source = pinned(ENGINE, ENGINE_SHA)
    namespace = {"__name__": "baseline_nb23_v4"}
    exec(compile(source, str(ENGINE), "exec"), namespace)
    # Qdrant writes a lock to its private clone. Keep that clone in system scratch.
    namespace["tempfile"] = SimpleNamespace(
        TemporaryDirectory=lambda *, prefix, dir: tempfile.TemporaryDirectory(
            prefix=prefix, dir="/private/tmp" if sys.platform == "darwin" else "/tmp"
        )
    )
    namespace["print"] = lambda *args, **kwargs: None
    retrieve = namespace["retrieve_context"]
    lines = {}
    for marker, name in BOUNDARIES.items():
        matches = [i for i, line in enumerate(source.decode().splitlines(), 1)
                   if line.startswith(marker)]
        if len(matches) != 1:
            raise ValueError(f"Timing boundary must be unique: {marker}")
        lines[matches[0]] = name
    return namespace, retrieve, lines


def measure(retrieve, lines, question):
    stages = {}
    current = None
    boundary_time = None

    def trace_line(frame, event, arg):
        nonlocal current, boundary_time
        if event == "line" and frame.f_lineno in lines:
            now = time.perf_counter()
            if current is not None:
                stages[current] = (now - boundary_time) * 1000
            current = lines[frame.f_lineno]
            boundary_time = now
        return trace_line

    def trace_call(frame, event, arg):
        if event == "call" and frame.f_code is retrieve.__code__:
            return trace_line
        return None

    previous = sys.gettrace()
    sys.settrace(trace_call)
    try:
        started = time.perf_counter()
        result = retrieve(ROOT, OUT, question)
        total = (time.perf_counter() - started) * 1000
    finally:
        sys.settrace(previous)
    if stages.keys() != {name for name in lines.values() if name}:
        raise RuntimeError("Missing timing boundaries")
    stages["unaccounted"] = total - sum(stages.values())
    stages["retrieval"] = sum(stages[name] for name in RETRIEVAL)
    stages.update(total=total, llm_total=None, llm_ttft=None)
    return result, {f"t_{name}_ms": value for name, value in stages.items()}


def score(ranking, relevant):
    values = {}
    for k in CUTS:
        matches = [cid in relevant for cid in ranking[:k]]
        hits = sum(matches)
        values.update({f"Recall@{k}": hits / len(relevant), f"Precision@{k}": hits / k,
                       f"HitRate@{k}": int(bool(hits)),
                       f"MRR@{k}": next((1 / i for i, hit in enumerate(matches, 1) if hit), 0)})
    return values


def percentile(values, p):
    offset = (len(values) - 1) * p
    lo, hi = math.floor(offset), math.ceil(offset)
    return values[lo] + (values[hi] - values[lo]) * (offset - lo)


def summarize(rows, dataset_count, status, failure, startup):
    steady = [row for row in rows if row["phase"] == "steady"]
    total_sum = sum(row["t_total_ms"] for row in steady)
    latency = {}
    for stage in STAGES:
        key = f"t_{stage}_ms"
        values = sorted(row[key] for row in steady if row[key] is not None)
        latency[key] = ({
            "mean": statistics.mean(values), "p50": percentile(values, .5),
            "p90": percentile(values, .9), "p95": percentile(values, .95),
            "min": values[0], "max": values[-1], "share_pct": 100 * sum(values) / total_sum,
        } if values else None)
    metrics = {}
    for name in ("pre_rerank", "post_rerank", "final"):
        metrics[name] = {
            key: statistics.mean(row[name]["metrics"][key] for row in steady)
            for key in steady[0][name]["metrics"]
        } if steady else None
    ranked = sorted(steady, key=lambda row: row["t_total_ms"])
    slowest = {
        label: {key: row[key] for key in ("candidate_id", "repeat", "t_total_ms")}
        for label, row in (
            (("p95_nearest_rank", ranked[math.ceil(.95 * len(ranked)) - 1]),
             ("max", ranked[-1])) if ranked else ()
        )
    }
    return {
        "status": status, "failure": failure, "startup_ms": startup,
        "development_count": dataset_count,
        "steady_query_count": len({row["candidate_id"] for row in steady}),
        "steady_sample_count": len(steady),
        "warmup_ms": [row["t_total_ms"] for row in rows if row["phase"] == "warmup"],
        "latency": latency, "quality": metrics, "answer_quality": None, "slowest": slowest,
        "gate": {"rule": "Recall_new >= Recall_baseline for each configured cut and ranking",
                 "cuts": CUTS, "quality_paths": list(metrics),
                 "baseline_available": status in {"COMPLETE", "LOCKED_GATE_100"},
                 "reject_partial_or_different_split": True},
    }


def dump(path, value):
    raw = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(raw, encoding="utf-8")
    temporary.replace(path)
    if canonical(json.loads(path.read_bytes())) != canonical(value):
        raise RuntimeError(f"Reload differs: {path}")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def hardware_value(key):
    result = subprocess.run(["sysctl", "-n", key], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["retrieval-only", "full"], default="retrieval-only")
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--query-ids-file", type=Path)
    args = parser.parse_args()
    if args.limit is not None and args.query_ids_file is not None:
        parser.error("--limit cannot be combined with --query-ids-file")
    if args.warmup < 0 or args.repeats < 1 or (args.limit is not None and args.limit < 1):
        parser.error("warmup must be nonnegative and repeats and limit must be positive")
    if args.mode == "full":
        parser.error("Full mode requires the deployed gateway configuration. Local retrieval-only "
                     "does not read credentials or dispatch generation.")
    output = args.out_dir.resolve()
    if output.is_relative_to(ROOT) and not output.is_relative_to(Path(__file__).resolve().parent):
        parser.error("Output inside the repository must be under benchmarks/baseline_v1")
    app = ROOT.parents[1] / "AI-Agent-projects/RAG_finance_app"
    if output.is_relative_to(app):
        parser.error("Output cannot be written inside the app repository")

    dataset, dataset_pin = load_dataset()
    contract_path = OUT / f"C011.population_boundary.{C011_SHA}.json"
    contract = json.loads(pinned(contract_path, C011_SHA))["execution_contract"]
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    candidates = (select_locked_queries(dataset, args.query_ids_file)
                  if args.query_ids_file else dataset[:args.limit])
    # A separate warmup uses the first selected query. It is still ranked afresh in steady state.
    schedule = [("warmup", i + 1, candidates[0]) for i in range(args.warmup)]
    schedule.extend(("steady", repeat, query) for repeat in range(1, args.repeats + 1)
                    for query in candidates)
    manifest = {
        "base_branch": "rag-phase2", "base_git_sha": BASE_SHA,
        "working_branch": git("branch", "--show-current"), "run_git_sha": git("rev-parse", "HEAD"),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "engine": {"path": str(ENGINE.relative_to(ROOT.parent)), "sha256": ENGINE_SHA,
                   "entry_point": "retrieve_context",
                   "c011": {"filename": contract_path.name, "sha256": C011_SHA}},
        "dataset": dataset_pin,
        "environment": {"os": platform.platform(), "machine": platform.machine(),
                        "cpu_count": os.cpu_count(), "ram_bytes": hardware_value("hw.memsize"),
                        "cpu_model": hardware_value("machdep.cpu.brand_string"),
                        "python": sys.version, "venv": sys.prefix,
                        "packages": {name: metadata.version(name) for name in (
                            "onnxruntime", "qdrant-client", "numpy", "transformers",
                            "tokenizers", "sentence-transformers")}},
        "settings": {"embedding": "intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3",
                     "onnx": contract["onnx"], "backend": "Qdrant local snapshot clone",
                     "depths": {"hybrid": 100, "onnx_pairs": 100, "context": 10},
                     "batch_size": 4, "max_length": 512, "onnx_threads": [4, 1],
                     "cache": {"response": False, "query_embedding": False,
                               "ranked_results": False, "document_trigrams": True},
                     "mode": args.mode, "warmup": args.warmup, "repeats": args.repeats,
                     "limit": args.limit,
                     "query_ids_file": str(args.query_ids_file) if args.query_ids_file else None,
                     "query_ids_file_sha256": sha(args.query_ids_file.read_bytes())
                     if args.query_ids_file else None},
        "notes": ["Dense includes Qdrant snapshot copy and logical digest verification.",
                  "Preprocess covers the Persian sparse analyzer; char query normalization is in char.",
                  "Retrieval is a subtotal. Unaccounted excludes non-overlapping measured stages only.",
                  "Local line tracing is scoped to the frozen retrieval function.",
                  "Local timing excludes gateway rewrite, generation, network and queueing."],
        "reproduction": ("python3 -B benchmarks/baseline_v1/run_baseline.py --mode retrieval-only "
                         f"--warmup {args.warmup} --repeats {args.repeats}"
                         + (f" --limit {args.limit}" if args.limit is not None else "")
                         + (f" --query-ids-file {shlex.quote(str(args.query_ids_file))}"
                            if args.query_ids_file else "")
                         + " --out-dir /tmp/rag-baseline"),
    }

    output.mkdir(parents=True, exist_ok=True)
    dump(output / "baseline_manifest.json", manifest)
    rows = []
    startup = None
    failure = None
    namespace = None
    try:
        namespace, retrieve, boundaries = load_engine()
        started = time.perf_counter()
        namespace["d08_worker_initialize"](ROOT, OUT)
        startup = (time.perf_counter() - started) * 1000
        with (output / "results_per_query.jsonl").open("w", encoding="utf-8") as stream:
            for phase, repeat, (candidate, question, relevant) in schedule:
                result, timings = measure(retrieve, boundaries, question)
                row = {"phase": phase, "repeat": repeat, "candidate_id": candidate,
                       "question_sha256": result["question_sha256"],
                       "context_sha256": result["context_sha256"], **timings}
                for name, ranking in (
                    ("pre_rerank", result["hybrid100"]),
                    ("post_rerank", result["local100"]),
                    ("final", [item["chunk_id"] for item in result["final_top10"]]),
                ):
                    row[name] = {"top10": ranking[:10], "metrics": score(ranking, relevant)}
                stream.write(canonical(row).decode() + "\n")
                stream.flush()
                rows.append(row)
                print(f"{len(rows)}/{len(schedule)} {phase} {candidate} {timings['t_total_ms']:.1f} ms",
                      flush=True)
    except Exception as error:
        failure = {"type": type(error).__name__, "message": str(error)}
    finally:
        if namespace:
            namespace["d08_worker_close"]()

    results_path = output / "results_per_query.jsonl"
    if not rows:
        results_path.write_text("", encoding="utf-8")
    persisted = list(jsonl(results_path.read_bytes()))
    if persisted != rows:
        raise RuntimeError("Per-query reload differs")
    status = "COMPLETE"
    if failure:
        status = "BLOCKED"
    elif args.query_ids_file:
        status = "LOCKED_GATE_100"
    elif len(candidates) < len(dataset):
        status = "SMOKE_ONLY"
    dump(output / "baseline_summary.json", summarize(persisted, len(dataset), status, failure, startup))
    if failure:
        print(failure, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
