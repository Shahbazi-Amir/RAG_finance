"""Capture full frozen V4 rankings with the existing Qdrant reuse adapter."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
from run_spec03c import BASE, GOLD, HERE, RANKS, ROOT, canonical, inputs, read_rows, reference100, sha, score

sys.path.insert(0, str(HERE.parent/"speed_exp_v1"))
import run_qdrant_reuse_exp as exp

TRACE = HERE/"n100_full_rank_trace.jsonl"
ANCHOR = b"    char_rank = sorted(char_scores, key=lambda cid: (-char_scores[cid], cid))[:800]"
HOOK = b"; _spec03d_capture(dense_ids, doc_ids, chosen, hybrid, local, quota, char_rank)"


def run():
    manifest, _, qrels = inputs()
    capture_trace(TRACE, reference100(manifest), qrels)


def capture_trace(path, reference, qrels):
    exists = path.exists()
    raw = path.read_bytes() if exists else b""
    if raw and not raw.endswith(b"\n"):
        raise ValueError("Existing rank trace ends with an incomplete line")
    previous = read_rows(raw)
    if len(previous) > len(reference):
        raise ValueError("Existing trace has more rows than the reference")
    for row, old in zip(previous, reference):
        validate_row(row, old, qrels[old["candidate_id"]][0])
    if len(previous) == len(reference):
        return
    questions = {r["candidate_id"]:r["evaluation_content"]["question"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    captured = {}
    pinned = exp.baseline.pinned

    def instrument(path, digest):
        raw = pinned(path,digest)
        if path != exp.baseline.ENGINE:
            return raw
        if raw.count(ANCHOR)!=1:
            raise ValueError("Frozen character ranking anchor differs")
        return raw.replace(ANCHOR, ANCHOR+HOOK, 1)

    def capture(dense, docs, chosen, hybrid, onnx, quota, char):
        if captured:
            raise RuntimeError("Unexpected second ranking capture")
        captured.update(dense100=dense,sparse100=[docs[i] for i in chosen],
                        hybrid100=hybrid,onnx100=onnx,quota100=quota,character800=char)

    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    timing = {}
    with ExitStack() as stack, path.open("a" if exists else "x",encoding="utf-8") as out:
        with patch.object(exp.baseline,"pinned",instrument):
            retrieve,boundaries,_,_ = exp.prepare_worker(stack,timing)
        retrieve.__globals__["_spec03d_capture"]=capture
        for i,old in enumerate(reference[len(previous):],len(previous)+1):
            key=old["candidate_id"]
            gold,question_hash=qrels[key]
            assert sha(questions[key].encode())==question_hash
            captured.clear()
            obs=exp.observation(retrieve,boundaries,timing,(key,questions[key],gold),"steady")
            for name in (*RANKS,"context_sha256","question_sha256"):
                if old[name]!=obs[name]:
                    raise ValueError(f"Frozen ranking or Context identity differs for {key} ({name})")
            record={**obs,**captured}
            validate_row(record,old,gold)
            out.write(canonical(record).decode()+"\n")
            out.flush()
            print(f"Captured {i}/{len(reference)}, {obs['t_total_ms']:.3f} ms",flush=True)


def validate_row(row,old,gold):
    for name,length in (("dense100",100),("hybrid100",100),("onnx100",100),("quota100",100)):
        if len(row[name])!=length or len(set(row[name]))!=length:
            raise ValueError(f"Invalid {name}")
    for name,length in (("sparse100",100),("character800",800)):
        if len(row[name])>length or len(row[name])!=len(set(row[name])):
            raise ValueError(f"Invalid {name}")
    if (set(row["onnx100"])!=set(row["hybrid100"]) or set(row["quota100"])!=set(row["hybrid100"])
            or row["pre_rerank"]["top10"]!=row["hybrid100"][:10]
            or row["post_rerank"]["top10"]!=row["onnx100"][:10]
            or row["final"]["metrics"]!=score(row["final"]["top10"],gold)
            or any(row[k]!=old[k] for k in ("candidate_id","question_sha256","context_sha256",*RANKS))):
        raise ValueError(f"Trace parity failed for {old['candidate_id']}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run()
