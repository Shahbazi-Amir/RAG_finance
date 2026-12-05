"""Replay the two frozen V4+G1 arms on the locked Development traces."""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "track4_recall"))

from audit_spec03d import rrf, token_set
from run_spec03c import BASE, CHUNKS, GOLD, ROOT, canonical, checked, context, inputs, read_rows, score, sha
from run_spec03d import TRACE, validate_row
from run_spec03e import REMAINDER
from run_spec03g_coverage import POLICIES, RESULTS, ROWS, TOKEN_LIMIT, choose, make_index

ARMS = ("G1_adjacent", "G1_locator")
METRICS = ("Recall@1", "Recall@3", "Recall@5", "Recall@10", "MRR@10")
OUT = HERE / "v4_g1_independent_replay.json"


def replay_row(row, archived, questions, qrels, chunks, index, rules):
    key = row["candidate_id"]
    gold, question_hash = qrels[key]
    validate_row(row, archived, gold)
    baseline = row["final"]["top10"]
    stage_orders = [row[name] for name in (
        "dense100", "sparse100", "hybrid100", "onnx100", "quota100", "character800")]
    if (sha(questions[key].encode()) != question_hash or row["question_sha256"] != question_hash
            or not set().union(*stage_orders, baseline) <= chunks.keys()
            or len(baseline) != 10 or len(set(baseline)) != 10
            or rrf(row["quota100"], row["character800"], .75) != baseline
            or any(score(row[name]["top10"], gold) != row[name]["metrics"]
                   for name in ("pre_rerank", "post_rerank", "final"))):
        raise ValueError(f"Incomplete or inconsistent rank trace: {key}")
    baseline_context = sha(context(baseline, chunks).encode())
    if baseline_context != row["context_sha256"]:
        raise ValueError(f"Frozen Context hash mismatch: {key}")

    def locator_hash(order):
        return sha(canonical([chunks[cid]["member_locators"] for cid in order]))

    baseline_locators = locator_hash(baseline)
    outcome = {"candidate_id": key, "gold_count": len(gold),
               "baseline": {"metrics": score(baseline, gold), "context_sha256": baseline_context,
                            "member_locators_sha256": baseline_locators},
               "arms": {}}
    query_terms = token_set(questions[key])
    for name, rule in rules.items():
        top = choose(row, baseline, query_terms, rule, chunks, index)
        removed, added = baseline[-1], top[-1]
        token_delta = chunks[added]["token_count"] - chunks[removed]["token_count"]
        if (top[:9] != baseline[:9] or len(top) != 10 or len(set(top)) != 10
                or token_delta > TOKEN_LIMIT):
            raise ValueError(f"Frozen G1 constraint failed: {key} {name}")
        outcome["arms"][name] = {
            "metrics": score(top, gold),
            "replaced_tail": [removed, added] if added != removed else None,
            "added_tail_in_hybrid100": added in row["hybrid100"] if added != removed else None,
            "added_tail_in_onnx100": added in row["onnx100"] if added != removed else None,
            "added_gold_pair": added != removed and added in gold,
            "removed_gold_pair": added != removed and removed in gold,
            "context_sha256": sha(context(top, chunks).encode()),
            "member_locators_sha256": locator_hash(top),
        }
    return outcome


def summarize(rows, name):
    baseline = [row["baseline"] for row in rows]
    candidate = [row["arms"][name] for row in rows]
    pairs = list(zip(baseline, candidate, strict=True))
    deltas = {}
    for key in METRICS:
        values = [b["metrics"][key] - a["metrics"][key] for a, b in pairs]
        deltas[key] = {"improved": sum(v > 0 for v in values), "worsened": sum(v < 0 for v in values),
                       "unchanged": sum(v == 0 for v in values), "mean_delta": statistics.mean(values)}
    healthy = [row for row in rows if row["baseline"]["metrics"]["Recall@10"] == 1]
    regressions = [row["candidate_id"] for row in healthy
                   if row["arms"][name]["metrics"]["Recall@10"] < 1]
    changed = [item for item in candidate if item["replaced_tail"]]
    return {
        "n": len(rows),
        "metrics": {label: {key: statistics.mean(a["metrics"][key] for a in source) for key in METRICS}
                    for label, source in (("baseline", baseline), ("candidate", candidate))},
        "metric_changes": deltas,
        "baseline_perfect_queries": len(healthy),
        "candidate_perfect_queries": sum(item["metrics"]["Recall@10"] == 1 for item in candidate),
        "healthy_regression_ids": regressions,
        "top10_changed": len(changed),
        "context_byte_parity_vs_v4": sum(a["context_sha256"] == b["context_sha256"] for a, b in pairs),
        "member_locator_parity_vs_v4": sum(a["member_locators_sha256"] == b["member_locators_sha256"]
                                           for a, b in pairs),
        "added_gold_pairs_by_stage": dict(Counter(
            "inside_onnx100" if item["added_tail_in_onnx100"] else "outside_onnx100"
            for item in changed if item["added_gold_pair"])),
        "removed_gold_pairs": sum(item["removed_gold_pair"] for item in changed),
    }


def compute():
    manifest, chunks, qrels = inputs()
    pins = {}

    def pinned(path, expected=None):
        raw = checked(path, expected) if expected is not None else path.read_bytes()
        pins[str(path.relative_to(ROOT))] = sha(raw)
        return raw

    g_lock = json.loads(pinned(ROWS.with_name("spec03g_selection_lock.json")))
    rules = {name: tuple(g_lock["policies"][name]) for name in ARMS}
    if g_lock["winner"] is not None or TOKEN_LIMIT != g_lock["token_cap"] or any(
            rules[name] != POLICIES[name] for name in ARMS):
        raise ValueError("Archived G1 lock differs from the original implementation")

    snapshot = read_rows(pinned(BASE / "results_per_query_completed.jsonl",
                                manifest["frozen_sha256"]["results_per_query_completed.jsonl"]))
    ids = [row["candidate_id"] for row in snapshot]
    if len(ids) != 399 or len(set(ids)) != 399:
        raise ValueError("Development snapshot must contain exactly 399 distinct queries")
    selection = json.loads(pinned(BASE / "locked_gate_100_ids.json",
                                  manifest["frozen_sha256"]["locked_gate_100_ids.json"]))
    if ids[:100] != selection["candidate_ids"]:
        raise ValueError("N=100 is not the locked prefix")
    split = manifest["dataset"]["split_receipt"]
    split_receipt = json.loads(pinned(ROOT / split["path"], split["sha256"]))
    development_ids = {row["candidate_id"] for row in split_receipt["per_query_results"]
                       if row["split"].lower() == "development"}
    if not set(ids) <= development_ids:
        raise ValueError("Snapshot contains questions outside the C056 Development split")
    questions = {row["candidate_id"]: row["evaluation_content"]["question"]
                 for row in read_rows(pinned(ROOT / GOLD, manifest["dataset"]["golden"]["file_bytes_sha256"]))
                 if row["candidate_id"] in set(ids)}
    index = make_index(chunks)

    def evaluate(trace, references):
        return [replay_row(row, old, questions, qrels, chunks, index, rules)
                for row, old in zip(trace, references, strict=True)]

    first = read_rows(pinned(TRACE, g_lock["n100_trace_sha256"]))
    n100 = evaluate(first, snapshot[:100])
    historical = json.loads(pinned(RESULTS))
    saved = read_rows(pinned(ROWS, historical["rows_sha256"]))
    if [r["candidate_id"] for r in saved] != ids[:100]:
        raise ValueError("Saved SPEC-03G cohort differs")
    for row, old, archived_result in zip(n100, first, saved, strict=True):
        for name in ARMS:
            outcome = row["arms"][name]
            top = old["final"]["top10"]
            if outcome["replaced_tail"]:
                top = top[:9] + [outcome["replaced_tail"][1]]
            if (top != archived_result["arms"]["V4+" + name]["top10"]
                    or outcome["metrics"] != archived_result["arms"]["V4+" + name]["final"]):
                raise ValueError(f"N=100 historical replay mismatch: {row['candidate_id']} {name}")

    e_receipt = json.loads(pinned(ROWS.with_name("spec03e_results.json")))
    remainder = read_rows(pinned(REMAINDER, e_receipt["remainder_trace_sha256"]))
    if [row["candidate_id"] for row in remainder] != ids[100:]:
        raise ValueError("N=299 trace does not cover the ordered disjoint remainder")
    n299 = evaluate(remainder, snapshot[100:])
    cohorts = {str(len(rows)): {name: summarize(rows, name) for name in ARMS}
               for rows in (n100, n299, n100 + n299)}
    if [cohorts[size][ARMS[0]]["baseline_perfect_queries"] for size in ("100", "299", "399")] != [59, 153, 212]:
        raise ValueError("Frozen healthy-query roster differs")
    for path in (CHUNKS, BASE / "baseline_manifest.json",
                 ROWS.with_name("run_spec03g_coverage.py"), ROWS.with_name("run_spec03c.py"),
                 ROWS.with_name("audit_spec03d.py"), ROWS.with_name("run_spec03d.py")):
        pinned(path)
    return {
        "verdict": "HOLD_BASELINE",
        "scope": "DEVELOPMENT_REPLAY_ONLY",
        "coverage": {"n100": len(n100), "n100_archived_arm_parity": 100, "n299": len(n299),
                     "n100_n299_id_overlap": len(set(ids[:100]) & set(ids[100:])),
                     "n399_includes_n100_and_n299": True, "test_queries_evaluated": 0},
        "candidate": {"rules": rules, "token_cap": TOKEN_LIMIT, "upstream_changed": False,
                      "citation_runtime_parity": "NOT_EXECUTED", "live_context_parity": "NOT_EXECUTED"},
        "inputs_sha256": pins,
        "cohorts": cohorts, "rows": n100 + n299,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify existing output without writing")
    args = parser.parse_args()
    result = compute()
    # Keep one compact line per query while preserving a readable summary.
    rows = result.pop("rows")
    header = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False).removesuffix("\n}")
    payload = (header + ',\n  "rows": [\n' +
               ",\n".join("    " + canonical(row).decode() for row in rows) + "\n  ]\n}\n").encode()
    if args.check:
        if OUT.read_bytes() != payload:
            raise SystemExit("Saved replay output differs")
    else:
        with OUT.open("xb") as stream:
            stream.write(payload)
    print(json.dumps({size: {name: {
        "recall": stats["metrics"]["candidate"]["Recall@10"],
        "mrr": stats["metrics"]["candidate"]["MRR@10"],
        "healthy_drops": len(stats["healthy_regression_ids"]),
        "changes": stats["metric_changes"]["Recall@10"]}
        for name, stats in arms.items()} for size, arms in result["cohorts"].items()}))


if __name__ == "__main__":
    main()
