"""Paired serial AB/BA verification of worker-owned Qdrant snapshot reuse."""
import argparse
from contextlib import ExitStack
import ctypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time

from run_qdrant_reuse_exp import HERE, REPORT, RANKINGS, baseline, load_inputs, prepare_worker, observation

OUTPUT = HERE / "qdrant_snapshot_reuse_interleaved"
STAGES = ("t_total_ms", "t_dense_ms", "t_rerank_ms")
N = 15
HEADING = "## Interleaved AB/BA Verification (N=15)"


def memory():
    """Current resident bytes and OS process high-water mark, in decimal MB."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        info = (ctypes.c_uint64 * 32)()
        size = libproc.proc_pidinfo(os.getpid(), 4, ctypes.c_uint64(0),
                                   ctypes.byref(info), ctypes.sizeof(info))
        if size < 16:
            raise OSError(ctypes.get_errno(), "proc_pidinfo(PROC_PIDTASKINFO)")
        rss = info[1]
    else:
        rss = int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        peak *= 1024
    return {"rss_mb": rss / 1_000_000, "peak_rss_mb": peak / 1_000_000}


def send(value):
    print(baseline.canonical(value).decode(), flush=True)


def worker(arm):
    _, queries, _, _, _ = load_inputs()
    timings = {}
    with ExitStack() as stack:
        started = time.perf_counter()
        if arm == "B":
            retrieve, lines, qdrant_ms, _ = prepare_worker(stack, timings)
        else:
            engine, retrieve, lines = baseline.load_engine()
            stack.callback(engine["d08_worker_close"])
            engine["d08_worker_initialize"](baseline.ROOT, baseline.OUT)
            if engine["_d08_worker_state"]["session"].get_session_options().intra_op_num_threads != 4:
                raise RuntimeError("Unexpected ONNX thread count")
            qdrant_ms = None
        send({"startup_ms": (time.perf_counter() - started) * 1000,
              "qdrant_startup_ms": qdrant_ms, "pid": os.getpid(), **memory()})
        for line in sys.stdin:
            request = json.loads(line)
            key, question, relevant = query = queries[request["index"]]
            phase = request["phase"]
            if arm == "B":
                row = observation(retrieve, lines, timings, query, phase)
            else:
                result, latency = baseline.measure(retrieve, lines, question)
                row = {"candidate_id": key, "phase": phase,
                       "question_sha256": result["question_sha256"],
                       "context_sha256": result["context_sha256"], **latency}
                ranks = (result["hybrid100"], result["local100"],
                         [chunk["chunk_id"] for chunk in result["final_top10"]])
                for name, rank in zip(RANKINGS, ranks, strict=True):
                    row[name] = {"top10": rank[:10], "metrics": baseline.score(rank, relevant)}
            send({**row, **memory()})


def receive(process):
    line = process.stdout.readline()
    if not line:
        raise RuntimeError(f"Worker {process.pid} exited before responding")
    return json.loads(line)


def close_worker(process):
    process.stdin.close()
    try:
        code = process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        process.terminate()
        process.wait(timeout=10)
        raise RuntimeError(f"Worker {process.pid} did not close on EOF")
    finally:
        process.stdout.close()
    if code:
        raise RuntimeError(f"Worker {process.pid} exited with {code}")


def stats(values):
    return {"mean": statistics.mean(values), "p50": statistics.median(values),
            "p95": baseline.percentile(sorted(values), .95)}


def summarize(rows, queries, reference):
    if len(rows) != N:
        raise ValueError("Incomplete paired run")
    for i, (pair, query, frozen) in enumerate(zip(rows, queries[:N], reference[:N], strict=True)):
        if pair["order"] != ("AB" if i % 2 == 0 else "BA") or pair["index"] != i:
            raise ValueError("Unexpected execution order")
        for arm in "AB":
            row = pair[arm]
            if (row["candidate_id"], row["question_sha256"], row["phase"]) != (
                    query[0], frozen["question_sha256"], "steady"):
                raise ValueError("Unexpected paired observation identity")
            for name in RANKINGS:
                if row[name]["metrics"] != baseline.score(row[name]["top10"], query[2]):
                    raise ValueError("Recomputed quality differs")
    paired = {}
    for stage in STAGES:
        a, b = ([row[arm][stage] for row in rows] for arm in "AB")
        pairs = list(zip(a, b, strict=True))
        paired[stage] = {"A": stats(a), "B": stats(b),
                         "B_minus_A_ms": stats([y-x for x,y in pairs]),
                         "speedup_pct": stats([100*(x-y)/x for x,y in pairs])}
    parity = {k: sum(r["A"][k]["top10"] == r["B"][k]["top10"] for r in rows) for k in RANKINGS}
    parity["context"] = sum(r["A"]["context_sha256"] == r["B"]["context_sha256"] for r in rows)
    recall = {k: {arm: statistics.mean(r[arm][k]["metrics"]["Recall@10"] for r in rows)
                  for arm in "AB"} for k in RANKINGS}
    for values in recall.values():
        values["B_minus_A"] = values["B"] - values["A"]
    memory_peaks = {arm: {k: max(r[arm][k] for r in rows)
                          for k in ("rss_mb", "peak_rss_mb")} for arm in "AB"}
    total = paired["t_total_ms"]
    adopt = (all(x == N for x in parity.values())
             and all(x["B_minus_A"] == 0 for x in recall.values())
             and (total["speedup_pct"]["p50"] >= 10 or total["B_minus_A_ms"]["p50"] <= -3000))
    return {"n": N, "paired": paired, "wins": sum(r["B"]["t_total_ms"] < r["A"]["t_total_ms"] for r in rows),
            "parity": parity, "recall_at_10": recall, "memory_mb": memory_peaks,
            "verdict": "ADOPT_FOR_PRODUCTION_TRACK" if adopt else "HOLD_INVESTIGATE_RERANK"}


def run(out):
    frozen, queries, reference, _, _ = load_inputs()
    out.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack, (out / "paired_results.jsonl").open("x") as stream:
        workers = {}
        startup = {}
        for arm in "AB":
            process = subprocess.Popen([sys.executable, "-B", __file__, "--worker", arm],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            stack.callback(close_worker, process)
            workers[arm] = process
            startup[arm] = receive(process)

        def query(arm, i, phase):
            process = workers[arm]
            process.stdin.write(json.dumps({"index": i, "phase": phase}) + "\n")
            process.stdin.flush()
            return receive(process)

        warmup = {arm: query(arm, 0, "warmup") for arm in "AB"}
        baseline.dump(out / "interleaved_manifest.json", {
            "n": N, "git_head": baseline.git("rev-parse", "HEAD"),
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "baseline_sha256": frozen["frozen_sha256"], "engine": frozen["engine"],
            "dataset": frozen["dataset"], "startup": startup, "warmup": warmup,
            "worker_layout": "separate persistent subprocesses with serial scoring",
            "onnx_intra_threads": 4, "sample_order": "AB on even index, BA on odd index",
            "rss": "decimal MB, sampled after scoring; OS peak is worker-lifetime",
            "harness_sha256": baseline.sha(Path(__file__).read_bytes()),
        })
        for i in range(N):
            order = "BA" if i % 2 else "AB"
            pair = {"index": i, "order": order, **{arm: query(arm, i, "steady") for arm in order}}
            stream.write(baseline.canonical(pair).decode() + "\n")
            stream.flush()
            print(f"{i+1}/{N} {order} A={pair['A']['t_total_ms']:.3f} B={pair['B']['t_total_ms']:.3f} ms", flush=True)
    rows = list(baseline.jsonl((out / "paired_results.jsonl").read_bytes()))
    baseline.dump(out / "interleaved_summary.json", summarize(rows, queries, reference))


def report(out, check):
    frozen, queries, reference, _, _ = load_inputs()
    manifest = json.loads((out / "interleaved_manifest.json").read_bytes())
    raw = (out / "interleaved_summary.json").read_bytes()
    summary = json.loads(raw)
    rows = list(baseline.jsonl((out / "paired_results.jsonl").read_bytes()))
    if (manifest["baseline_sha256"] != frozen["frozen_sha256"]
            or baseline.canonical(summarize(rows, queries, reference)) != baseline.canonical(summary)):
        raise ValueError("Interleaved data failed reload verification")
    lines = [HEADING, "", f"**{summary['verdict']}**", "",
             f"Summary SHA-256 is `{baseline.sha(raw)}`.", "",
             "Each arm ran in its own persistent process with four ONNX threads. "
             "Only one arm scored at a time. One warmup per arm was excluded. "
             "The A worker retained frozen V4 per-query snapshot verification. "
             "The B worker verified its private snapshot at startup.", "",
             "Cells report mean / p50 / p95. Latencies are in ms. "
             "Speedup is calculated per pair as (A−B)/A, then aggregated.", "",
             "| Stage | A | B | Paired B − A | Paired speedup % |",
             "|---|---:|---:|---:|---:|"]
    for stage, data in summary["paired"].items():
        values = [" / ".join(f"{v[k]:.3f}" for k in ("mean", "p50", "p95")) for v in data.values()]
        lines.append("| " + " | ".join((f"`{stage}`", *values)) + " |")
    lines.extend(["", f"B won {summary['wins']}/{N} pairs.",
                  f"Ordered Top-10 exact matches for pre-rerank, post-rerank, and final were "
                  f"{'/'.join(str(summary['parity'][k]) for k in RANKINGS)} of {N} each. "
                  f"Context matched in {summary['parity']['context']}/{N} pairs.", "",
                  "| Ranking | Recall@10 A | Recall@10 B | B − A |",
                  "|---|---:|---:|---:|"])
    for name, values in summary["recall_at_10"].items():
        lines.append(f"| {name} | {values['A']:.6f} | {values['B']:.6f} | {values['B_minus_A']:+.6f} |")
    lines.extend(["", "| Arm | Startup ms | Excluded warmup ms | Max sampled RSS MB | OS peak RSS MB |",
                  "|---|---:|---:|---:|---:|"])
    for arm, v in summary["memory_mb"].items():
        lines.append(f"| {arm} | {manifest['startup'][arm]['startup_ms']:.3f} | "
                     f"{manifest['warmup'][arm]['t_total_ms']:.3f} | {v['rss_mb']:.3f} | "
                     f"{v['peak_rss_mb']:.3f} |")
    lines.extend(["", "The OS peak includes startup and transient work. Sampled RSS is measured immediately "
                  "after each query. The independent workers share the same host throughout the test.", "",
                  "Reproduce with `python3 -B benchmarks/speed_exp_v1/run_interleaved_ab.py "
                  "--out-dir /tmp/spec02c-reproduction`.", ""])
    original = REPORT.read_text(encoding="utf-8")
    expected = original.split(HEADING, 1)[0].rstrip() + "\n\n" + "\n".join(lines)
    if not check:
        REPORT.write_text(expected, encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != expected:
        raise ValueError("Report differs from reloaded interleaved summary")
    print("Interleaved summary recomputed and report verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUTPUT)
    parser.add_argument("--worker", choices="AB")
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    if args.worker:
        worker(args.worker)
    elif args.report or args.check:
        report(args.out_dir, args.check)
    else:
        out = args.out_dir.resolve()
        if not (out.is_relative_to(HERE) or out.is_relative_to(Path("/tmp").resolve())):
            parser.error("output must be under the experiment directory or /tmp")
        run(out)


if __name__ == "__main__":
    main()
