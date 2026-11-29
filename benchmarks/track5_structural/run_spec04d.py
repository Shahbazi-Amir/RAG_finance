"""Evaluate one frozen first-stage expansion arm against clean V4."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import statistics as st
import subprocess
import sys
import time
from unittest.mock import patch

sys.dont_write_bytecode=True
from run_spec04c import GOLD, ROOT, HERE, canonical, dump, load, read_rows, references, sha, score, statistics_ms
from run_spec03d import ANCHOR, HOOK, exp
from build_isolated_index import build, fingerprint, redirect
import run_interleaved_ab as ab

LOCK=HERE/"spec04d_rule_lock.json"
OUT=HERE/"spec04d_results.json"
REPORT=ROOT/"docs/track5/SPEC_04D_BM25_DENSE_EXPANSION.md"
METRICS=("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10")
# Forms are expressed in the frozen Persian analyzer's joined-ZWNJ representation.
RULE={
    "dense_depth":150,"sparse_depth":150,"hybrid_depth":100,
    "dense_weight":0.4,"sparse_weight":0.6,"onnx_pairs":100,
    "aliases":[["جیمپاستارت","جامپاستارت"],["دلالی","واسطهگری"],
               ["ضمانتنامه","گارانتی"],["وامدهی","لندتک"],
               ["رمزپویا","رمزیکبارمصرف"],["مالیاتستانی","مالیاتگیری"]],
    "expansion":"One missing alternate per matching group at half the original query term frequency.",
    "gates":{"Hybrid100":.890,"Recall@10":.800,"healthy_regressions":0},
}


def lock_rule(check):
    result=load(HERE/"spec04c_results.json")
    clean=result["cohorts"]["100"]["control"]
    assert result["verdict"]=="HOLD_BASELINE"
    assert (clean["metrics"]["Hybrid100"],clean["metrics"]["Recall@10"],clean["healthy"])==(.845,.729,59)
    assert round(clean["metrics"]["MRR@10"],6)==.632984 and not clean["healthy_regressions"]
    lock=dict(rule=RULE,source="Frozen V4",
              clean_control_sha256=clean["rows_sha256"],
              qrels_sha256=load(HERE/"spec04b_control_sanity.json")["qrels_sha256"])
    if LOCK.exists() or check:
        if load(LOCK)!=lock:
            raise ValueError("SPEC-04D lock differs")
    else:
        dump(LOCK,lock)
    return lock,clean


def paths(n):
    return (HERE/f"spec04d_{n}_rows.jsonl",HERE/f"spec04d_{n}_rollback.json")


def execute(n,snapshot,qrels,lock):
    path,receipt_path=paths(n)
    if path.exists() and receipt_path.exists():
        return
    if path.exists() or receipt_path.exists():
        raise FileExistsError("Inspect partial artifacts before restarting")
    references=snapshot[:100] if n==100 else snapshot[100:]
    questions={r["candidate_id"]:r["evaluation_content"]["question"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    before=fingerprint()
    if before!=load(HERE/"spec04b_rollback_receipt.json")["before"] or len(before)!=17:
        raise ValueError("Frozen SPEC-04B reference fingerprints differ")
    timing={}
    captured={}
    expansions={}
    started=time.perf_counter()

    def expand(counts):
        expansions.clear()
        for left,right in RULE["aliases"]:
            if bool(counts.get(left))==bool(counts.get(right)):
                continue
            present,alternate=(left,right) if counts.get(left) else (right,left)
            counts[alternate]=counts[present]*.5
            expansions[alternate]=counts[alternate]

    def capture(dense_ids,docs,chosen,hybrid,onnx,quota,char):
        captured.update(dense150=dense_ids,sparse150=[docs[i] for i in chosen],
                        hybrid100=hybrid,onnx100=onnx)

    with build(before,namespace="track5_04d_lexical",structure=lock) as (dense,lexical,name,receipt), \
         ExitStack() as stack,path.open("x") as out:
        artifact=lexical/f"structure_{receipt['tag']}.json"
        if load(artifact)!=lock:
            raise ValueError("Isolated lexical policy differs")
        with redirect(exp,dense,lexical,name):
            pinned=exp.baseline.pinned
            def instrument(path,digest):
                raw=pinned(path,digest)
                if path!=exp.baseline.ENGINE:
                    return raw
                edits={
                    ANCHOR:ANCHOR+HOOK,
                    b"query=vector.tolist(), limit=100,":b"query=vector.tolist(), limit=150,",
                    b"len(dense_ids) == len(set(dense_ids)) == 100":b"len(dense_ids) == len(set(dense_ids)) == 150",
                    b"np.lexsort((positive, -sparse_scores[positive]))][:100]":
                        b"np.lexsort((positive, -sparse_scores[positive]))][:150]",
                    b"    documents = list(rows(docs_path))":
                        b"    documents = list(rows(docs_path)); _expansion(query_counts)",
                }
                for old,new in edits.items():
                    if raw.count(old)!=1:
                        raise ValueError(f"Frozen source anchor differs {old!r}")
                    raw=raw.replace(old,new,1)
                return raw
            with patch.object(exp.baseline,"pinned",instrument):
                retrieve,lines,_,logical=exp.prepare_worker(stack,timing)
        receipt.update(qdrant_logical_sha256=logical,start_ms=(time.perf_counter()-started)*1000,
                       rule_lock_sha256=sha(LOCK.read_bytes()))
        retrieve.__globals__.update(_expansion=expand,_spec03d_capture=capture)
        for i,old in enumerate([references[0],*references]):
            key=old["candidate_id"]
            gold,digest=qrels[key]
            assert sha(questions[key].encode())==digest
            captured.clear()
            row=exp.observation(retrieve,lines,timing,(key,questions[key],gold),"steady" if i else "warmup")
            out.write(canonical({**row,**captured,**ab.memory(),"expansions":dict(expansions)}).decode()+"\n")
            out.flush()
            print(f"04D {i}/{n} {row['t_total_ms']:.3f} ms",flush=True)
    after=fingerprint()
    receipt.update(before=before,after=after,protected_bytes_unchanged=before==after)
    if not all(receipt[k] for k in ("collection_absent_after_deactivate","isolated_storage_removed",
                                    "protected_bytes_unchanged")):
        raise ValueError("Rollback failed")
    dump(receipt_path,receipt)


def load_candidate(n, lock):
    path,rbpath=paths(n)
    raw=path.read_bytes()
    rows=read_rows(raw)
    rb=load(rbpath)
    if (len(rows)!=n+1 or rows[0]["phase"]!="warmup"
        or rb["rule_lock_sha256"]!=sha(LOCK.read_bytes())
        or rb["structure_sha256"]!=sha(canonical(lock))
        or not rb["collection"].startswith("track5_04d_lexical_")
        or rb["before"]!=rb["after"] or rb["before"]!=fingerprint()
        or len(rb["before"])!=17 or (HERE/rb["storage_relative"]).parent.exists()
        or not all(rb[k] for k in ("collection_absent_after_deactivate","isolated_storage_removed",
                                   "protected_bytes_unchanged"))):
        raise ValueError("Incomplete run or rollback receipt mismatch")
    return rows[1:],dict(collection=rb["collection"],tag=rb["tag"],protected_hashes=len(rb["before"]),
        rollback=True,rows_sha256=sha(raw),receipt_sha256=sha(rbpath.read_bytes()),
        warmup_ms=rows[0]["t_total_ms"],startup_ms=rb["start_ms"])


def compare(observed,reference,qrels):
    healthy=0
    losses=[]
    metrics=[]
    for row,old in zip(observed,reference,strict=True):
        key=old["candidate_id"]
        gold,digest=qrels[key]
        if row["phase"]!="steady" or (row["candidate_id"],row["question_sha256"])!=(key,digest):
            raise ValueError("Locked ID or phase differs")
        hybrid=row["hybrid100"]
        if len(hybrid)!=100 or len(set(hybrid))!=100 or set(hybrid)!=set(row["onnx100"]):
            raise ValueError("Candidate membership or 100-pair budget differs")
        if score(row["final"]["top10"],gold)!=row["final"]["metrics"]:
            raise ValueError("Metrics differ from frozen qrels")
        if score(old["final"]["top10"],gold)["Recall@10"]==1:
            healthy+=1
            if row["final"]["metrics"]["Recall@10"]<1:
                losses.append(key)
        metrics.append({**row["final"]["metrics"],"Hybrid100":len(gold.intersection(hybrid))/len(gold)})
    memory=[r.get("peak_rss_mb") for r in observed]
    return dict(n=len(observed),healthy=healthy,healthy_regressions=losses,
                metrics={k:st.mean(r[k] for r in metrics) for k in ("Hybrid100",*METRICS)},
                total_ms=statistics_ms([r["t_total_ms"] for r in observed]),
                peak_rss_mb=max(memory) if all(v is not None for v in memory) else None)


def summarize(check):
    lock,clean=lock_rule(check)
    _,_,qrels,refs=references()
    path=HERE/"spec04c_control_100_rows.jsonl"
    raw=path.read_bytes()
    if sha(raw)!=clean["rows_sha256"]:
        raise ValueError("04C clean control digest differs")
    control=read_rows(raw)[1:]
    if any(any(r[k]!=s[k] for k in ("candidate_id","pre_rerank","post_rerank","final","context_sha256"))
           for r,s in zip(control,refs[:100],strict=True)):
        raise ValueError("Control differs from frozen V4")
    if not check:
        execute(100,refs,qrels,lock)
    candidate,receipt=load_candidate(100,lock)
    base,new=compare(control,refs[:100],qrels),compare(candidate,refs[:100],qrels)
    targets=load(HERE.parent/"track4_recall/spec03d_coverage_audit.json")["outside_pairs"]
    assert len(targets)==30 and len({r["candidate_id"] for r in targets})==21
    old_by_id={r["candidate_id"]:r for r in control}
    cand_by_id={r["candidate_id"]:r for r in candidate}
    audited=[]
    for pair in targets:
        key,cid=pair["candidate_id"],pair["chunk_id"]
        row=cand_by_id[key]
        baseline=old_by_id[key]
        audited.append(dict(candidate_id=key,chunk_id=cid,category=pair["category"],
            control_hybrid=cid in baseline["hybrid100"],control_final=cid in baseline["final"]["top10"],
            dense150=cid in row["dense150"],sparse150=cid in row["sparse150"],
            union150=cid in set(row["dense150"])|set(row["sparse150"]),
            hybrid=cid in row["hybrid100"],final=cid in row["final"]["top10"]))
    flags=("control_hybrid","control_final","dense150","sparse150","union150","hybrid","final")
    def count(rows):
        return {k:sum(r[k] for r in rows) for k in flags}
    parts={k:count([r for r in audited if r["category"]==k])
           for k in sorted({r["category"] for r in audited})}
    advance=(new["metrics"]["Hybrid100"]>=.89 and new["metrics"]["Recall@10"]>=.8
             and new["healthy"]==59 and not new["healthy_regressions"])
    results=dict(n100_gate=advance,cohorts={"100":{"control":base,"lexical":new}},
                 target_pairs=audited,target_totals=count(audited),target_by_category=parts,
                 alias_eligible_queries=sum(bool(r["expansions"]) for r in candidate),
                 lock_sha256=sha(LOCK.read_bytes()),rollback={"100":receipt},
                 shortfall={"Hybrid100":max(0,.89-new["metrics"]["Hybrid100"]),
                            "Recall@10":max(0,.8-new["metrics"]["Recall@10"])})
    if advance:
        if not check:
            execute(299,refs,qrels,lock)
        tail,tail_rb=load_candidate(299,lock)
        p=HERE.parent/"track4_recall/spec03e_n299_rank_trace.jsonl"
        tail_raw=p.read_bytes()
        if sha(tail_raw)!=load(HERE.parent/"track4_recall/spec03e_results.json")["remainder_trace_sha256"]:
            raise ValueError("Clean disjoint trace digest differs")
        old_tail=read_rows(tail_raw)
        if any(any(r[k]!=s[k] for k in ("pre_rerank","post_rerank","final","context_sha256"))
               for r,s in zip(old_tail,refs[100:],strict=True)):
            raise ValueError("Disjoint baseline trace differs")
        for n,a,b,r in ((299,old_tail,tail,refs[100:]),(399,control+old_tail,candidate+tail,refs)):
            results["cohorts"][str(n)]={"control":compare(a,r,qrels),"lexical":compare(b,r,qrels)}
        results["rollback"]["299"]=tail_rb
        roll=results["cohorts"]["399"]["lexical"]
        advance=roll["healthy"]==212 and not roll["healthy_regressions"]
    results["verdict"]="ADOPT_FOR_04E" if advance else "HOLD_BASELINE"
    return results


def render(results):
    a,b=[results["cohorts"]["100"][k] for k in ("control","lexical")]
    target=results["target_totals"]
    rollback=results["rollback"]["100"]
    lines=["# SPEC-04D — First-stage BM25, Dense and query expansion","",
           f"**{results['verdict']}**","",
           f"The isolated collection was `{rollback['collection']}`. "
           "The experiment branched from clean Frozen V4. It reused the pinned point vectors and "
           "BM25 postings, widened both channel cutoffs from 100 to 150, and used the original "
           "0.40 Dense / 0.60 Sparse min-max fusion to choose 100 candidates. The frozen Persian "
           "analyzer handled letter forms, digits and ZWNJ. The isolated policy added at most one missing "
           "alias per reviewed finance/legal/entity group at half the matched term's weight. "
           "The query text sent to E5, ONNX and Context assembly stayed fixed. No 04C structural "
           "grouping, model change or qrels change was used.","",
           f"Rule lock SHA-256 is `{results['lock_sha256']}`. "
           f"Alias expansion activated on {results['alias_eligible_queries']}/100 questions. "
           "The combined arm measures widening and aliasing together. It does not isolate the causal "
           "contribution of either change.","",
           "| N=100 metric | Clean V4 | 04D | Target |","|---|---:|---:|---:|"]
    for key in ("Hybrid100",*METRICS):
        target_label={"Hybrid100":"≥0.890","Recall@10":"≥0.800"}.get(key,"report")
        lines.append(f"| {key} | {a['metrics'][key]:.6f} | {b['metrics'][key]:.6f} | {target_label} |")
    lines.append(f"| Healthy regressions | {len(a['healthy_regressions'])}/59 | "
                 f"{len(b['healthy_regressions'])}/59 | 0/59 |")
    for key in ("mean","p50","p95"):
        lines.append(f"| Total {key} ms | {a['total_ms'][key]:.3f} | {b['total_ms'][key]:.3f} | observed |")
    lines.extend([f"| Peak RSS MB | {a['peak_rss_mb']:.3f} | {b['peak_rss_mb']:.3f} | observed |","",
           "Controls are live clean-V4 timings archived by SPEC-04C. The 04D timings are a separate "
           "live run from retrieval through Context. Both exclude one warmup. Latency differences "
           "may include host variability.","",
           "| Target pairs | Clean Hybrid/Final | Dense150 | Sparse150 | Union | 04D Hybrid/Final |",
           "|---|---:|---:|---:|---:|---:|"])
    def line(k,v):
        return (f"| {k} | {v['control_hybrid']} / {v['control_final']} | {v['dense150']} | "
                f"{v['sparse150']} | {v['union150']} | {v['hybrid']} / {v['final']} |")
    lines.append(line("All 30",target))
    lines.extend(line(k,v) for k,v in results["target_by_category"].items())
    lines.extend(["",f"Collection teardown and scratch removal passed. All {rollback['protected_hashes']}/17 "
                  "reference hashes matched. The baseline and prior 04C evidence remained read-only.",""])
    if results["n100_gate"]:
        for n in ("299","399"):
            base,arm=[results["cohorts"][n][k] for k in ("control","lexical")]
            lines.append(f"- N={n} Hybrid100 {base['metrics']['Hybrid100']:.6f} → "
                f"{arm['metrics']['Hybrid100']:.6f}, Final Recall@10 {base['metrics']['Recall@10']:.6f} → "
                f"{arm['metrics']['Recall@10']:.6f}, MRR@10 {base['metrics']['MRR@10']:.6f} → "
                f"{arm['metrics']['MRR@10']:.6f}, healthy losses {len(arm['healthy_regressions'])}/{arm['healthy']}.")
    else:
        gap=results["shortfall"]
        lines.append(f"N=100 did not pass. Hybrid100 shortfall was {gap['Hybrid100']:.6f} and "
                f"Final Recall@10 shortfall was {gap['Recall@10']:.6f}. N=299 and N=399 were skipped. "
                "No post-hoc tuning was performed.")
    lines.extend(["","Recompute the report from saved rows with "
                 "`python3 -B benchmarks/track5_structural/run_spec04d.py --check`. SPEC-04E awaits review.",""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    result=summarize(args.check)
    text=render(result)
    if not args.check:
        dump(OUT,result)
        REPORT.write_text(text,encoding="utf-8")
    if load(OUT)!=result or REPORT.read_text(encoding="utf-8")!=text:
        raise ValueError("Reloaded result or report differs")
    print(result["verdict"])
