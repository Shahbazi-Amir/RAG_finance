"""Benchmark worker-owned Qdrant reuse on the frozen NB23 V4 retrieval path."""
import argparse
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from datetime import datetime, timezone
from textwrap import dedent
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent / "baseline_v1"
REPORT = HERE.parents[1] / "docs/benchmarks/SPEED_EXP_01_QDRANT_REUSE.md"
sys.dont_write_bytecode = True
sys.path.insert(0, str(FROZEN))
import run_baseline as baseline

RANKINGS = ("pre_rerank", "post_rerank", "final")
COMPONENTS = ("t_e5_encode_ms", "t_qdrant_search_ms")


def load_inputs():
    manifest = json.loads((FROZEN / "baseline_manifest.json").read_bytes())
    files = {name: baseline.pinned(FROZEN / name, manifest["frozen_sha256"][name])
             for name in ("locked_gate_100_ids.json", "results_per_query.jsonl",
                          "baseline_summary.json")}
    dataset, pin = baseline.load_dataset()
    if pin != manifest["dataset"] or manifest["engine"]["sha256"] != baseline.ENGINE_SHA:
        raise RuntimeError("Baseline provenance differs")
    queries = baseline.select_locked_queries(dataset, FROZEN / "locked_gate_100_ids.json")
    reference = list(baseline.jsonl(files["results_per_query.jsonl"]))
    if [r["candidate_id"] for r in reference] != [q[0] for q in queries]:
        raise RuntimeError("Locked query order differs")
    return manifest, queries, reference, len(dataset), json.loads(files["baseline_summary.json"])


def prepare_worker(stack, timing):
    import numpy as np
    from qdrant_client import QdrantClient

    engine, _, boundaries = baseline.load_engine()
    stack.callback(engine["d08_worker_close"])
    engine["d08_worker_initialize"](baseline.ROOT, baseline.OUT)
    worker = engine["_d08_worker_state"]
    options = worker["session"].get_session_options()
    if options.intra_op_num_threads != 4:
        raise RuntimeError("Expected the frozen four-thread ONNX session")

    # The engine digest is checked before extracting these exact source spans.
    source = baseline.pinned(baseline.ENGINE, baseline.ENGINE_SHA).decode().splitlines(keepends=True)
    start = source.index('    dense_path = root / "data/phase2/index/dense_index_v1/qdrant"\n')
    copy = source.index('    with tempfile.TemporaryDirectory(prefix="nb23-c013-", dir=root.parent) as directory:\n')
    verify = source.index('            need(client.count(collection, exact=True).count == 3488, "DENSE_COUNT_MISMATCH")\n')
    search = source.index('            points = client.query_points(\n')
    end = source.index('        finally:\n', search)
    dense_sha = json.loads(source[source.index(next(line for line in source if line.startswith(
        '    dense_sha = ')))].split("=", 1)[1].strip())
    collection = "rag_finance_phase2_dense_v1"
    contract = json.loads(baseline.pinned(
        baseline.OUT / f"C011.population_boundary.{baseline.C011_SHA}.json",
        baseline.C011_SHA))["execution_contract"]
    pin = contract["input_pins"]["CHUNKS"]
    chunks = {row["chunk_id"]: row for row in baseline.jsonl(
        baseline.pinned(baseline.ROOT / pin["path"], pin["file_bytes_sha256"]))}

    def require(ok, message):
        if not ok:
            raise RuntimeError(message)

    def engine_canonical(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")).encode("utf-8")

    namespace = dict(engine, root=baseline.ROOT, chunks=chunks, need=require,
                     np=np, canonical=engine_canonical, dense_sha=dense_sha, collection=collection)
    qdrant_start = time.perf_counter()
    exec(dedent("".join(source[start:copy])), namespace)
    directory = stack.enter_context(tempfile.TemporaryDirectory(prefix="spec02b-qdrant-"))
    clone = Path(directory) / "qdrant"
    engine["shutil"].copytree(namespace["dense_path"], clone,
                            ignore=engine["shutil"].ignore_patterns(".lock"))
    client = QdrantClient(path=str(clone))
    stack.callback(client.close)
    namespace["client"] = client
    exec(dedent("".join(source[verify:search])), namespace)
    qdrant_ms = (time.perf_counter() - qdrant_start) * 1000

    def timed(key, function):
        def call(*args, **kwargs):
            if key in timing:
                raise RuntimeError(f"Unexpected second invocation of {key}")
            started = time.perf_counter()
            result = function(*args, **kwargs)
            timing[key] = (time.perf_counter() - started) * 1000
            return result
        return call

    stack.enter_context(patch.object(worker["embedder"], "encode",
                                     timed(COMPONENTS[0], worker["embedder"].encode)))
    engine["_worker_qdrant_search"] = timed(COMPONENTS[1], client.query_points)
    query = "".join(source[search:end]).replace("client.query_points(", "_worker_qdrant_search(", 1)
    adapted = ["    " + line for line in dedent(query).splitlines(keepends=True)]
    # Preserve the original line numbers used by the baseline timing boundaries.
    span = end + 2 - start
    source[start:end + 2] = adapted + ["\n"] * (span - len(adapted))
    exec(compile("".join(source), str(baseline.ENGINE), "exec"), engine)
    # The exec initializes its module-level state again. Keep the initialized worker
    # and document trigram cache through the adapted function's shared globals.
    engine["_d08_worker_state"] = worker
    engine["_pc_char_cache"] = namespace["_pc_char_cache"]
    return engine["retrieve_context"], boundaries, qdrant_ms, dense_sha


def observation(retrieve, boundaries, timing, query, phase):
    key, question, relevant = query
    timing.clear()
    result, durations = baseline.measure(retrieve, boundaries, question)
    if set(timing) != set(COMPONENTS):
        raise RuntimeError("Missing instrumented E5 or Qdrant search call")
    row = {"phase": phase, "repeat": 1, "candidate_id": key,
           "question_sha256": result["question_sha256"],
           "context_sha256": result["context_sha256"], **durations, **timing}
    for name, ranking in zip(RANKINGS, (result["hybrid100"], result["local100"],
                             [r["chunk_id"] for r in result["final_top10"]]), strict=True):
        row[name] = {"top10": ranking[:10], "metrics": baseline.score(ranking, relevant)}
    return row


def compare(rows, reference, frozen, dataset_count, startup, qdrant_ms, planned):
    steady = [row for row in rows if row["phase"] == "steady"]
    before = (frozen if len(steady) == 100 else baseline.summarize(
        reference[:len(steady)], dataset_count, "REFERENCE_SUBSET", None, None))
    after = baseline.summarize(rows, dataset_count, "EXPERIMENT", None, startup)
    total = sum(r["t_total_ms"] for r in steady)
    for key in COMPONENTS:
        values = sorted(row[key] for row in steady)
        after["latency"][key] = dict(mean=sum(values)/len(values),
            p50=baseline.percentile(values, .50), p90=baseline.percentile(values, .90),
            p95=baseline.percentile(values, .95), min=values[0], max=values[-1],
            share_pct=100*sum(values)/total)
    pairs = list(zip(reference[:len(steady)], steady, strict=True))
    parity = {name: sum(a[name]["top10"] == b[name]["top10"] for a,b in pairs)
              for name in RANKINGS}
    parity["context_sha256"] = sum(a["context_sha256"] == b["context_sha256"] for a,b in pairs)
    recall_delta = {name: {f"Recall@{k}": after["quality"][name][f"Recall@{k}"]
                      - before["quality"][name][f"Recall@{k}"] for k in baseline.CUTS}
                    for name in RANKINGS}
    latency = {}
    for name, old in before["latency"].items():
        if old is None:
            continue
        new = after["latency"][name]
        latency[name] = {key: {"before": old[key], "after": new[key],
                        "delta_ms": new[key] - old[key],
                        "reduction_pct": 100 * (old[key] - new[key]) / old[key]}
                         for key in ("mean", "p50", "p95")}
    exact = all(value == planned for value in parity.values())
    recall_ok = all(d >= 0 for metrics in recall_delta.values() for d in metrics.values())
    gain = latency["t_total_ms"]["mean"]
    speed_ok = gain["reduction_pct"] >= 5 or gain["delta_ms"] <= -1000
    return dict(n=len(steady), planned=planned, before=before, after=after, latency=latency,
                exact_matches=parity, exact_parity_pass=exact, recall_delta=recall_delta,
                recall_pass=len(steady)==planned and recall_ok, speed_pass=speed_ok,
                qdrant_startup_ms=qdrant_ms, advance=planned==5 and exact and recall_ok and speed_ok)


def run(args):
    manifest, queries, reference, count, frozen = load_inputs()
    if args.n == 100:
        gate = json.loads((args.n5_summary).read_bytes())
        if not gate["advance"] or gate["n"] != 5:
            raise RuntimeError("N=5 did not authorize the full run")
    out = args.out_dir.resolve()
    if out.is_relative_to(baseline.ROOT) and not out.is_relative_to(HERE):
        raise ValueError("Repository output must stay under the experiment directory")
    if not out.is_relative_to(HERE) and not out.is_relative_to(Path("/tmp").resolve()):
        raise ValueError("Experiment output must stay under the experiment directory or /tmp")
    out.mkdir(parents=True, exist_ok=True)
    for name in ("exp_manifest.json", "results_per_query.jsonl", "exp_summary.json"):
        if (out / name).exists():
            raise FileExistsError(out / name)
    timing = {}
    rows = []
    with ExitStack() as stack:
        started = time.perf_counter()
        retrieve, boundaries, qdrant_ms, dense_sha = prepare_worker(stack, timing)
        startup = (time.perf_counter() - started)*1000
        provenance = dict(n=args.n, timestamp_utc=datetime.now(timezone.utc).isoformat(),
            git_head=baseline.git("rev-parse", "HEAD"), engine=manifest["engine"],
            dataset=manifest["dataset"], environment=manifest["environment"],
            baseline_sha256=manifest["frozen_sha256"], dense_logical_sha256=dense_sha,
            harness_sha256=baseline.sha(Path(__file__).read_bytes()),
            onnx_intra_op_num_threads=4, warmups=1, verification_scope="once_per_worker",
            n5_summary_sha256=baseline.sha(args.n5_summary.read_bytes()) if args.n == 100 else None)
        baseline.dump(out / "exp_manifest.json", provenance)
        with (out / "results_per_query.jsonl").open("x") as stream:
            schedule = [("warmup", queries[0]), *[("steady", q) for q in queries[:args.n]]]
            for phase, query in schedule:
                row = observation(retrieve, boundaries, timing, query, phase)
                stream.write(baseline.canonical(row).decode() + "\n")
                stream.flush()
                rows.append(row)
                print(f"{len(rows)}/{len(schedule)} {phase} {row['t_total_ms']:.3f} ms", flush=True)
                if args.n == 5 and phase == "steady":
                    old = reference[len(rows)-2]
                    if (old["context_sha256"] != row["context_sha256"]
                            or any(old[k]["top10"] != row[k]["top10"] for k in RANKINGS)):
                        print(f"Parity failed for {row['candidate_id']}", flush=True)
                        break
    persisted = list(baseline.jsonl((out / "results_per_query.jsonl").read_bytes()))
    if persisted != rows:
        raise RuntimeError("Results failed reload")
    summary = compare(persisted, reference, frozen, count, startup, qdrant_ms, args.n)
    baseline.dump(out / "exp_summary.json", summary)
    print(json.dumps({k:summary[k] for k in ("n", "advance", "recall_pass", "exact_matches")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, choices=(5, 100), required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--n5-summary", type=Path, default=Path("/tmp/spec02b_n5/exp_summary.json"))
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    def terminate(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, terminate)
    run(args)


if __name__ == "__main__":
    main()
