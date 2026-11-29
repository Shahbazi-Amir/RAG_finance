"""Measure frozen SPEC-03E in the live V4 retrieval-to-Context path."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
from unittest.mock import patch

sys.dont_write_bytecode = True
from run_spec03c import HERE, ROOT, canonical, context, dump, inputs, load, read_rows, reference100, sha, statistics_ms
from run_spec03d import exp
from run_spec03e import LOCK, OUT as REPLAY, apply, freeze

import run_interleaved_ab as ab

N = 15
ROWS = HERE/"spec03f_live_timing_rows.jsonl"
SUMMARY = HERE/"spec03f_live_timing.json"
REPORT = ROOT/"docs/track4/SPEC_03F_LIVE_E2E_TIMING.md"
REQUESTED = "c4be0bc2bf498ee904c114ca6060bbe54eb40d1c"
FUSION_START = b"    final_scores = collections.defaultdict(float)"
FUSION_END = b'    need(len(set(top)) == 10, "FINAL_TOP10_INCOMPLETE")'
STAGES = ("t_total_ms","t_retrieval_ms","t_rerank_ms","t_char_ms","t_final_fusion_ms")


def load_inputs():
    freeze(True)
    manifest,chunks,qrels=inputs()
    reference=reference100(manifest)[:N]
    replay=load(REPLAY)
    if replay["lock_sha256"]!=sha(LOCK.read_bytes()) or replay["verdict"]!="ADOPT_FOR_CANDIDATE_TRACK":
        raise ValueError("SPEC-03E rule or eligibility differs")
    ids=[r["candidate_id"] for r in reference]
    predictions=replay["rows"][:N]
    if ids!=[r["candidate_id"] for r in predictions]:
        raise ValueError("Frozen replay order differs")
    expected={r["candidate_id"]:dict(top10=r["candidate_top10"],
                  context_sha256=sha(context(r["candidate_top10"],chunks).encode()),
                  metrics=r["candidate"]) for r in predictions}
    return reference,expected,qrels


def worker(arm):
    _, queries, _, _, _ = exp.load_inputs()
    original=exp.baseline.pinned
    marks={}

    def instrument(path,digest):
        raw=original(path,digest)
        if path!=exp.baseline.ENGINE:
            return raw
        if raw.count(FUSION_START)!=1 or raw.count(FUSION_END)!=1:
            raise ValueError("Frozen fusion anchors differ")
        start=raw.index(FUSION_START)
        end=raw.index(FUSION_END,start)
        segment=raw[start:end]
        if arm=="B":
            # Preserve line numbers for the baseline timing map. The exact offline
            # policy runs before evidence and Context assembly in the real engine.
            code=(FUSION_START+b'; _fusion_start(); top = _frozen_rule({"quota100": quota, '
                  b'"onnx100": local, "character800": char_rank})\n')
            segment=code+b"\n"*(segment.count(b"\n")-1)
        else:
            segment=segment.replace(FUSION_START,FUSION_START+b"; _fusion_start()")
        close=raw[end:].replace(FUSION_END,FUSION_END+b"; _fusion_finish()",1)
        return raw[:start]+segment+close

    def start_fusion():
        marks["start"]=time.perf_counter_ns()

    def finish_fusion():
        marks["ms"]=(time.perf_counter_ns()-marks["start"])/1_000_000

    with ExitStack() as stack:
        timing={}
        start=time.perf_counter()
        with patch.object(exp.baseline,"pinned",instrument):
            retrieve,lines,qdrant_ms,_=exp.prepare_worker(stack,timing)
        retrieve.__globals__.update(_fusion_start=start_fusion,_fusion_finish=finish_fusion,_frozen_rule=apply)
        ab.send(dict(startup_ms=(time.perf_counter()-start)*1000,
                     qdrant_startup_ms=qdrant_ms,**ab.memory()))
        for line in sys.stdin:
            request=json.loads(line)
            marks.clear()
            row=exp.observation(retrieve,lines,timing,queries[request["index"]],request["phase"])
            ab.send(dict(**row,t_final_fusion_ms=marks["ms"],**ab.memory()))


def verify_pair(record,old,prediction):
    a,b=record["A"],record["B"]
    identity=(old["candidate_id"],old["question_sha256"])
    if any((r["candidate_id"],r["question_sha256"])!=identity for r in (a,b)):
        raise ValueError("Live query identity differs")
    if (a["final"]!=old["final"] or a["context_sha256"]!=old["context_sha256"]
        or b["final"]!=dict(top10=prediction["top10"],metrics=prediction["metrics"])
        or b["context_sha256"]!=prediction["context_sha256"]
        or any(r[k]!=old[k] for r in (a,b) for k in ("pre_rerank","post_rerank"))):
        raise ValueError(f"Live parity failed for {identity[0]}")


def execute(reference,predictions):
    mode = "r+" if ROWS.exists() and ROWS.stat().st_size == 0 else "x"
    with ExitStack() as stack, ROWS.open(mode,encoding="utf-8") as stream:
        workers={}
        startup={}
        for arm in "AB":
            proc=subprocess.Popen([sys.executable,"-B",__file__,"--worker",arm],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
            stack.callback(ab.close_worker,proc)
            workers[arm]=proc
            startup[arm]=ab.receive(proc)

        def query(arm,index,phase):
            proc=workers[arm]
            proc.stdin.write(json.dumps(dict(index=index,phase=phase))+"\n")
            proc.stdin.flush()
            return ab.receive(proc)

        warm={arm:query(arm,0,"warmup") for arm in "AB"}
        stream.write(canonical(dict(phase="warmup",startup=startup,**warm)).decode()+"\n")
        stream.flush()
        for i,old in enumerate(reference):
            order="BA" if i%2 else "AB"
            item=dict(phase="steady",order=order,index=i,
                      **{arm:query(arm,i,"steady") for arm in order})
            verify_pair(item,old,predictions[old["candidate_id"]])
            stream.write(canonical(item).decode()+"\n")
            stream.flush()
            print(f"{i+1}/{N} {order} A {item['A']['t_total_ms']:.3f} ms B {item['B']['t_total_ms']:.3f} ms",flush=True)


def summarize(reference,predictions):
    items=read_rows(ROWS.read_bytes())
    if len(items)!=N+1 or items[0]["phase"]!="warmup":
        raise ValueError("Expected one warmup pair plus exactly 15 steady pairs")
    pairs=items[1:]
    for i,(item,old) in enumerate(zip(pairs,reference,strict=True)):
        if item["index"]!=i or item["order"]!=("BA" if i%2 else "AB") or item["phase"]!="steady":
            raise ValueError("Steady schedule differs")
        verify_pair(item,old,predictions[old["candidate_id"]])
    stages={}
    for stage in STAGES:
        a,b=([row[arm][stage] for row in pairs] for arm in "AB")
        stages[stage]=dict(A=statistics_ms(a),B=statistics_ms(b),
             paired_delta_ms=statistics_ms([y-x for x,y in zip(a,b,strict=True)]),
             paired_delta_pct=statistics_ms([100*(y-x)/x for x,y in zip(a,b,strict=True)]))
    quality={arm:{k:statistics.mean(r[arm]["final"]["metrics"][k] for r in pairs)
                  for k in ("Recall@10","MRR@10")} for arm in "AB"}
    rss={arm:max(row[arm]["peak_rss_mb"] for row in pairs) for arm in "AB"}
    return dict(n=N,scope="live retrieval through Context",schedule="AB even, BA odd",
        ids=[row["candidate_id"] for row in reference],rule_sha256=sha(LOCK.read_bytes()),
        replay_sha256=sha(REPLAY.read_bytes()),observations_sha256=sha(ROWS.read_bytes()),
        stages=stages,peak_rss_mb=rss,peak_rss_delta_mb=rss["B"]-rss["A"],
        quality=quality,parity=dict(A_frozen_top10=N,A_frozen_context=N,
                                  B_replay_top10=N,B_replay_context=N),
        wins=sum(row["B"]["t_total_ms"]<row["A"]["t_total_ms"] for row in pairs),
        startup=items[0]["startup"],warmup_total_ms={arm:items[0][arm]["t_total_ms"] for arm in "AB"})


def render(value):
    lines=["# SPEC-03F — Live timing verification for the frozen rule","",
           f"The requested base SHA was `{value['requested_base']}`. The measured checkout was "
           f"`{value['run_head']}`, which adds the NB24/C017 audit to that base.","",
           "The first 15 locked Development queries were used, matching the SPEC-02C ordering. "
           "A and B ran in separate persistent workers, one at a time, with a first-query warmup "
           "per arm excluded. Both reused a verified Qdrant snapshot and scored the same "
           "100 ONNX pairs with four intra-op threads. B applies the frozen rule inside "
           "the engine before Context assembly. Times cover retrieval through Context. "
           "LLM generation is outside this run.","",
           "Each cell gives mean / p50 / p95. Deltas and percentages are computed per pair "
           "before aggregation. Final fusion is a component of the existing stage timing.","",
           "| Stage | A ms | B ms | B − A paired ms | B − A paired % |",
           "|---|---:|---:|---:|---:|"]
    for stage,stats in value["stages"].items():
        cells=[" / ".join(f"{stats[arm][k]:.3f}" for k in ("mean","p50","p95"))
               for arm in ("A","B","paired_delta_ms","paired_delta_pct")]
        lines.append("| "+" | ".join((stage,*cells))+" |")
    lines.extend(["",f"B was faster in {value['wins']}/{N} total-latency pairs.","",
        "| Arm | Final Recall@10 | MRR@10 | Top10 exact | Context hash exact | Peak RSS MB | Startup ms | Warmup ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for arm in "AB":
        ref="frozen" if arm=="A" else "replay"
        q=value["quality"][arm]
        lines.append(f"| {arm} | {q['Recall@10']:.6f} | {q['MRR@10']:.6f} | "
                     f"{value['parity'][f'{arm}_{ref}_top10']}/{N} | "
                     f"{value['parity'][f'{arm}_{ref}_context']}/{N} | {value['peak_rss_mb'][arm]:.3f} | "
                     f"{value['startup'][arm]['startup_ms']:.3f} | {value['warmup_total_ms'][arm]:.3f} |")
    lines.extend(["",f"Peak RSS change was {value['peak_rss_delta_mb']:+.3f} MB.",
                  "Arm A parity uses the frozen V4 output. Arm B parity uses the exact offline "
                  "SPEC-03E Top10 and its reconstructed Context hash from pinned chunks. "
                  "Peak RSS is the worker lifetime high-water mark. The 15-query timing subset "
                  "is part of the Development selection cohort. SPEC-03E remains the disjoint "
                  "quality validation.","",
                  "Verify from disk with `python3 -B benchmarks/track4_recall/run_spec03f_live_timing.py --check`.",""])
    return "\n".join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worker",choices="AB")
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    if args.worker:
        worker(args.worker)
        return
    reference,predictions,_=load_inputs()
    if not args.check:
        head=exp.baseline.git("rev-parse","HEAD")
        if head not in (REQUESTED,"d8bbcd4735d94d1150cea40137a8b864f7f8bc0b"):
            raise ValueError("Unexpected SPEC-03F checkout")
        execute(reference,predictions)
        result=dict(summarize(reference,predictions),run_head=head,requested_base=REQUESTED,
                    completed_utc=datetime.now(timezone.utc).isoformat())
        dump(SUMMARY,result)
        REPORT.write_text(render(result),encoding="utf-8")
    saved=load(SUMMARY)
    for key,value in summarize(reference,predictions).items():
        if canonical(saved[key])!=canonical(value):
            raise ValueError(f"Summary differs for {key}")
    if REPORT.read_text(encoding="utf-8")!=render(saved):
        raise ValueError("Report differs from reloaded summary")
    print("Verified live rows, frozen parity, summary and report")


if __name__=="__main__":
    main()
