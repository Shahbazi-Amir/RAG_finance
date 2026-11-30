"""Summarize saved SPEC-04E-1B observations without running model inference."""
import json
from statistics import mean

from build_isolated_index import fingerprint
from run_spec04e1 import REVISION
from run_spec04e1b_reranker import HERE, TRACE, atomic_write, context, fuse, inputs, read_rows, score, sha
from run_spec03c import statistics_ms


def summarize_rows(rows, reference, qrels):
    records = {row["candidate_id"]: row for row in rows}
    keys = list(records)
    metrics = {key: score(records[key]["final"], qrels[key][0]) for key in keys}
    healthy = [key for key in keys if reference[key]["final"]["metrics"]["Recall@10"] == 1]
    return dict(n=len(keys),
                hybrid100=mean(len(set(records[key]["hybrid100"]) & qrels[key][0]) /
                               len(qrels[key][0]) for key in keys),
                final={metric: mean(metrics[key][metric] for key in keys)
                       for metric in ("Recall@1", "Recall@3", "Recall@5", "Recall@10", "MRR@10")},
                healthy_n=len(healthy),
                healthy_drops=[key for key in healthy if metrics[key]["Recall@10"] < 1],
                latency_ms=statistics_ms([row["total_ms"] for row in rows]),
                peak_rss_mb=max(row["peak_rss_mb"] for row in rows))


def pair_effect(rows, reference, qrels):
    audit = load(TRACE.parent / "spec03d_coverage_audit.json")
    audited = {}
    for pair in audit["outside_pairs"]:
        audited.setdefault(pair["candidate_id"], set()).add(pair["chunk_id"])
    counts = dict(audited_outside_channel_pairs=0, audited_outside_channel_recovered_hybrid=0,
                  audited_outside_channel_recovered_final=0,
                  outside_hybrid_pairs=0, outside_hybrid_recovered_hybrid=0,
                  outside_hybrid_recovered_final=0, initial_top10_misses_in_hybrid=0,
                  initial_misses_recovered_final=0, control_initial_misses_recovered_final=0)
    for row in rows:
        key = row["candidate_id"]
        old = reference[key]
        gold = qrels[key][0]
        hybrid = set(old["hybrid100"])
        outside = gold - hybrid
        initial = (gold & hybrid) - set(old["hybrid100"][:10])
        audited_pairs = audited.get(key, set())
        counts["audited_outside_channel_pairs"] += len(audited_pairs)
        counts["audited_outside_channel_recovered_hybrid"] += len(audited_pairs & set(row["hybrid100"]))
        counts["audited_outside_channel_recovered_final"] += len(audited_pairs & set(row["final"]))
        counts["outside_hybrid_pairs"] += len(outside)
        counts["outside_hybrid_recovered_hybrid"] += len(outside & set(row["hybrid100"]))
        counts["outside_hybrid_recovered_final"] += len(outside & set(row["final"]))
        counts["initial_top10_misses_in_hybrid"] += len(initial)
        counts["initial_misses_recovered_final"] += len(initial & set(row["final"]))
        counts["control_initial_misses_recovered_final"] += len(initial & set(old["final"]["top10"]))
    return counts


def load(path):
    return json.loads(path.read_bytes())


def main():
    _, chunks, qrels = inputs()
    trace = read_rows(TRACE.read_bytes())
    reference = {row["candidate_id"]: row for row in trace}
    before = load(HERE / "spec04b_rollback_receipt.json")["after"]
    after = fingerprint()
    if len(after) != 17 or after != before:
        raise ValueError("Frozen references differ")
    cache = load(HERE / "spec04e1b_cache_receipt.json")
    a = dict(cache=cache, complete_n100=False, metrics_n100=None)
    embedding = HERE / "spec04e1b_embedding_receipt.json"
    if embedding.exists():
        receipt = load(embedding)
        if receipt["cache"] != cache or not receipt["collection_absent"] or not receipt["scratch_removed"]:
            raise ValueError("Part A receipt differs")
        rows = [{**row, "final": row["final"]["top10"], "total_ms": row["t_total_ms"]}
                for row in receipt["rows"]]
        if len(rows) != cache["query_coverage"]["100"]:
            raise ValueError("Part A coverage differs")
        comparator = [dict(candidate_id=key, final=reference[key]["final"]["top10"],
                           hybrid100=reference[key]["hybrid100"]) for key in
                      (row["candidate_id"] for row in rows)]
        control = {row["candidate_id"]: row for row in read_rows((HERE / "spec04b_control_rows.jsonl").read_bytes())
                   if row["phase"] == "steady"}
        for row in comparator:
            old = control[row["candidate_id"]]
            row.update(total_ms=old["t_total_ms"], peak_rss_mb=old["peak_rss_mb"])
        a.update(collection=receipt["collection"], collection_absent=True, scratch_removed=True,
                 covered_metrics=summarize_rows(rows, reference, qrels),
                 matching_control=summarize_rows(comparator, reference, qrels),
                 pair_effect=pair_effect(rows, reference, qrels))

    checkpoint = HERE / "spec04e1b_reranker_checkpoint.json"
    saved = load(checkpoint) if checkpoint.exists() else {"rows": [], "warmup_ms": []}
    rows = [{**row, "hybrid100": reference[row["candidate_id"]]["hybrid100"]} for row in saved["rows"]]
    if [row["candidate_id"] for row in rows] != list(reference)[:len(rows)]:
        raise ValueError("Part B checkpoint is outside the locked sequence")
    for row in rows:
        key = row["candidate_id"]
        if len(row["reranked"]) != 100 or set(row["reranked"]) != set(row["hybrid100"]):
            raise ValueError("Checkpoint reranker pool differs")
        _, top = fuse(row["hybrid100"], row["reranked"], reference[key]["character800"])
        if (row["final"] != top or row["metrics"] != score(top, qrels[key][0])
                or row["context_sha256"] != sha(context(top, chunks).encode())):
            raise ValueError("Checkpoint fusion or scoring parity failed")
    b = dict(model="BAAI/bge-reranker-v2-m3", revision=REVISION,
             runtime="PyTorch CPU FP32", threads=4, batch_size=4, max_tokens=512,
             checkpoint_identity=saved.get("identity"), checkpointed_queries=len(rows), checkpoint_batch_size=10, checkpoint_write_every=1,
             completed_batches=len(rows)//10, complete_n100=len(rows)==100, metrics_n100=None,
             warmup_ms=saved["warmup_ms"], paired_run=False,
             paired_reason="Part A lacks full N=100 coverage, and its covered subset had lower Hybrid100 and a healthy drop",
             latency_scope="Tokenization through Context hash on the frozen replay")
    if rows:
        b["checkpoint_metrics"] = summarize_rows(rows, reference, qrels)
        b["pair_effect"] = pair_effect(rows, reference, qrels)
        if b["complete_n100"]:
            b["metrics_n100"] = b["checkpoint_metrics"]
    result = dict(spec="SPEC-04E-1B", paid_api_calls=0,
                  status="COMPLETE_WITH_PARTIAL_CACHE" if b["complete_n100"] and "collection" in a else "IN_PROGRESS",
                  verdict="HOLD_BASELINE", part_a=a, part_b=b,
                  control_n100=load(HERE / "spec04b_control_sanity.json")["populations"]["100"],
                  reference_hashes_matching=len(after), reference_sha256_before=before,
                  reference_sha256_after=after)
    atomic_write(HERE / "spec04e1b_results.json", result)


if __name__ == "__main__":
    main()
