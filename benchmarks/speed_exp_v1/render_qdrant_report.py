"""Render the Qdrant reuse report from checked experiment observations."""
import argparse
import json
from pathlib import Path

from run_qdrant_reuse_exp import COMPONENTS, HERE, RANKINGS, REPORT, baseline, compare, load_inputs


def checked_summary(path):
    raw = (path / "exp_summary.json").read_bytes()
    summary = json.loads(raw)
    manifest = json.loads((path / "exp_manifest.json").read_bytes())
    frozen_manifest, queries, reference, count, frozen = load_inputs()
    rows = list(baseline.jsonl((path / "results_per_query.jsonl").read_bytes()))
    if manifest["baseline_sha256"] != frozen_manifest["frozen_sha256"]:
        raise ValueError("Experiment used a different frozen baseline")
    steady = [r for r in rows if r["phase"] == "steady"]
    if [r["candidate_id"] for r in steady] != [q[0] for q in queries[:len(steady)]]:
        raise ValueError("Experiment query order differs from frozen gate")
    if len(rows) != len(steady) + 1 or rows[0]["phase"] != "warmup":
        raise ValueError("Expected exactly one initial warmup")
    for row, original, query in zip(steady, reference, queries):
        if row["question_sha256"] != original["question_sha256"]:
            raise ValueError("Experiment question identity differs")
        for name in RANKINGS:
            ranked = row[name]["top10"]
            if len(set(ranked)) != 10 or row[name]["metrics"] != baseline.score(ranked, query[2]):
                raise ValueError("Experiment metrics differ from frozen relevance labels")
    actual = compare(rows, reference, frozen, count, summary["after"]["startup_ms"],
                     summary["qdrant_startup_ms"], manifest["n"])
    if baseline.canonical(actual) != baseline.canonical(summary):
        raise ValueError("Experiment summary differs from its observations")
    return summary, baseline.sha(raw)


def render(n5, result, digest):
    n = result["n"]
    mean_total = result["latency"]["t_total_ms"]["mean"]
    mean_dense = result["latency"]["t_dense_ms"]["mean"]
    mean_rerank = result["latency"]["t_rerank_ms"]["mean"]
    lines = [
        "# SPEC-02B — Worker-owned Qdrant snapshot reuse", "",
        f"This report covers {n} locked steady queries. The summary SHA-256 is `{digest}`.", "",
        f"Mean changes versus the frozen run were {mean_dense['delta_ms']:+.3f} ms for Dense, "
        f"{mean_rerank['delta_ms']:+.3f} ms for rerank, and "
        f"{mean_total['delta_ms']:+.3f} ms end to end.", "",
        ("The measured end-to-end mean increased. Use a matched, interleaved before/after run "
         "to check the rerank variance before adopting the change for end-to-end speed."
         if mean_total["delta_ms"] > 0 else
         "The measured end-to-end mean decreased. An interleaved repeat would quantify "
         "how much of that change is reproducible on this host."), "",
        "The harness loads SHA-pinned NB23 private V4 and adapts its Dense block in memory. "
        "It copies the index to worker-private scratch, checks the frozen point count, "
        "point IDs, payloads and vectors against the frozen logical SHA-256, and sends every "
        "query to that client. Qdrant closes before the scratch copy is removed. The frozen "
        "baseline, production code and external bundle are read-only.", "",
        "ONNX uses four intra-op threads. Each run has one excluded warmup. "
        "The reference is the recorded locked run on the same candidate IDs. These are "
        "separate serial runs, so differences in untargeted stages can reflect run conditions.", "",
        "## Five-query advance gate", "",
        f"Exact pre/post/final/Context matches were "
        f"{', '.join(str(x) for x in n5['exact_matches'].values())} out of {n5['n']}. "
        f"Recall non-regression passed = {n5['recall_pass']}. "
        f"Mean total reduction was {n5['latency']['t_total_ms']['mean']['reduction_pct']:.6f}%. "
        f"Advanced = {n5['advance']}.", "",
        f"Five-query worker startup was {n5['after']['startup_ms']:.3f} ms, including "
        f"{n5['qdrant_startup_ms']:.3f} ms for Qdrant copy/open/verification.", "",
        "## Latency", "",
        f"Worker startup for the reported run was {result['after']['startup_ms']:.3f} ms. "
        f"Qdrant startup within that was {result['qdrant_startup_ms']:.3f} ms. "
        f"Warmup was {result['after']['warmup_ms'][0]:.3f} ms. Baseline startup was unrecorded.", "",
        "Figures per cell are before → after in ms (percent reduction). "
        "Component rows overlap their parent stages.", "",
        "| Stage | Mean | p50 | p95 |", "|---|---:|---:|---:|",
    ]
    for name, stats in result["latency"].items():
        cells = [f"{v['before']:.3f} → {v['after']:.3f} ({v['reduction_pct']:.3f}%)"
                 for v in (stats["mean"], stats["p50"], stats["p95"])]
        lines.append("| " + " | ".join((f"`{name}`", *cells)) + " |")
    for key in COMPONENTS:
        values = result["after"]["latency"][key]
        cells = [f"— → {values[k]:.3f}" for k in ("mean", "p50", "p95")]
        lines.append("| " + " | ".join((f"`{key}`", *cells)) + " |")
    lines.extend(["", "## Recall and ranking parity", "",
                  f"Recall non-regression passed = {result['recall_pass']}. Exact Top-10 and Context "
                  f"match counts were {json.dumps(result['exact_matches'])} out of {n}.", "",
                  "| Ranking | K | Recall before → after | MRR before → after |",
                  "|---|---:|---:|---:|"])
    for name in RANKINGS:
        for k in baseline.CUTS:
            old = result["before"]["quality"][name]
            new = result["after"]["quality"][name]
            cells = [f"{old[f'{m}@{k}']:.6f} → {new[f'{m}@{k}']:.6f}" for m in ("Recall", "MRR")]
            lines.append("| " + " | ".join((name, str(k), *cells)) + " |")
    lines.extend(["", "## Reproduction", "", "```sh",
                  "python3 -B benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py --n 5 --out-dir /tmp/spec02b_repro_n5"])
    if result["planned"] == 100:
        lines.append("python3 -B benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py --n 100 "
                     "--n5-summary /tmp/spec02b_repro_n5/exp_summary.json --out-dir /tmp/spec02b_repro_n100")
    lines.extend(["```", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n5-dir", type=Path, default=HERE / "qdrant_snapshot_reuse/n5_gate")
    parser.add_argument("--results-dir", type=Path, default=HERE / "qdrant_snapshot_reuse")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    n5, n5_digest = checked_summary(args.n5_dir)
    manifest = json.loads((args.results_dir / "exp_manifest.json").read_bytes())
    if manifest["n"] == 100 and manifest["n5_summary_sha256"] != n5_digest:
        raise SystemExit("N=100 did not bind this N=5 receipt")
    result, digest = checked_summary(args.results_dir)
    report = render(n5, result, digest)
    from run_interleaved_ab import HEADING, OUTPUT, report as check_interleaved

    heading = ""
    if REPORT.exists():
        _, heading, appendix = REPORT.read_text(encoding="utf-8").partition(HEADING)
        if heading:
            report += "\n" + heading + appendix
    if not args.check:
        REPORT.write_text(report, encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != report:
        raise SystemExit("Report differs from reloaded experiment summary")
    if heading or (OUTPUT / "interleaved_summary.json").exists():
        check_interleaved(OUTPUT, check=True)
    print("Reloaded results, verified summary and matched report")


if __name__ == "__main__":
    main()
