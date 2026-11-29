"""Recompute frozen-qrels gates for control or candidate rank observations."""
import argparse
import math
from pathlib import Path
import statistics
import sys

sys.dont_write_bytecode=True
from build_isolated_index import BASE, HERE, ROOT, assert_isolated, fingerprint, identity

sys.path.insert(0,str(HERE.parent/"track4_recall"))
from run_spec03c import canonical, checked, dump, inputs, load, read_rows, sha, score, statistics_ms

ROWS=HERE/"spec04b_control_rows.jsonl"
ROLLBACK=HERE/"spec04b_rollback_receipt.json"
OUTPUT=HERE/"spec04b_control_sanity.json"
REPORT=ROOT/"docs/track5/SPEC_04B_ISOLATED_INFRA_AND_CONTROL.md"
TRACE=HERE.parent/"track4_recall/n100_full_rank_trace.jsonl"
KEYS=("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10")


def ordered_reference(manifest):
    frozen=manifest["frozen_sha256"]
    files={n:checked(BASE/n,frozen[n]) for n in
           ("results_per_query.jsonl","results_per_query_completed.jsonl","locked_gate_100_ids.json")}
    first=read_rows(files["results_per_query.jsonl"])
    snapshot=read_rows(files["results_per_query_completed.jsonl"])
    import json
    locked=json.loads(files["locked_gate_100_ids.json"])["candidate_ids"]
    ids=[r["candidate_id"] for r in snapshot]
    if len(ids)!=399 or len(set(ids))!=399 or first!=snapshot[:100] or ids[:100]!=locked:
        raise ValueError("Frozen query order or population differs")
    return snapshot


def rollback_check(path):
    receipt=load(path)
    tag=receipt["tag"]
    dense=HERE/receipt["storage_relative"]
    lexical=HERE/receipt["lexical_relative"]
    assert_isolated(dense,dense.parent)
    assert_isolated(lexical,dense.parent)
    if (receipt["digest"]!=identity(receipt["before"]) or tag!=receipt["digest"][:12]
        or receipt["collection"]!=f"track5_04b_control_{tag}"
        or dense.name!=f"qdrant_{tag}" or lexical.name!=f"bm25_{tag}"):
        raise ValueError("Rollback receipt is not bound to this isolated collection")
    ok=(receipt["collection_absent_after_deactivate"] and receipt["isolated_storage_removed"]
        and not dense.parent.exists() and receipt["protected_bytes_unchanged"]
        and receipt["before"]==receipt["after"]==fingerprint())
    return dict(pass_=bool(ok),tag=tag,collection=receipt["collection"],
                storage=receipt["storage_relative"],lexical=receipt["lexical_relative"],
                method=receipt["method"],points=receipt["points"],qdrant_logical_sha256=receipt["qdrant_logical_sha256"],
                protected_files=len(receipt["before"]),start_ms=receipt["start_ms"],
                receipt_sha256=sha(path.read_bytes()))


def evaluate(rows, references, expected, qrels, known_chunks, healthy):
    values=[]
    regressions=[]
    rank_matches=0
    context_matches=0
    for row,ref,exp in zip(rows,references,expected,strict=True):
        key=ref["candidate_id"]
        gold,h=qrels[key]
        if (row["candidate_id"],row["question_sha256"],exp["candidate_id"])!=(key,h,key):
            raise ValueError(f"Unbound observation for {key}")
        hybrid=row["hybrid100"]
        top=row["final"]["top10"]
        for ranking, size in ((hybrid,100),(top,10)):
            if len(ranking)!=size or len(set(ranking))!=size or not set(ranking)<=known_chunks:
                raise ValueError(f"Invalid canonical ranked IDs for {key}")
        final=score(top,gold)
        baseline=score(ref["final"]["top10"],gold)
        if final!=row["final"]["metrics"] or baseline!=ref["final"]["metrics"]:
            raise ValueError(f"Reported metrics disagree with frozen qrels for {key}")
        if key in healthy and final["Recall@10"]<1:
            regressions.append(dict(candidate_id=key,recall=final["Recall@10"]))
        rank_matches+=top==exp["final"]["top10"]
        context_matches+=row["context_sha256"]==exp["context_sha256"]
        values.append((len(gold.intersection(hybrid))/len(gold),final,baseline))
        if not math.isfinite(row["t_total_ms"]) or row["t_total_ms"]<=0:
            raise ValueError(f"Invalid latency for {key}")
        if not math.isfinite(row["peak_rss_mb"]) or row["peak_rss_mb"]<=0:
            raise ValueError(f"Invalid RSS for {key}")
    n=len(values)
    metrics={k:statistics.mean(v[1][k] for v in values) for k in KEYS}
    base={k:statistics.mean(v[2][k] for v in values) for k in KEYS}
    return dict(n=n,hybrid100_recall=statistics.mean(v[0] for v in values),final=metrics,baseline_final=base,
        healthy_total=sum(r["candidate_id"] in healthy for r in references),healthy_regressions=regressions,
        top10_parity=rank_matches,context_parity=context_matches,
        latency_ms=statistics_ms([r["t_total_ms"] for r in rows]),
        peak_rss_mb=max(r["peak_rss_mb"] for r in rows))


def compare(args):
    manifest,chunks,qrels=inputs()
    references=ordered_reference(manifest)
    all_healthy={r["candidate_id"] for r in references if score(
        r["final"]["top10"],qrels[r["candidate_id"]][0])["Recall@10"]==1}
    first_healthy=all_healthy&{r["candidate_id"] for r in references[:100]}
    if (len(first_healthy),len(all_healthy))!=(59,212):
        raise ValueError("Frozen healthy populations differ")
    raw=args.rows.read_bytes()
    all_rows=read_rows(raw)
    warm=[r for r in all_rows if r["phase"]=="warmup"]
    rows=[r for r in all_rows if r["phase"]=="steady"]
    n=len(rows)
    if n not in (100,299,399) or len(all_rows)!=n+len(warm):
        raise ValueError("Expected 100, 299, or 399 steady observations")
    selected=references[100:] if n==299 else references[:n]
    expected=read_rows(args.expected.read_bytes()) if args.expected else selected
    expected=[row for row in expected if row.get("phase","steady")=="steady"]
    groups={}
    ranges=((100,slice(0,100)),(299,slice(100,None)),(399,slice(None))) if n==399 else ((n,slice(None)),)
    for size,part in ranges:
        groups[str(size)]=evaluate(rows[part],selected[part],expected[part],qrels,chunks.keys(),all_healthy)
    rb=rollback_check(args.rollback)
    gates={"rollback":rb["pass_"],"healthy_per_query":all(not g["healthy_regressions"] for g in groups.values()),
           "expected_outputs":all(g["top10_parity"]==g["context_parity"]==g["n"] for g in groups.values())}
    if args.mode=="control":
        if n!=100 or args.expected or len(warm)!=1:
            raise ValueError("Control requires one warmup and the immutable N=100 reference")
        audit=load(HERE.parent/"track4_recall/spec03d_coverage_audit.json")
        trace=read_rows(checked(TRACE,audit["trace_sha256"]))
        fields=("candidate_id","dense100","sparse100","hybrid100","onnx100","quota100","character800")
        gates["full_stage_parity"]=all(all(old[k]==new[k] for k in fields)
                                        for old,new in zip(trace,rows,strict=True))
        group=groups["100"]
        gates["locked_metrics"]=(group["hybrid100_recall"]==.845 and
                                  group["final"]["Recall@10"]==.729 and group["final"]==group["baseline_final"])
    else:
        gates["final_recall_and_early_metrics"]=all(
            group["final"]["Recall@10"]>=max({"100":.85,"399":.75}.get(size,0),
                                             group["baseline_final"]["Recall@10"])
            and all(group["final"][k]>=group["baseline_final"][k]
                    for k in ("Recall@1","Recall@3","Recall@5","MRR@10"))
            for size,group in groups.items())
    return dict(pass_=all(gates.values()),mode=args.mode,gates=gates,populations=groups,
                healthy_ids={"100":sorted(first_healthy),"399":sorted(all_healthy)},
                latency_scope="Live retrieval through Context, warmup excluded",
                warmup_ms=[r["t_total_ms"] for r in warm],
                rows_sha256=sha(raw),qrels_sha256=manifest["dataset"]["gold_mapping_sha256"],
                rollback=rb)


def render(result):
    g=result["populations"]["100"]
    rb=result["rollback"]
    l=g["latency_ms"]
    return f"""# SPEC-04B — Isolated infrastructure and frozen V4 control

**{'PASS' if result['pass_'] else 'FAIL'}** · One excluded warmup and 100 live locked Development queries.

The builder cloned the frozen SQLite snapshot into a new Track 5 scratch root, renamed its local collection metadata and directory, and copied the three pinned BM25 inputs byte for byte. The worker used a private copy of that isolated collection, verified the frozen logical point/vector/payload digest at startup, and reused its handle. Retrieval, Qdrant scores, sparse scoring, the 100 ONNX pairs and Context assembly were unchanged. No structural chunking, same-Locator retrieval, or later experiment ran.

| Gate | Expected | Observed | Result |
|---|---|---|---|
| Hybrid100 macro Recall | 0.845000 | {g['hybrid100_recall']:.6f} | {'PASS' if result['gates']['locked_metrics'] else 'FAIL'} |
| Final Recall@10 and MRR@10 | 0.729000 / 0.632984 | {g['final']['Recall@10']:.6f} / {g['final']['MRR@10']:.6f} | {'PASS' if result['gates']['locked_metrics'] else 'FAIL'} |
| Individual healthy N=100 | no loss across 59 | {len(g['healthy_regressions'])}/{g['healthy_total']} losses | {'PASS' if result['gates']['healthy_per_query'] else 'FAIL'} |
| Healthy N=399 roster | 212 frozen IDs | {len(result['healthy_ids']['399'])} verified IDs | PASS — roster only |
| Ordered Top-10 and Context | 100/100 each | {g['top10_parity']}/100 and {g['context_parity']}/100 | {'PASS' if result['gates']['expected_outputs'] else 'FAIL'} |
| Full stage rankings | exact SPEC-03D parity | {'Exact' if result['gates']['full_stage_parity'] else 'Mismatch'} | {'PASS' if result['gates']['full_stage_parity'] else 'FAIL'} |
| Live total mean / p50 / p95 ms | capture required | {l['mean']:.3f} / {l['p50']:.3f} / {l['p95']:.3f} | PASS — recorded |
| Peak RSS MB | capture required | {g['peak_rss_mb']:.3f} | PASS — recorded |
| Storage and rollback | no source changes | {rb['protected_files']} source files hash matched; isolated collection and scratch removed | {'PASS' if rb['pass_'] else 'FAIL'} |

Final Recall@1 / @3 / @5 was {g['final']['Recall@1']:.6f} / {g['final']['Recall@3']:.6f} / {g['final']['Recall@5']:.6f}. Startup took {rb['start_ms']:.3f} ms and the excluded warmup took {result['warmup_ms'][0]:.3f} ms. Peak RSS is the worker-process high-water mark. The timings characterize the control on this host. A matched candidate latency budget comparison remains future work.

The physical collection was `{rb['collection']}`. Its temporary data was under `benchmarks/track5_structural/{rb['storage']}`; lexical artifacts were under `{rb['lexical']}` in that directory's sibling path within the same scratch root. After the worker closed, the drill deleted the isolated collection and verified its absence, then removed the isolated Qdrant and lexical storage. The verifier checked baseline hashes before and after teardown and confirmed the frozen reference remains available. The frozen SHA-256 qrels identity is `{result['qrels_sha256']}`. Historical C056 Test was outside the run.

Verify the committed observations, summary, and report with `python3 -B benchmarks/track5_structural/verify_gates.py --check`. Candidate verification accepts `--mode candidate --rows <jsonl> --expected <jsonl> --rollback <receipt>` and prints machine-readable results. Expected parity defaults to frozen V4. Candidate mode reports N=299 separately when present and a query-weighted N=399 rollup when all rows are provided. Latency and RSS are measured gates here. Adoption requires a separate matched budget check.

**Supervisor handoff** · Approve SPEC-04C explicitly before structural experiments.
"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows",type=Path,default=ROWS)
    parser.add_argument("--rollback",type=Path,default=ROLLBACK)
    parser.add_argument("--expected",type=Path)
    parser.add_argument("--mode",choices=("control","candidate"),default="control")
    operation=parser.add_mutually_exclusive_group()
    operation.add_argument("--write-control",action="store_true")
    operation.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if (args.write_control or args.check) and (args.mode!="control" or args.rows!=ROWS or args.rollback!=ROLLBACK):
        parser.error("Committed artifacts can only be written or checked with the default control inputs")
    result=compare(args)
    if args.write_control:
        dump(OUTPUT,result)
        REPORT.write_text(render(result),encoding="utf-8")
    if args.write_control or args.check:
        saved=load(OUTPUT)
        if canonical(saved)!=canonical(result) or REPORT.read_text(encoding="utf-8")!=render(result):
            raise ValueError("Reloaded summary or report differs")
    print(canonical(result if not (args.check or args.write_control) else result["gates"]).decode())
    if not result["pass_"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
