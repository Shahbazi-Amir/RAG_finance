"""Validate the fixed SPEC-03D promotion rule on the disjoint Development remainder."""
import argparse
import statistics

from run_spec03d import TRACE, capture_trace, validate_row
from run_spec03c import BASE, HERE, ROOT, canonical, checked, context, dump, inputs, load, read_rows, sha, score, statistics_ms
from audit_spec03d import rrf

AUDIT = HERE / "spec03d_coverage_audit.json"
LOCK = HERE / "spec03e_rule_lock.json"
REMAINDER = HERE / "spec03e_n299_rank_trace.jsonl"
OUT = HERE / "spec03e_results.json"
REPORT = ROOT / "docs/track4/SPEC_03E_N299_VALIDATION.md"
RULE = dict(quota_weight=.8, character_weight=1-.8, promotion_depth=10, rrf_k=10,
            replaced_rank=10, require_strict_onnx_and_quota_preference=True)
METRICS = ("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10","HitRate@10")


def apply(row):
    quota_list=row["quota100"]
    onnx_list=row["onnx100"]
    top=rrf(quota_list,row["character800"],RULE["quota_weight"])
    quota={cid:i for i,cid in enumerate(quota_list,1)}
    onnx={cid:i for i,cid in enumerate(onnx_list,1)}
    tail=top[-1]
    for cid in onnx_list[:RULE["promotion_depth"]]:
        if cid not in top and tail in onnx and onnx[cid]<onnx[tail] and quota[cid]<quota[tail]:
            return top[:9]+[cid]
    return top


def freeze(check):
    audit=load(AUDIT)
    selected=audit["best_early_cutoff_protected"]
    assert all(selected[k]==RULE[k] for k in ("quota_weight","character_weight","promotion_depth"))
    assert audit["baseline"]["Recall@10"]==.729 and round(selected["metrics"]["Recall@10"],6)==.735667
    lock=dict(rule=RULE,source_audit_sha256=sha(AUDIT.read_bytes()),source_trace_sha256=audit["trace_sha256"],
              gate="Strictly higher Final Recall@10 on N=299 and N=399, with no drop at Recall@1/3/5 on N=299.")
    if LOCK.exists() or check:
        assert load(LOCK)==lock
    else:
        dump(LOCK,lock)
    return audit


def evidence(row, old, gold, chunks):
    validate_row(row,old,gold)
    original=row["final"]["top10"]
    if rrf(row["quota100"],row["character800"],.75)!=original:
        raise ValueError("Baseline final fusion differs")
    top=apply(row)
    baseline_hash=sha(context(original,chunks).encode())
    if baseline_hash!=row["context_sha256"]:
        raise ValueError("Baseline Context cannot be reproduced")
    return dict(candidate_id=row["candidate_id"], baseline=score(original,gold), candidate=score(top,gold),
        candidate_top10=top, context_exact=sha(context(top,chunks).encode())==baseline_hash,
        changed=top!=original, archived_total_ms=old["t_total_ms"], capture_total_ms=row["t_total_ms"])


def rollup(rows):
    data={arm:{k:statistics.mean(r[arm][k] for r in rows) for k in METRICS}
          for arm in ("baseline","candidate")}
    data["delta"]={k:data["candidate"][k]-data["baseline"][k] for k in METRICS}
    return dict(n=len(rows),metrics=data,changed=sum(r["changed"] for r in rows),
                context_exact=sum(r["context_exact"] for r in rows),
                archived_t_total_ms=statistics_ms([r["archived_total_ms"] for r in rows]),
                trace_capture_t_total_ms=statistics_ms([r["capture_total_ms"] for r in rows]),
                candidate_end_to_end_t_total_ms=None)


def run(check, capture_only):
    audit=freeze(check)
    manifest,chunks,qrels=inputs()
    first=read_rows(checked(TRACE,audit["trace_sha256"]))
    snapshot=read_rows(checked(BASE/"results_per_query_completed.jsonl",
        manifest["frozen_sha256"]["results_per_query_completed.jsonl"]))
    ids=[r["candidate_id"] for r in snapshot]
    if len(ids)!=399 or len(set(ids))!=399 or ids[:100]!=[r["candidate_id"] for r in first]:
        raise ValueError("Disjoint snapshot binding failed")
    if not check:
        capture_trace(REMAINDER,snapshot[100:],qrels)
    if capture_only:
        return
    tail=read_rows(REMAINDER.read_bytes())
    if len(tail)!=299:
        raise ValueError("Incomplete disjoint capture")
    rows=[evidence(r,old,qrels[old["candidate_id"]][0],chunks)
          for r,old in zip(first+tail,snapshot,strict=True)]
    populations={str(n):rollup(group) for n,group in ((100,rows[:100]),(299,rows[100:]),(399,rows))}
    assert populations["100"]["metrics"]["baseline"]["Recall@10"]==audit["baseline"]["Recall@10"]
    for metric in METRICS:
        assert populations["100"]["metrics"]["candidate"][metric]==audit["best_early_cutoff_protected"]["metrics"][metric]
    adopt=(all(populations[n]["metrics"]["delta"]["Recall@10"]>0 for n in ("299","399"))
           and all(populations["299"]["metrics"]["delta"][f"Recall@{k}"]>=0 for k in (1,3,5)))
    result=dict(verdict="ADOPT_FOR_CANDIDATE_TRACK" if adopt else "HOLD_BASELINE",
                lock_sha256=sha(LOCK.read_bytes()),remainder_trace_sha256=sha(REMAINDER.read_bytes()),
                snapshot_sha256=manifest["frozen_sha256"]["results_per_query_completed.jsonl"],
                qrels_sha256=manifest["dataset"]["gold_mapping_sha256"],populations=populations,rows=rows)
    if not check:
        dump(OUT,result)
        REPORT.write_text(render(result),encoding="utf-8")
    actual=load(OUT)
    if canonical(actual)!=canonical(result) or REPORT.read_text(encoding="utf-8")!=render(actual):
        raise ValueError("Reloaded summary or report differs")
    print("Verified frozen rule, disjoint rows, rollup and report")


def render(result):
    lines=["# SPEC-03E — Frozen promotion validation", "",f"**{result['verdict']}**","",
           "Frozen SPEC-03D rule uses quota/character weights 0.80/0.20, RRF k=10, "
           "and at most one ONNX Top-10 omission promoted into final rank 10 when it beats "
           "the tail under both ONNX and quota order. No parameter changes were made after selection.",
           "",f"Rule lock SHA-256 is `{result['lock_sha256']}`.","",
           "N=100 is the selection prefix. N=299 is the disjoint remainder of the same Development "
           "snapshot. N=399 is their query-weighted rollup. This is not the C056 Test split. "
           "Every captured baseline list, question hash and Context hash was checked against the "
           "frozen snapshot before replay.", "",
           "| Cohort | Metric | Baseline | Frozen rule | Delta |","|---|---|---:|---:|---:|"]
    for n,v in result["populations"].items():
        for k in METRICS:
            m=v["metrics"]
            lines.append(f"| N={n} | {k} | {m['baseline'][k]:.6f} | {m['candidate'][k]:.6f} | {m['delta'][k]:+.6f} |")
    lines.extend(["", "The gate requires positive Final Recall@10 delta on both N=299 and N=399 "
                  "and no N=299 drop at Recall@1/3/5.", "",
                  "| Cohort | Changed Top10 | Exact Context hashes | Archived mean total ms | Trace capture mean total ms |",
                  "|---|---:|---:|---:|---:|"])
    for n,v in result["populations"].items():
        lines.append(f"| N={n} | {v['changed']} | {v['context_exact']} | "
                     f"{v['archived_t_total_ms']['mean']:.3f} | {v['trace_capture_t_total_ms']['mean']:.3f} |")
    lines.extend(["", "Trace capture timings are measured with Qdrant reuse and unchanged ONNX100. "
                  "Candidate ranking and Context are replayed from those captures. The candidate "
                  "end-to-end wall time is unmeasured. Archived timing includes the frozen snapshot "
                  "conditions and should not be interpreted as a matched speed comparison.", "",
                  "Verify with `python3 -B benchmarks/track4_recall/run_spec03e.py --check`.", ""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--capture-only",action="store_true")
    args=parser.parse_args()
    run(args.check,args.capture_only)
