"""Render SPEC-03B from measured, reload-verified observations."""
import argparse
import json

from run_track4_exp import HERE, RANKINGS, b, summarize_experiment

REPORT = HERE.parents[1] / "docs/track4/SPEC_03B_RECALL_IMPROVEMENT.md"
CAUSES = {
    "hybrid_rank_11_to_100": "In Hybrid100 at rank 11–100",
    "fused_outside_hybrid100": "In a channel Top100, outside fused Hybrid100",
    "outside_both_channel_top100": "Outside both channel Top100s",
}


def render(diagnostic, summary):
    root = summary["root_causes"]
    rows = diagnostic["rows"]
    final_misses = [r for r in rows if r["reference_misses"]["final"]]
    overlap = sum(bool(r["reference_misses"]["pre_rerank"]) for r in final_misses)
    shared = sum(len(set(r["reference_misses"]["pre_rerank"]) &
                     set(r["reference_misses"]["final"])) for r in final_misses)
    denominator = sum(len(r["reference_misses"]["final"]) for r in final_misses)
    lines = [
        "# SPEC-03B — Retrieval root causes and recall lift",
        "", "The analysis uses the frozen first 100 Development queries. The N=399 snapshot "
        "contains these 100. Exclude them when using its remainder for out-of-sample validation.",
        "", "## Root-cause breakdown", "",
        f"Pre-rerank Top10 missed at least one relevant chunk on {root['pre_missed_queries']}/100 "
        f"queries. Final Top10 missed at least one on {len(final_misses)}/100. "
        f"The two sets overlap on {overlap}/{len(final_misses)} final-miss queries. "
        f"At chunk level, {shared}/{denominator} final missing chunks were already absent from "
        "pre-rerank Top10 for the same questions.",
        "", "| Observable location of missed gold chunk | Queries (of 46) | Chunk–query misses |",
        "|---|---:|---:|",
    ]
    for key, label in CAUSES.items():
        count = root["query_counts"].get(key, 0)
        lines.append(f"| {label} | {count} ({100*count/root['pre_missed_queries']:.2f}%) | "
                     f"{root['chunk_miss_counts'].get(key, 0)} |")
    missed_pairs = [(r,c) for r in rows for c in r["relevant_chunks"]
                    if c["chunk_id"] in r["reference_misses"]["pre_rerank"]]
    missed_rows = [r for r in rows if r["reference_misses"]["pre_rerank"]]
    dense_in = sum(c["dense_rank_at_150"] is not None and c["dense_rank_at_150"]<=100
                   for _,c in missed_pairs)
    sparse_in = sum(c["sparse_positive_rank"] is not None and c["sparse_positive_rank"]<=100
                    for _,c in missed_pairs)
    multi_chunk = sum(len(r["relevant_chunks"])>1 for r in missed_rows)
    zero_shared = sum(c["exact_shared_terms"]==0 for _,c in missed_pairs)
    lines.extend(["", f"Among {len(missed_pairs)} missing pre-rerank chunk–query pairs, "
                  f"{dense_in} were in Dense Top100 and {sparse_in} in Sparse Top100. "
                  f"{multi_chunk}/{len(missed_rows)} queries had multiple gold chunks, and "
                  f"{zero_shared} missing pairs shared no terms under the diagnostic normalization.", "",
                  "A query can occur in multiple rows. Dense ranks are measured through rank 150 "
                  "and Sparse ranks cover positive BM25 scores. The audit resolves questions and gold "
                  "via frozen qrels and reports evidence locations and text hashes. Lexical overlap, "
                  "ZWNJ and Arabic letter flags are correlates. This experiment does not infer a "
                  "counterfactual ranking from those flags alone.", "",
                  "## Orthography", "",
                  "| Exact token | Occurrences in indexed chunks | Indexed chunks | Locked questions "
                  "| Locked gold chunks containing token |", "|---|---:|---:|---:|---:|"])
    for word, rec in diagnostic["typo"].items():
        lines.append(f"| {word} | {sum(rec['chunks'].values())} | {len(rec['chunks'])} | "
                     f"{len(rec['locked_queries'])} | {len(rec['locked_gold_chunks'])} |")
        if rec["locked_gold_chunks"]:
            identifiers = ", ".join(f"`{cid}`" for cid in rec["locked_gold_chunks"])
            lines.append(f"<!-- Locked gold IDs for {word}: {identifiers} -->")
    typo_targets = [(r,c) for r in rows for c in r["relevant_chunks"] if c["varis_hits"]]
    for row, chunk in typo_targets:
        misses = [rank for rank in RANKINGS if chunk["chunk_id"] in row["reference_misses"][rank]]
        lines.append(f"\nThe typo-bearing gold chunk `{chunk['chunk_id']}` belongs to "
                     f"`{row['candidate_id']}`. Its Dense/Sparse/Hybrid ranks were "
                     f"{chunk['dense_rank_at_150']}/{chunk['sparse_positive_rank']}/"
                     f"{chunk['hybrid_rank_at_100']}. Missing Top10 stages were "
                     f"{', '.join(misses) or 'none'}.")
    lines.extend(["", "Counts are token occurrences in the indexed corpus and locked query text. "
                  "The wider SPEC-03A file scan used a different population. The orthography arm "
                  "adds NFKC and bidirectional expansion of the two tokens for sparse scoring. "
                  "The frozen analyzer already handles Arabic letter equivalents and ZWNJ. "
                  "Original E5, reranker, Context text and qrels are preserved.", "",
                  "## Development ablation", "",
                  "Frozen V4+Snapshot is the recorded SPEC-02B 100-query arm, with identical frozen "
                  "quality and Context hashes. Orthography reruns only eligible queries. Its "
                  "aggregate includes archived no-op timings, so any small wall-time difference "
                  "is descriptive. Each live arm excludes its warmup.", "",
                  "The retrieval screen reused identical Dense150 and positive Sparse scores to "
                  "compare candidate depths 100, 125 and 150 and five min-max fusion weights. "
                  "All configurations kept Hybrid100 and 100 ONNX pairs. The tuning arm, when "
                  "selected, is a live full-pipeline measurement on the same Development IDs. "
                  "This selection procedure is exploratory.", ""])
    selected = summary["selected_screen_config"]
    lines.append(
        f"Selected Dense/Sparse depth {selected['depth']} and Dense weight {selected['dense_weight']:.2f} "
        f"with screened pre-rerank Recall@10 {selected['Recall@10']:.6f}."
        if selected else "No alternative passed the retrieval-only selection rule.")
    lines.extend(["", "| Arm | Ranking | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"])
    for arm, values in summary["arms"].items():
        for rank in RANKINGS:
            metrics = values["quality"][rank]
            cells = [f"{metrics[k]:.6f}" for k in
                     ("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10","HitRate@10")]
            lines.append("| " + " | ".join((arm,rank,*cells)) + " |")
    for arm, values in summary["arms"].items():
        if arm != "baseline":
            lines.extend(["", f"{arm} matched {values['context_exact']}/100 Context hashes. "
                          f"Mean changes were {values['mean_total_delta_ms']:+.3f} ms total "
                          f"and {values['mean_rerank_delta_ms']:+.3f} ms for rerank."])
    lines.extend(["", "| Arm | Live queries | Total mean ms | Total p50 ms | Total p95 ms | "
                  "Rerank mean ms |", "|---|---:|---:|---:|---:|---:|"])
    for arm, values in summary["arms"].items():
        values_ms = values["total_ms"]
        lines.append(f"| {arm} | {values['live']} | {values_ms['mean']:.3f} | {values_ms['p50']:.3f} | "
                     f"{values_ms['p95']:.3f} | {values['rerank_ms']['mean']:.3f} |")
    lines.extend(["", "The latency reference was recorded in a separate run. Host load and thermal "
                  "differences can affect wall-time deltas. A paired interleaved run is needed "
                  "to attribute small timing changes to the candidate.", "",
                  f"Accepted arms under the Development rule are {', '.join(summary['accepted']) or 'none'}. "
                  "Acceptance requires no Recall@10 drop at any stage, a final Recall@10 lift "
                  "and no more than 10% increase in measured mean rerank latency versus the archive.",
                  "", "For SPEC-03C, keep the selected parameters frozen and report the N=399 "
                  "rollup and its disjoint N=299 remainder separately. The gold labels measure "
                  "retrieval evidence coverage. The experiment did not evaluate answer quality.",
                  "", "## Reproduction", "",
                  "```sh",
                  "mkdir -p /tmp/spec03b-repro",
                  "python3 -B benchmarks/track4_recall/run_track4_exp.py --out /tmp/spec03b-repro/spec03b_diagnostics.json",
                  "python3 -B benchmarks/track4_recall/run_track4_exp.py --experiment --out /tmp/spec03b-repro/spec03b_diagnostics.json",
                  "python3 -B benchmarks/track4_recall/render_spec03b.py --check",
                  "```", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    diagnostic = json.loads((HERE/"spec03b_diagnostics.json").read_bytes())
    summary = json.loads((HERE/"spec03b_results.json").read_bytes())
    actual = summarize_experiment(HERE,diagnostic)
    if b.canonical(summary) != b.canonical(actual):
        raise ValueError("Reloaded summary differs from observations")
    report = render(diagnostic,summary)
    if not args.check:
        REPORT.write_text(report,encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != report:
        raise ValueError("Reloaded report differs from verified summary")
    print("Reloaded paired metrics and verified report")


if __name__ == "__main__":
    main()
