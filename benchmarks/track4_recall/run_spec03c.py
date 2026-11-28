"""Replay deterministic final-stage quota policies on frozen V4 ordered Top-10s."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "benchmarks/baseline_v1"
REPORT = ROOT / "docs/track4/SPEC_03C_FINAL_FUSION_VALIDATION.md"
GOLD = "artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl"
CHUNKS = ROOT / "data/phase2/chunks/nb11_benchmark_v1/baseline_phase1_char_safe_v1.jsonl"
CHUNKS_SHA = "3891c4ecad9332ba753cd605bbccd99da9d063f64934a30ee39e495349cffb50"
REUSE = ROOT / "benchmarks/speed_exp_v1/qdrant_snapshot_reuse/results_per_query.jsonl"
CUTS = (1, 3, 5, 10)
RANKS = ("pre_rerank", "post_rerank", "final")
# Promote at most one ONNX result into slot 8 or 10. Keep the first 5 fixed.
GRID = tuple((depth, slot, consensus) for depth in (1, 3, 5)
             for slot in (8, 10) for consensus in (True, False))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def load(path):
    return json.loads(path.read_bytes())


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def checked(path, expected):
    content = path.read_bytes()
    if sha(content) != expected:
        raise ValueError(f"Digest mismatch for {path}")
    return content


def read_rows(raw):
    return [json.loads(line) for line in raw.splitlines()]


def inputs():
    manifest = load(BASE / "baseline_manifest.json")
    raw = subprocess.check_output(["git", "show", f"HEAD:{GOLD}"], cwd=ROOT)
    if sha(raw) != manifest["dataset"]["golden"]["file_bytes_sha256"]:
        raise ValueError("Frozen Golden Set byte digest differs")
    chunks = {}
    locator_map = defaultdict(set)
    for chunk in read_rows(checked(CHUNKS, CHUNKS_SHA)):
        cid = chunk["chunk_id"]
        chunks[cid] = chunk
        for item in chunk["member_locators"]:
            locator_map[canonical(item["locator"])].add(cid)
    digest = hashlib.sha256()
    qrels = {}
    for row in sorted(read_rows(raw), key=lambda x: x["candidate_id"]):
        key = row["candidate_id"]
        gold = sorted(set().union(*(locator_map[canonical(e["source_locator"])]
                                  for e in row["evidence_locators"])))
        if not gold or key in qrels:
            raise ValueError("Invalid Golden candidate or empty qrels")
        question = row["evaluation_content"]["question"]
        qrels[key] = (set(gold), sha(question.encode()))
        encoded = canonical({"candidate_id": key, "relevant_chunk_ids": gold})
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    if digest.hexdigest() != manifest["dataset"]["gold_mapping_sha256"]:
        raise ValueError("Frozen logical qrels digest differs")
    return manifest, chunks, qrels


def score(top, gold):
    values = {}
    for k in CUTS:
        hits = [i for i, cid in enumerate(top[:k], 1) if cid in gold]
        values[f"Recall@{k}"] = len(hits) / len(gold)
        values[f"HitRate@{k}"] = float(bool(hits))
        values[f"MRR@{k}"] = 1 / hits[0] if hits else 0.0
        values[f"Precision@{k}"] = len(hits) / k
    return values


def promoted(row, policy):
    original = row["final"]["top10"]
    if policy is None:
        return original
    depth, slot, consensus = policy
    pre = row["pre_rerank"]["top10"]
    for cid in row["post_rerank"]["top10"][:depth]:
        if cid not in original and (not consensus or cid in pre):
            return [*original[:slot-1], cid, *original[slot-1:9]]
    return original


def context(top, chunks):
    parts = []
    for position, cid in enumerate(top, 1):
        chunk = chunks[cid]
        parts.append(f"[منبع {position}]\nعنوان: {chunk.get('title')}\n"
                     f"آدرس: {chunk.get('url')}\nشناسه چانک: {cid}\n\nمتن:\n{chunk['content']}".strip())
    return ("\n\n" + "-" * 80 + "\n\n").join(parts)


def evaluate(rows, qrels, policy):
    scores = []
    for row in rows:
        key = row["candidate_id"]
        gold, question_sha = qrels[key]
        if row["question_sha256"] != question_sha:
            raise ValueError(f"Question digest differs for {key}")
        for rank in RANKS:
            top = row[rank]["top10"]
            if len(top) != 10 or len(set(top)) != 10 or score(top, gold) != row[rank]["metrics"]:
                raise ValueError(f"Frozen metrics differ for {key} ({rank})")
        scores.append(score(promoted(row, policy), gold))
    return {k: statistics.mean(r[k] for r in scores) for k in scores[0]}


def statistics_ms(values):
    values = sorted(values)
    p = .95*(len(values)-1)
    lo = int(p)
    p95 = values[lo] + (p-lo)*(values[min(lo+1,len(values)-1)]-values[lo])
    return dict(mean=statistics.mean(values),p50=statistics.median(values),p95=p95)


def observations(rows, qrels, chunks, policy, timed):
    outcomes = []
    for row in rows:
        key = row["candidate_id"]
        gold, _ = qrels[key]
        old = row["final"]["top10"]
        if sha(context(old,chunks).encode()) != row["context_sha256"]:
            raise ValueError(f"Context replay differs for {key}")
        top = promoted(row,policy)
        elapsed = []
        # Measure only incremental promotion + context assembly. Keep hashes out of timing.
        if timed and policy is not None:
            for i in range(15):
                def old_run():
                    return context(old,chunks)
                def new_run():
                    return context(promoted(row,policy),chunks)
                samples = {}
                for arm in (("A","B") if i%2==0 else ("B","A")):
                    started = time.perf_counter_ns()
                    (old_run if arm=="A" else new_run)()
                    samples[arm] = time.perf_counter_ns()-started
                elapsed.append((samples["B"]-samples["A"])/1_000_000)
        outcomes.append(dict(candidate_id=key,baseline=score(old,gold),candidate=score(top,gold),
            baseline_total_ms=row["t_total_ms"],incremental_replay_ms=statistics.median(elapsed) if elapsed else None,
            final_top10=top,context_sha256=sha(context(top,chunks).encode()),
            changed=top!=old))
    return outcomes


def pop_summary(values):
    result = dict(n=len(values),changed=sum(r["changed"] for r in values),
        baseline_total_ms=statistics_ms([r["baseline_total_ms"] for r in values]))
    for arm in ("baseline","candidate"):
        result[arm]={k:statistics.mean(r[arm][k] for r in values) for k in values[0][arm]}
    observed = [r["incremental_replay_ms"] for r in values]
    result["incremental_replay_ms"]=statistics_ms(observed) if all(v is not None for v in observed) else None
    result["candidate_total_ms"]=None
    if result["incremental_replay_ms"] is not None:
        result["projected_candidate_total_ms"]=statistics_ms(
            [r["baseline_total_ms"]+r["incremental_replay_ms"] for r in values])
    return result


def reference100(manifest):
    frozen = read_rows(checked(BASE/"results_per_query.jsonl",
                              manifest["frozen_sha256"]["results_per_query.jsonl"]))
    locked = load(BASE/"locked_gate_100_ids.json")
    checked(BASE/"locked_gate_100_ids.json",manifest["frozen_sha256"]["locked_gate_100_ids.json"])
    if locked["candidate_ids"] != [r["candidate_id"] for r in frozen]:
        raise ValueError("N=100 ordering differs")
    reuse = [r for r in read_rows(REUSE.read_bytes()) if r["phase"]=="steady"]
    for old,row in zip(frozen,reuse,strict=True):
        if any(old[k]!=row[k] for k in ("candidate_id","question_sha256","context_sha256",*RANKS)):
            raise ValueError("Qdrant reuse reference differs from frozen quality")
    return reuse


def lock_selection(manifest,qrels):
    rows = reference100(manifest)
    original = evaluate(rows,qrels,None)
    if original["Recall@10"] != .729:
        raise ValueError("Unexpected locked baseline Recall@10")
    screen = [{"policy":list(policy),"metrics":evaluate(rows,qrels,policy),
               "promotions":sum(promoted(row,policy)!=row["final"]["top10"] for row in rows)}
              for policy in GRID]
    eligible = [r for r in screen if r["metrics"]["Recall@10"]>original["Recall@10"]
                and all(r["metrics"][f"Recall@{k}"]>=original[f"Recall@{k}"] for k in CUTS)]
    winner = max(eligible,key=lambda r:(r["metrics"]["Recall@10"],r["metrics"]["MRR@10"])) if eligible else None
    best = max(screen,key=lambda r:(r["metrics"]["Recall@10"],r["metrics"]["MRR@10"],
                                   r["promotions"]))
    return dict(screen=screen,baseline=original,winner=winner,best_screened=best,
                source_sha256=sha(REUSE.read_bytes()),qrels_sha256=manifest["dataset"]["gold_mapping_sha256"])


def execute(out):
    manifest,chunks,qrels=inputs()
    lock_path=out/"spec03c_selection_lock.json"
    lock=lock_selection(manifest,qrels)
    # Persist the selection before opening the remainder file.
    if lock_path.exists():
        if load(lock_path)!=lock:
            raise ValueError("Existing selection lock differs")
    else:
        dump(lock_path,lock)
    lock=load(lock_path)
    selected=lock["winner"]
    policy=selected["policy"] if selected else None
    first=reference100(manifest)
    values=observations(first,qrels,chunks,policy or lock["best_screened"]["policy"],True)
    data={"100":values}
    if policy:
        raw=checked(BASE/"results_per_query_completed.jsonl",
                    manifest["frozen_sha256"]["results_per_query_completed.jsonl"])
        all_rows=read_rows(raw)
        ids=[r["candidate_id"] for r in all_rows]
        if len(ids)!=399 or len(set(ids))!=399 or ids[:100]!=[r["candidate_id"] for r in first]:
            raise ValueError("The N=399 snapshot is not the expected unique Development sequence")
        for old,row in zip(first,all_rows[:100],strict=True):
            if any(old[k]!=row[k] for k in ("candidate_id","question_sha256","context_sha256",*RANKS)):
                raise ValueError("Snapshot prefix quality differs")
        remainder=all_rows[100:]
        evaluate(remainder,qrels,None)
        data["299"]=observations(remainder,qrels,chunks,policy,True)
        # Use the original snapshot timings when forming the full-snapshot rollup.
        snapshot_prefix=[{**v,"baseline_total_ms":r["t_total_ms"]}
                         for v,r in zip(values,all_rows[:100],strict=True)]
        data["399"]=snapshot_prefix+data["299"]
    dump(out/"spec03c_query_results.json",data)
    finish(out)


def finish(out,check=False):
    data=load(out/"spec03c_query_results.json")
    lock_path=out/"spec03c_selection_lock.json"
    lock=load(lock_path)
    groups={k:pop_summary(v) for k,v in data.items()}
    adopt=bool(lock["winner"]) and all(
        groups[k]["candidate"]["Recall@10"]>=groups[k]["baseline"]["Recall@10"]
        for k in ("299","399"))
    archived = {}
    if not lock["winner"]:
        manifest = load(BASE/"baseline_manifest.json")
        for suffix, n in (("",100),("_completed",399)):
            name=f"baseline_summary{suffix}.json"
            obj=json.loads(checked(BASE/name,manifest["frozen_sha256"][name]))
            archived[n]=obj["quality"]["final"]
        archived[299]={k:(399*archived[399][k]-100*archived[100][k])/299 for k in archived[399]}
    result=dict(baseline_only={str(n):archived[n] for n in (299,399)} if archived else {},
                best_screened=lock["best_screened"],verdict="ADOPT_CANDIDATE" if adopt else "HOLD_BASELINE",
                selection_sha256=sha(lock_path.read_bytes()),winner=lock["winner"],
                observations_sha256=sha((out/"spec03c_query_results.json").read_bytes()),
                populations=groups)
    result_path=out/"spec03c_results.json"
    if not check:
        dump(result_path,result)
    if load(result_path)!=result:
        raise ValueError("Reloaded summary differs from query observations")
    report=render(result,lock)
    report_path = REPORT if out.resolve()==HERE else out/"SPEC_03C_FINAL_FUSION_VALIDATION.md"
    if not check:
        report_path.write_text(report,encoding="utf-8")
    if report_path.read_text(encoding="utf-8")!=report:
        raise ValueError("Report differs from reloaded summary")


def render(result, lock):
    lines = [
        "# SPEC-03C — Bounded final promotion", "",
        f"**{result['verdict']}**", "",
        "This is deterministic final-stage replay. N=100 uses the archived SPEC-02B run "
        "with worker-owned Qdrant reuse. Any remainder validation uses the frozen V4 snapshot. "
        "No retrieval settings, Hybrid100 membership, ONNX scores, or candidate count changed. "
        "Both references already scored 100 pairs per query. No new inference was performed.", "",
        "Policies promote at most one candidate from the first 1, 3, or 5 ONNX results if absent "
        "from the frozen final Top10. The candidate is inserted at position 8 or 10 and the old "
        "tail is dropped. Policies optionally require agreement with Hybrid Top10. All preserve "
        "the first five final ranks. Selection used strictly higher Recall@10, then MRR@10, "
        "with a deterministic grid order for ties.", "",
        f"The frozen selection SHA-256 is `{result['selection_sha256']}`.", "",
        "| ONNX depth | Insert at | Require Hybrid Top10 | N=100 Recall@10 | N=100 MRR@10 | Promotions |",
        "|---:|---:|---|---:|---:|---:|",
    ]
    for arm in lock["screen"]:
        depth,slot,agree=arm["policy"]
        m=arm["metrics"]
        lines.append(f"| {depth} | {slot} | {agree} | {m['Recall@10']:.6f} | {m['MRR@10']:.6f} | {arm['promotions']} |")
    winner = result["winner"]
    lines.extend(["", f"Frozen winner parameters are `{winner['policy']}`."
                  if winner else "No bounded candidate passed the N=100 gate. "
                  f"The candidate row below is the best screened policy `{lock['best_screened']['policy']}` "
                  "and is shown for diagnosis.", "",
                  "The N=100 selection was persisted before any N=299 candidate evaluation. "
                  "Adoption also requires no final Recall@10 drop on the disjoint remainder or rollup.", "",
                  "| Cohort | Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"])
    for name,stats in result["populations"].items():
        for arm in ("baseline","candidate"):
            m=stats[arm]
            metrics=[f"{m[k]:.6f}" for k in ("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10","HitRate@10")]
            lines.append("| " + " | ".join((f"N={name}",arm,*metrics)) + " |")
    lines.extend(["", "## Timing and scope", "",
                  "Baseline totals are measured archive values. The replay micro-benchmark "
                  "alternates baseline and candidate promotion plus Context assembly 15 times per "
                  "query and records the median of the paired differences. Adding that difference "
                  "to the archived total produces a projection. Candidate end-to-end wall time "
                  "was not measured. N=399 totals use the original snapshot timing for all 399 rows.", "",
                  "| Cohort | Changed Top10s | Archived total mean ms | Mean replay delta ms | Projected mean ms |",
                  "|---|---:|---:|---:|---:|"])
    for name,stats in result["populations"].items():
        delta=stats["incremental_replay_ms"]
        projected=stats.get("projected_candidate_total_ms")
        d=f"{delta['mean']:+.6f}" if delta else "—"
        p=f"{projected['mean']:.3f}" if projected else "—"
        lines.append(f"| N={name} | {stats['changed']} | {stats['baseline_total_ms']['mean']:.3f} | {d} | {p} |")
    if "299" not in result["populations"]:
        lines.extend(["", "N=299 and N=399 candidate evaluation was skipped because N=100 "
                      "did not produce a winner. N=299 baseline macro means are derived from "
                      "the committed N=399 and N=100 summary means.", "",
                      "| Baseline cohort | Recall@10 | MRR@10 |", "|---|---:|---:|"])
        for n, values in result["baseline_only"].items():
            lines.append(f"| N={n} | {values['Recall@10']:.6f} | {values['MRR@10']:.6f} |")
    lines.extend(["", "The early ONNX ranks left very few eligible replacements. The next ranking "
                  "experiment should capture full Hybrid100, ONNX100 and character ranks and test "
                  "evidence-aware promotion below ONNX rank 5 with a blind validation remainder. "
                  "The 30 misses outside both channel Top100s require a separate coverage arm.", "",
                  "The archived cohorts are Development data. The disjoint N=299 checks "
                  "transfer beyond the tuning prefix. It is not the held-out C056 Test split.", "",
                  "Reproduce with `python3 -B benchmarks/track4_recall/run_spec03c.py --out-dir /tmp/spec03c-repro`. "
                  "Use `--check` on the committed artifacts to rederive the report.", ""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir",type=Path,default=HERE)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.check:
        finish(args.out_dir,True)
    else:
        out=args.out_dir.resolve()
        if not (out.is_relative_to(HERE) or out.is_relative_to(Path("/tmp").resolve())):
            parser.error("Output must be within Track 4 or /tmp")
        out.mkdir(parents=True,exist_ok=True)
        execute(out)
