"""Bounded post-rerank candidate-coverage diagnostics on immutable rank traces."""
import argparse
from collections import Counter, defaultdict
import math
import statistics as st
import time

from audit_spec03d import token_set
from run_spec03c import BASE, HERE, ROOT, GOLD, canonical, checked, context, dump, inputs, load, read_rows, score, sha
from run_spec03d import TRACE, validate_row
from run_spec03e import REMAINDER, OUT as SPEC03E, apply

import subprocess

ROWS=HERE/"spec03g_coverage_rows.jsonl"
RESULTS=HERE/"spec03g_coverage_results.json"
REPORT=ROOT/"docs/track4/SPEC_03G_COVERAGE_AND_SAME_LOCATOR_EVAL.md"
METRICS=("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10","HitRate@10")
# All policies preserve ranks 1–9, the original pre/post orders and the 100 ONNX pairs.
POLICIES={"G1_locator":("locator",3,0),"G1_adjacent":("adjacent",3,1),
          "G2_character40":("lexical",40,0),"G2_character80":("lexical",80,0)}
TERMS_ALIAS=({"جیمپاستارت","جامپاستارت"},{"دلالی","واسطهگری","واسطه"},
             {"رفتوامد","رفتوآمد","حملونقل","انتقال"})
TOKEN_LIMIT=128


def region(row):
    return row["source_id"],canonical(row["boundary_metadata"].get("region_key"))


def make_index(chunks):
    siblings=defaultdict(set)
    neighbors=defaultdict(lambda: defaultdict(set))
    terms={}
    frequencies=Counter()
    for cid,row in chunks.items():
        for member in row["member_locators"]:
            siblings[canonical(member["locator"])].add(cid)
        position=row["chunk_index"]
        neighbors[region(row)][position].add(cid)
        t=token_set(row["content"])
        terms[cid]=t
        frequencies.update(t)
    idf={k:math.log((len(chunks)+1)/(v+1)) for k,v in frequencies.items()}
    return siblings,neighbors,terms,idf


def choose(row,top,query,policy,chunks,index):
    if policy is None:
        return top
    mode,depth,distance=policy
    siblings,neighbors,terms,idf=index
    occupied=set(top)
    tail=top[-1]
    options=set()
    char={cid:i for i,cid in enumerate(row["character800"],1)}
    if mode=="lexical":
        options=set(row["character800"][:depth])-set(row["dense100"])-set(row["sparse100"])
        query=set(query)
        for equivalents in TERMS_ALIAS:
            if query & equivalents:
                query.update(equivalents)
    else:
        for key in top[:depth]:
            anchor=chunks[key]
            for member in anchor["member_locators"]:
                options.update(siblings[canonical(member["locator"])])
            if distance:
                group=neighbors[region(anchor)]
                pos=anchor["chunk_index"]
                for position in (pos-distance,pos+distance):
                    options.update(group.get(position,()))
    prior_budget=chunks[tail]["token_count"]
    def rank(cid):
        overlap=math.fsum(idf.get(k,0) for k in sorted(query&terms[cid]))
        return overlap,-char.get(cid,801)
    old=rank(tail)
    eligible=sorted(cid for cid in options-occupied
                    if chunks[cid]["token_count"]-prior_budget<=TOKEN_LIMIT and rank(cid)>old
                    and rank(cid)[0]>0)
    if not eligible:
        return top
    return [*top[:9],max(eligible,key=rank)]


def observe(row,top,gold,query,policy,chunks,index,target,timed):
    original=top
    before=context(original,chunks)
    selected=choose(row,top,query,policy,chunks,index)
    after=context(selected,chunks)
    def tokens(order):
        return sum(chunks[k]["token_count"] for k in order)
    elapsed=None
    if timed and policy is not None:
        diffs=[]
        for i in range(5):
            samples={}
            for arm in ("AB" if i%2==0 else "BA"):
                start=time.perf_counter_ns()
                context(original if arm=="A" else choose(row,top,query,policy,chunks,index),chunks)
                samples[arm]=time.perf_counter_ns()-start
            diffs.append((samples["B"]-samples["A"])/1_000_000)
        elapsed=st.median(diffs)
    return dict(final=score(selected,gold), top10=selected,
                target_hits=len(set(selected)&target),
                context_tokens=tokens(selected), context_chars=len(after),
                token_delta=tokens(selected)-tokens(original), char_delta=len(after)-len(before),
                incremental_replay_ms=elapsed)


def summarize(rows, target_ids, healthy_ids):
    cohorts={"full":rows,"targeted":[r for r in rows if r["candidate_id"] in target_ids],
             "healthy":[r for r in rows if r["candidate_id"] in healthy_ids]}
    result={}
    for name, group in cohorts.items():
        if not group:
            continue
        arms={}
        for arm in group[0]["arms"]:
            values=[r["arms"][arm] for r in group]
            fields={"final":{k:st.mean(v["final"][k] for v in values) for k in METRICS},
                    "target_hits":sum(v["target_hits"] for v in values),
                    "perfect_queries":sum(v["final"]["Recall@10"]==1 for v in values),
                    "context_tokens_mean":st.mean(v["context_tokens"] for v in values),
                    "token_delta_mean":st.mean(v["token_delta"] for v in values),
                    "token_delta_max":max(v["token_delta"] for v in values),
                    "char_delta_mean":st.mean(v["char_delta"] for v in values),
                    "incremental_replay_ms_mean":st.mean(v["incremental_replay_ms"] for v in values)
                    if all(v["incremental_replay_ms"] is not None for v in values) else None}
            if "+" in arm:
                parent=arm.split("+",1)[0]
                fields["queries_dropping_vs_parent"]={
                    k:sum(r["arms"][arm]["final"][k]<r["arms"][parent]["final"][k] for r in group)
                    for k in ("Recall@10","MRR@10")}
            arms[arm]=fields
        result[name]=dict(n=len(group),arms=arms,
            upstream={rank:{k:st.mean(r["upstream"][rank][k] for r in group) for k in METRICS}
                      for rank in ("pre_rerank","post_rerank")})
    return result


def evaluate(trace,reference,qrels,chunks,index,questions,target_pairs,selected=None):
    recorded=[]
    for row,old in zip(trace,reference,strict=True):
        key=row["candidate_id"]
        gold, question_hash=qrels[key]
        validate_row(row,old,gold)
        if sha(questions[key].encode())!=question_hash:
            raise ValueError("Question digest differs")
        baseline=row["final"]["top10"]
        promoted=apply(row)
        arms={}
        for parent,top in (("V4",baseline),("SPEC03E",promoted)):
            arms[parent]=observe(row,top,gold,set(),None,chunks,index,target_pairs[key],False)
            q=token_set(questions[key])
            for name,policy in POLICIES.items():
                arm=f"{parent}+{name}"
                if selected is None or arm==selected:
                    arms[arm]=observe(row,top,gold,q,policy,chunks,index,target_pairs[key],True)
        if sha(context(baseline,chunks).encode())!=row["context_sha256"]:
            raise ValueError("Baseline Context parity failed")
        recorded.append(dict(candidate_id=key,upstream={rank:row[rank]["metrics"]
                            for rank in ("pre_rerank","post_rerank")},arms=arms))
    return recorded


def gate(screen,arm):
    full=screen["full"]["arms"]
    result=full[arm]["final"]
    parent=full["SPEC03E"]["final"]
    baseline=full["V4"]["final"]
    healthy=screen["healthy"]
    return (result["Recall@10"]>parent["Recall@10"]
            and all(result[k]>=max(parent[k],baseline[k]) for k in ("Recall@10","MRR@10"))
            and healthy["arms"][arm]["perfect_queries"]==healthy["n"])


def frozen_inputs():
    manifest,chunks,qrels=inputs()
    audit=load(HERE/"spec03d_coverage_audit.json")
    validation=load(SPEC03E)
    prefix=read_rows(checked(TRACE,audit["trace_sha256"]))
    snapshot=read_rows(checked(BASE/"results_per_query_completed.jsonl",
                              manifest["frozen_sha256"]["results_per_query_completed.jsonl"]))
    if len(prefix)!=100 or len(snapshot)!=399:
        raise ValueError("Frozen cohorts differ")
    questions={r["candidate_id"]:r["evaluation_content"]["question"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    pairs=defaultdict(set)
    for row in audit["outside_pairs"]:
        pairs[row["candidate_id"]].add(row["chunk_id"])
    assert len(pairs)==21 and sum(map(len,pairs.values()))==30
    return prefix,snapshot,validation,questions,chunks,qrels,pairs


def compute(check):
    prefix,snapshot,validation,questions,chunks,qrels,pairs=frozen_inputs()
    target_ids=set(pairs)
    healthy_ids={r["candidate_id"] for r in snapshot if r["final"]["metrics"]["Recall@10"]==1}
    if not check:
        index=make_index(chunks)
        rows=evaluate(prefix,snapshot[:100],qrels,chunks,index,questions,pairs)
        screen=summarize(rows,target_ids,healthy_ids)
        eligible=[arm for arm in rows[0]["arms"] if "+" in arm and gate(screen,arm)]
        arms=screen["full"]["arms"]
        winner=max(eligible,key=lambda n:(arms[n]["final"]["Recall@10"],arms[n]["final"]["MRR@10"]),
                   default=None)
        lock={"winner":winner,"policies":POLICIES,"token_cap":TOKEN_LIMIT,
              "n100_trace_sha256":sha(TRACE.read_bytes())}
        lock_path=HERE/"spec03g_selection_lock.json"
        if lock_path.exists() and canonical(load(lock_path))!=canonical(lock):
            raise ValueError("Previous selection lock disagrees")
        dump(lock_path,lock)
        if winner:
            tail=read_rows(checked(REMAINDER,validation["remainder_trace_sha256"]))
            if len(tail)!=299:
                raise ValueError("Disjoint trace count differs")
            rows.extend(evaluate(tail,snapshot[100:],qrels,chunks,index,questions,pairs,winner))
        ROWS.write_bytes(b"".join(canonical(row)+b"\n" for row in rows))
    rows=read_rows(ROWS.read_bytes())
    lock=load(HERE/"spec03g_selection_lock.json")
    winner=lock["winner"]
    if [r["candidate_id"] for r in rows]!=[r["candidate_id"] for r in snapshot[:len(rows)]]:
        raise ValueError("Saved query order differs")
    expected_count=399 if winner else 100
    if len(rows)!=expected_count:
        raise ValueError("Incomplete rows")
    predicted={r["candidate_id"]:r["candidate_top10"] for r in validation["rows"]}
    for r in rows:
        if r["arms"]["SPEC03E"]["top10"]!=predicted[r["candidate_id"]]:
            raise ValueError("SPEC-03E replay differs")
        gold=qrels[r["candidate_id"]][0]
        for arm,v in r["arms"].items():
            if len(v["top10"])!=10 or len(set(v["top10"]))!=10 or v["final"]!=score(v["top10"],gold):
                raise ValueError("Saved metrics differ from frozen qrels")
            if v["token_delta"]>TOKEN_LIMIT:
                raise ValueError("Token cap breached")
    rollups={"100":summarize(rows[:100],target_ids,healthy_ids)}
    adopt=False
    if winner:
        assert gate(rollups["100"],winner)
        trimmed=[{**r,"arms":{k:v for k,v in r["arms"].items() if k in ("V4","SPEC03E",winner)}} for r in rows]
        rollups["299"]=summarize(trimmed[100:],set(),healthy_ids)
        rollups["399"]=summarize(trimmed,target_ids,healthy_ids)
        adopt=all(rollups[n]["full"]["arms"][winner]["final"][k]>=
                  rollups[n]["full"]["arms"]["SPEC03E"]["final"][k]
                  for n in ("299","399") for k in ("Recall@10","MRR@10"))
        adopt=adopt and rollups["299"]["healthy"]["arms"][winner]["perfect_queries"]==rollups["299"]["healthy"]["n"]
    screen=rollups["100"]["full"]["arms"]
    best=max((k for k in screen if k.startswith("SPEC03E+")),
             key=lambda k:(screen[k]["final"]["Recall@10"],screen[k]["final"]["MRR@10"]))
    return dict(verdict="ADOPT_FOR_CANDIDATE_TRACK" if adopt else "DIAGNOSTIC_ONLY_KEEP_SPEC03E",
                winner=winner,best_stacked=best,groups=rollups,lock=lock,
                rows_sha256=sha(ROWS.read_bytes()),target_pairs=30)


def render(value):
    lines=["# SPEC-03G — Coverage and same-Locator diagnostic","",f"**{value['verdict']}**","",
           "Measured HEAD was a6275c8. The stated d8bbcd4 base was its parent, and the intervening "
           "SPEC-03F commit contains a timing harness and results. The frozen trace, qrels and "
           "SPEC-03E rule were reused unchanged.","",
           "G1 proposes same-Locator siblings of the first three final results, optionally "
           "adding same-source and same-region adjacent chunks at distance one. G2 uses the top 40 or 80 "
           "character-ranked chunks outside both original channel Top100s. Queries use "
           "normalized lexical overlap and three fixed reviewed alias groups. "
           "A candidate must beat the existing tail by weighted term overlap and character rank, "
           "have positive lexical overlap, and add at most 128 indexed chunk tokens. It replaces "
           "at most one tail slot. The first nine ranks and the upstream 100 ONNX pairs are preserved.","",
           "Pre-rerank and post-rerank metrics are shared across all arms because these arms "
           "modify the final tail only. Indexed token estimates exclude prompt formatting. "
           "Context character counts cover complete rendered Context. Replay timing measures "
           "selection and Context assembly increment in alternating order with an already loaded "
           "lexical index. Live end-to-end and fresh candidate ONNX scores were not measured.",""]
    for n,cohorts in value["groups"].items():
        lines += [f"## N={n}",""]
        for cohort,info in cohorts.items():
            lines.extend([f"### {cohort} ({info['n']} queries)","",
                 "| Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 | Target pairs | Perfect queries | Mean Δ indexed tokens | Mean Δ Context chars | Mean replay Δ ms |",
                 "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
            for rank,m in info["upstream"].items():
                cells=[f"{m[k]:.6f}" for k in METRICS]
                lines.append("| "+" | ".join((rank,*cells,"—","—","—","—","—"))+" |")
            for arm,v in info["arms"].items():
                cells=[f"{v['final'][k]:.6f}" for k in METRICS]
                elapsed=v["incremental_replay_ms_mean"]
                lines.append("| "+" | ".join((arm,*cells,str(v["target_hits"]),str(v["perfect_queries"]),
                    f"{v['token_delta_mean']:+.3f}",f"{v['char_delta_mean']:+.3f}",
                    f"{elapsed:+.6f}" if elapsed is not None else "—"))+" |")
            lines.append("")
    full=value["groups"]["100"]["full"]["arms"]
    healthy=value["groups"]["100"]["healthy"]["arms"]
    best=value["best_stacked"]
    lines.extend([
                  f"The best stacked diagnostic changed full-cohort Final Recall@10 by "
                  f"{full[best]['final']['Recall@10']-full['SPEC03E']['final']['Recall@10']:+.6f} "
                  f"and MRR@10 by {full[best]['final']['MRR@10']-full['SPEC03E']['final']['MRR@10']:+.6f}. "
                  f"On V4-perfect queries it caused "
                  f"{healthy[best]['queries_dropping_vs_parent']['Recall@10']} new Recall@10 drops and "
                  f"{healthy[best]['queries_dropping_vs_parent']['MRR@10']} new MRR@10 drops versus SPEC-03E. "
                  f"SPEC-03E retained {healthy['SPEC03E']['perfect_queries']} of "
                  f"{value['groups']['100']['healthy']['n']} V4-perfect queries, and the expansion "
                  "did not repair that inherited loss.","",
                  "The N=100 gate requires a strict Final Recall@10 improvement over SPEC-03E, "
                  "no global MRR@10 drop versus either parent, and perfect Recall@10 for every "
                  "baseline-perfect question. Any winner is frozen before opening the N=299 trace. "
                  "Disjoint validation requires no Recall@10 or MRR@10 drop versus SPEC-03E and "
                  "perfect Recall@10 on baseline-perfect N=299 queries.","",
                  f"Best stacked diagnostic was `{value['best_stacked']}`. "
                  +(f"Frozen N=100 winner was `{value['winner']}`."
                    if value["winner"] else "No arm passed N=100. Candidate validation on N=299 and N=399 was skipped."),"",
                  "The 30 targeted hits count exact frozen query–chunk pairs. They measure "
                  "coverage under the existing labels. Evidence sufficiency remains separate.","",
                  "Recompute the saved metrics and report with "
                  "`python3 -B benchmarks/track4_recall/run_spec03g_coverage.py --check`.",""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    value=compute(args.check)
    text=render(value)
    if not args.check:
        dump(RESULTS,value)
        REPORT.write_text(text,encoding="utf-8")
    if canonical(load(RESULTS))!=canonical(value) or REPORT.read_text(encoding="utf-8")!=text:
        raise ValueError("Coverage artifacts failed reload verification")
    print(value["verdict"],value["best_stacked"],value["winner"])
