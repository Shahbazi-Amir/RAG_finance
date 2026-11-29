"""Live isolated 04C control and bounded structure arm, with gated validation."""
import argparse
from contextlib import ExitStack
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import statistics as st
import subprocess
import sys
import time
from unittest.mock import patch

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"track4_recall"))
from audit_spec03d import token_set
from run_spec03c import GOLD, ROOT, canonical, dump, inputs, load, read_rows, sha, score, statistics_ms
from run_spec03d import ANCHOR, HOOK, exp
import run_interleaved_ab as ab
from build_isolated_index import build, fingerprint, redirect
from verify_gates import ordered_reference

OUT=HERE/"spec04c_results.json"
LOCK=HERE/"spec04c_rule_lock.json"
REPORT=ROOT/"docs/track5/SPEC_04C_STRUCTURAL_CHUNKING_EVAL.md"
RULE=dict(anchors=10,max_additions=4,neighbor_distance=1,window_chars=220,
          query_term_scoring="NFKC diagnostic term overlap; fixed-corpus IDF",
          canonical_projection="Selected original child only; no parent or rendered-neighbor credit")
METRICS=("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10")


def layout_for(chunks):
    locations=defaultdict(set)
    groups=defaultdict(lambda:defaultdict(set))
    for cid,chunk in chunks.items():
        for member in chunk["member_locators"]:
            locations[canonical(member["locator"])].add(cid)
        region=(chunk["source_id"],canonical(chunk["boundary_metadata"].get("region_key")))
        groups[region][chunk["chunk_index"]].add(cid)
    layout={}
    for cid,chunk in chunks.items():
        same=set().union(*(locations[canonical(m["locator"])] for m in chunk["member_locators"]))
        region=(chunk["source_id"],canonical(chunk["boundary_metadata"].get("region_key")))
        g=groups[region]
        i=chunk["chunk_index"]
        prev=sorted(g.get(i-1,()))
        following=sorted(g.get(i+1,()))
        layout[cid]=dict(locator_siblings=sorted(same-{cid}),previous=prev,next=following)
    return {"rule":RULE,"relations":layout}


def hooks(layout,chunks):
    relation=layout["relations"]
    terms={cid:token_set(row["content"]) for cid,row in chunks.items()}
    frequency=Counter(t for words in terms.values() for t in words)
    idf={k:math.log((len(chunks)+1)/(n+1)) for k,n in frequency.items()}
    injected={}
    replaced=[]

    def promote(order,question):
        injected.clear()
        replaced.clear()
        occupied=set(order)
        words=token_set(question)
        proposed={}
        for anchor in order[:RULE["anchors"]]:
            links=relation[anchor]
            for cid in (*links["locator_siblings"],*links["previous"],*links["next"]):
                if cid not in occupied:
                    proposed.setdefault(cid,anchor)
        def weight(cid):
            return math.fsum(idf.get(t,0) for t in sorted(words&terms[cid]))
        candidates=sorted((cid for cid in proposed if weight(cid)>0),
                          key=lambda cid:(-weight(cid),cid))
        for cid,tail in zip(candidates[:RULE["max_additions"]],reversed(order)):
            if weight(cid)<=weight(tail):
                break
            injected[cid]=proposed[cid]
            replaced.append(tail)
        return [cid for cid in order if cid not in replaced]+list(injected)

    def text(cid):
        original=chunks[cid]["content"]
        if cid not in injected:
            return original
        link=relation[cid]
        width=RULE["window_chars"]
        before=chunks[link["previous"][0]]["content"][-width:] if link["previous"] else ""
        after=chunks[link["next"][0]]["content"][:width] if link["next"] else ""
        return "\n".join(s for s in (original,before,after) if s)
    return promote,text,injected,replaced


def references():
    manifest,chunks,qrels=inputs()
    snapshot=ordered_reference(manifest)
    return manifest,chunks,qrels,snapshot


def run_arm(arm,n):
    _,chunks,qrels,snapshot=references()
    locked=load(LOCK)
    if n==299:
        prefix,_=collect(100,snapshot,qrels)
        if not pass100(prefix["structure"]):
            raise ValueError("The structural N=100 gate has not authorized N=299")
    questions={r["candidate_id"]:r["evaluation_content"]["question"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    rows=snapshot[:100] if n==100 else snapshot[100:]
    path=HERE/f"spec04c_{arm}_{n}_rows.jsonl"
    rb=HERE/f"spec04c_{arm}_{n}_rollback.json"
    if path.exists() and rb.exists():
        return
    if path.exists() or rb.exists():
        raise FileExistsError("Incomplete arm artifacts require inspection before another run")
    expected=load(HERE/"spec04b_rollback_receipt.json")["before"]
    before=fingerprint()
    if before!=expected or len(before)!=17:
        raise ValueError("Frozen reference files diverge from SPEC-04B")
    layout=layout_for(chunks) if arm=="structure" else None
    if layout is not None and sha(canonical(layout))!=locked["layout_sha256"]:
        raise ValueError("Structural layout differs from predeclared lock")
    capture={}
    timing={}
    start=time.perf_counter()
    with build(before,namespace=f"track5_04c_{arm}",structure=layout) as (dense,lexical,name,receipt), \
         ExitStack() as stack, path.open("x") as out:
        with redirect(exp,dense,lexical,name):
            pinned=exp.baseline.pinned
            def instrument(path,digest):
                raw=pinned(path,digest)
                if path!=exp.baseline.ENGINE:
                    return raw
                replacements={ANCHOR:ANCHOR+HOOK}
                if arm=="structure":
                    old=b'    need(len(hybrid) == 100, "HYBRID100_INCOMPLETE")'
                    replacements[old]=b"    hybrid = _promote(hybrid, question); "+old.strip()
                    old=b'[chunks[cid]["content"] for cid in batch]'
                    replacements[old]=b"[_structure_text(cid) for cid in batch]"
                for old,new in replacements.items():
                    if raw.count(old)!=1:
                        raise ValueError(f"Frozen source anchor differs {old!r}")
                    raw=raw.replace(old,new,1)
                return raw
            with patch.object(exp.baseline,"pinned",instrument):
                retrieve,lines,_,logical=exp.prepare_worker(stack,timing)
        receipt.update(qdrant_logical_sha256=logical,start_ms=(time.perf_counter()-start)*1000,
                       rule_lock_sha256=sha(LOCK.read_bytes()))
        def capture_stage(dense_ids,docs,chosen,hybrid,onnx,quota,char):
            capture.update(hybrid100=hybrid,onnx100=onnx)
        retrieve.__globals__["_spec03d_capture"]=capture_stage
        injected={}
        replaced=[]
        if layout is not None:
            artifact=lexical/f"structure_{receipt['tag']}.json"
            reloaded=load(artifact)
            if sha(canonical(reloaded))!=locked["layout_sha256"]:
                raise ValueError("Isolated structure artifact differs")
            promote,text,injected,replaced=hooks(reloaded,chunks)
            retrieve.__globals__.update(_promote=promote,_structure_text=text)
        for i,old in enumerate([rows[0],*rows]):
            key=old["candidate_id"]
            gold,digest=qrels[key]
            if sha(questions[key].encode())!=digest:
                raise ValueError("Question identity differs")
            capture.clear()
            row=exp.observation(retrieve,lines,timing,(key,questions[key],gold),"steady" if i else "warmup")
            if i and arm=="control" and any(row[k]!=old[k] for k in ("pre_rerank","post_rerank","final","context_sha256")):
                raise ValueError(f"Control parity differs for {key}")
            out.write(canonical({**row,**capture,**ab.memory(),"injected":dict(injected),
                                 "replaced":list(replaced)}).decode()+"\n")
            out.flush()
            print(f"{arm} {i}/{n} {row['t_total_ms']:.3f} ms",flush=True)
    after=fingerprint()
    receipt.update(before=before,after=after,protected_bytes_unchanged=before==after)
    if not all(receipt[k] for k in ("collection_absent_after_deactivate","isolated_storage_removed",
                                    "protected_bytes_unchanged")):
        raise ValueError("Rollback failed")
    dump(rb,receipt)


def analyze(arm,n,reference,qrels):
    path=HERE/f"spec04c_{arm}_{n}_rows.jsonl"
    raw=path.read_bytes()
    records=read_rows(raw)
    if len(records)!=n+1 or records[0]["phase"]!="warmup":
        raise ValueError("Incomplete cohort")
    rows=records[1:]
    metrics=[]
    base_healthy=0
    losses=[]
    for row,old in zip(rows,reference,strict=True):
        key=old["candidate_id"]
        gold,digest=qrels[key]
        if row["phase"]!="steady" or (row["candidate_id"],row["question_sha256"])!=(key,digest):
            raise ValueError("Run identity differs")
        if len(set(row["hybrid100"]))!=100 or set(row["hybrid100"])!=set(row["onnx100"]):
            raise ValueError("ONNX candidate budget or identity differs")
        actual=score(row["final"]["top10"],gold)
        if actual!=row["final"]["metrics"]:
            raise ValueError("Final score differs")
        if score(old["final"]["top10"],gold)["Recall@10"]==1:
            base_healthy+=1
            if actual["Recall@10"]<1:
                losses.append(key)
        metrics.append({**actual,"Hybrid100":len(set(row["hybrid100"])&gold)/len(gold)})
    rb=load(HERE/f"spec04c_{arm}_{n}_rollback.json")
    if (rb["before"]!=rb["after"] or not rb["protected_bytes_unchanged"]
        or not rb["isolated_storage_removed"] or not rb["collection_absent_after_deactivate"]
        or (HERE/rb["storage_relative"]).parent.exists()):
        raise ValueError("Rollback receipt invalid")
    summary=dict(n=n,healthy=base_healthy,healthy_regressions=losses,
        metrics={k:st.mean(r[k] for r in metrics) for k in ("Hybrid100",*METRICS)},
        total_ms=statistics_ms([r["t_total_ms"] for r in rows]),
        peak_rss_mb=max(r["peak_rss_mb"] for r in rows),collection=rb["collection"],
        rows_sha256=sha(raw),protected_hashes=len(rb["before"]),rollback=True,
        injected_pairs=sum(len(r["injected"]) for r in rows))
    return summary,rows


def collect(n,snapshot,qrels):
    reference=snapshot[:100] if n==100 else snapshot[100:]
    arms={}
    traces={}
    for arm in ("control","structure"):
        arms[arm],traces[arm]=analyze(arm,n,reference,qrels)
    return arms,traces


def pass100(arm):
    return (arm["metrics"]["Hybrid100"]>=.855 and arm["metrics"]["Recall@10"]>=.76
            and not arm["healthy_regressions"])


def summarize(check):
    _,chunks,qrels,snapshot=references()
    lock=dict(rule=RULE,layout_sha256=sha(canonical(layout_for(chunks))),
              target={"Hybrid100":.855,"Recall@10":.76,"healthy_regressions":0})
    if LOCK.exists() or check:
        if load(LOCK)!=lock:
            raise ValueError("04C experiment lock differs")
    else:
        dump(LOCK,lock)
    def execute(n):
        if not check:
            for arm in ("control","structure"):
                subprocess.run([sys.executable,"-B",__file__,"--arm",arm,"--n",str(n)],check=True)

    execute(100)
    arms,traces=collect(100,snapshot,qrels)
    control=arms["control"]
    frozen_trace=read_rows((HERE/"spec04b_control_rows.jsonl").read_bytes())[1:]
    if (control["metrics"]["Hybrid100"]!=.845 or control["metrics"]["Recall@10"]!=.729
        or round(control["metrics"]["MRR@10"],6)!=.632984
        or control["healthy"]!=59 or control["healthy_regressions"]
        or any(any(a[k]!=b[k] for k in ("candidate_id","hybrid100","onnx100","final","context_sha256"))
               for a,b in zip(frozen_trace,traces["control"],strict=True))):
        raise ValueError("Exact 04C control gate failed")
    pairs=load(HERE.parent/"track4_recall/spec03d_coverage_audit.json")["outside_pairs"]
    slices={}
    for label in ("locator_scope","boundary"):
        selected=[p for p in pairs if p["category"]==label]
        result={"pairs":len(selected),"queries":len({p["candidate_id"] for p in selected})}
        for arm in ("control","structure"):
            record={r["candidate_id"]:r for r in traces[arm]}
            result[arm]={k:sum(p["chunk_id"] in (record[p["candidate_id"]]["hybrid100"] if k=="Hybrid100"
                                                else record[p["candidate_id"]]["final"]["top10"]) for p in selected)
                         for k in ("Hybrid100","Final10")}
        slices[label]=result
    value=dict(lock_sha256=sha(LOCK.read_bytes()),cohorts={"100":arms},slices=slices,
               advance=pass100(arms["structure"]),protected_current=fingerprint()==
               load(HERE/"spec04b_rollback_receipt.json")["before"])
    if not value["protected_current"]:
        raise ValueError("Protected reference hashes differ")
    if value["advance"]:
        execute(299)
        tail,tail_traces=collect(299,snapshot,qrels)
        value["cohorts"]["299"]=tail
        combined={}
        for arm in arms:
            combined[arm]=dict(n=399,
                healthy=arms[arm]["healthy"]+tail[arm]["healthy"],
                healthy_regressions=arms[arm]["healthy_regressions"]+tail[arm]["healthy_regressions"],
                metrics={k:(100*v+299*tail[arm]["metrics"][k])/399 for k,v in arms[arm]["metrics"].items()},
                total_ms=statistics_ms([r["t_total_ms"] for r in traces[arm]+tail_traces[arm]]),
                peak_rss_mb=max(arms[arm]["peak_rss_mb"],tail[arm]["peak_rss_mb"]))
        if any(r["healthy"]!=212 for r in combined.values()):
            raise ValueError("N=399 healthy roster differs")
        value["cohorts"]["399"]=combined
    value["verdict"]=("ADVANCE_STRUCTURAL_CANDIDATE" if value["advance"] and
                       not value["cohorts"]["399"]["structure"]["healthy_regressions"] else "HOLD_BASELINE")
    value["n100_gate"]={
        "hybrid_shortfall":max(0.0,.855-arms["structure"]["metrics"]["Hybrid100"]),
        "final_shortfall":max(0.0,.76-arms["structure"]["metrics"]["Recall@10"]),
        "healthy_regressions":len(arms["structure"]["healthy_regressions"])}
    return value


def render(result):
    a,b=[result["cohorts"]["100"][k] for k in ("control","structure")]
    lines=["# SPEC-04C — Structural chunking and same-Locator evaluation","",
           f"**{result['verdict']}**","",
           "Both isolated collections use the frozen point vectors and BM25 scores. "
           "The structural collection binds a sidecar of exact-Locator siblings and same-region "
           "neighbors. From Hybrid Top10 anchors, the arm may replace at most four Hybrid100 tail "
           "children with linked children whose fixed-corpus IDF-weighted overlap beats the displaced tail. "
           "Inserted children retain their canonical IDs and get up to 220 characters of adjacent "
           "context on each side for ONNX scoring. Other pairs and final Context rendering retain "
           "their original text. The ONNX pair count remains 100. No embedding model, BM25 configuration "
           "or qrels changed. The topology, policy and parameters were locked before the first query.","",
           f"Control collection `{a['collection']}`. Structural collection `{b['collection']}`. "
           f"Rule lock SHA-256 `{result['lock_sha256']}`.","",
           "| N=100 gate | Control | Structural | Threshold |",
           "|---|---:|---:|---:|"]
    for key in ("Hybrid100",*METRICS):
        target={"Hybrid100":"≥0.855","Recall@10":"≥0.760"}.get(key,"report")
        lines.append(f"| {key} | {a['metrics'][key]:.6f} | {b['metrics'][key]:.6f} | {target} |")
    lines.append(f"| Healthy regressions | {len(a['healthy_regressions'])}/59 | {len(b['healthy_regressions'])}/59 | 0/59 |")
    for key in ("mean","p50","p95"):
        lines.append(f"| Total {key} ms | {a['total_ms'][key]:.3f} | {b['total_ms'][key]:.3f} | observed |")
    lines.append(f"| Peak RSS MB | {a['peak_rss_mb']:.3f} | {b['peak_rss_mb']:.3f} | observed |")
    lines.extend(["","Timing is live retrieval through Context, excluding one warmup per arm. "
                  "The two arms ran serially in separate workers. Differences can include host variability.","",
                  "| SPEC-03D slice | Pairs | Control Hybrid/Final hits | Structural Hybrid/Final hits |",
                  "|---|---:|---:|---:|"])
    for k,v in result["slices"].items():
        lines.append(f"| {k} | {v['pairs']} | {v['control']['Hybrid100']} / {v['control']['Final10']} | "
                     f"{v['structure']['Hybrid100']} / {v['structure']['Final10']} |")
    lines.extend(["",f"Structure injected {b['injected_pairs']} candidate–query pairs. "
                  "Frozen qrels count selected atomic children. Neighbor context supplies evidence "
                  "to the reranker and earns no extra qrels credit.", "",
                  f"Both rollback drills removed their collections and scratch. All {a['protected_hashes']} "
                  "reference file hashes matched SPEC-04B throughout.",""])
    if result["advance"]:
        for n in ("299","399"):
            c=result["cohorts"][n]
            lines.append(f"- N={n} Hybrid100 {c['control']['metrics']['Hybrid100']:.6f} → "
                f"{c['structure']['metrics']['Hybrid100']:.6f}, Final Recall@10 "
                f"{c['control']['metrics']['Recall@10']:.6f} → {c['structure']['metrics']['Recall@10']:.6f}, "
                f"MRR@10 {c['control']['metrics']['MRR@10']:.6f} → {c['structure']['metrics']['MRR@10']:.6f}, "
                f"healthy losses {len(c['structure']['healthy_regressions'])}/{c['structure']['healthy']}.")
    else:
        gate=result["n100_gate"]
        lines.append(f"N=100 Hybrid100 shortfall was {gate['hybrid_shortfall']:.6f}, "
                     f"Final Recall@10 shortfall was {gate['final_shortfall']:.6f}, "
                     f"and healthy regressions were {gate['healthy_regressions']}/59. "
                     "No N=299 or N=399 candidate run was made and parameters were not retuned.")
    lines.extend(["","Recompute and verify the report with "
                  "`python3 -B benchmarks/track5_structural/run_spec04c.py --check`. "
                  "SPEC-04D awaits supervisor decision.",""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=("control","structure"))
    parser.add_argument("--n",type=int,choices=(100,299),default=100)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    if args.arm:
        run_arm(args.arm,args.n)
    else:
        result=summarize(args.check)
        report=render(result)
        if not args.check:
            dump(OUT,result)
            REPORT.write_text(report,encoding="utf-8")
        if load(OUT)!=result or REPORT.read_text(encoding="utf-8")!=report:
            raise ValueError("Result or report failed reload")
        print(result["verdict"])
