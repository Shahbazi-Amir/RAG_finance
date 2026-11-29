"""Run unchanged V4 against the isolated SPEC-04B collection and rehearse rollback."""
from contextlib import ExitStack
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"track4_recall"))
from run_spec03c import GOLD, ROOT, canonical, dump, inputs, read_rows, reference100, sha
from run_spec03d import ANCHOR, HOOK, exp
import run_interleaved_ab as ab

from build_isolated_index import build, fingerprint, redirect

ROWS=HERE/"spec04b_control_rows.jsonl"
RECEIPT=HERE/"spec04b_rollback_receipt.json"


def run():
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    manifest,_,qrels=inputs()
    ref=reference100(manifest)
    questions={r["candidate_id"]:r["evaluation_content"]["question"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    before=fingerprint()
    capture={}
    started=time.perf_counter()
    with build(before) as (dense,lexical,collection,receipt), ExitStack() as stack, ROWS.open("x") as out:
        with redirect(exp,dense,lexical,collection):
            pinned=exp.baseline.pinned
            def instrument(path,digest):
                raw=pinned(path,digest)
                if path==exp.baseline.ENGINE:
                    assert raw.count(ANCHOR)==1
                    raw=raw.replace(ANCHOR,ANCHOR+HOOK,1)
                return raw
            exp.baseline.pinned=instrument
            timing={}
            retrieve,boundaries,_,logical=exp.prepare_worker(stack,timing)
        receipt["qdrant_logical_sha256"]=logical
        receipt["start_ms"]=(time.perf_counter()-started)*1000
        def ranks(dense_ids,docs,chosen,hybrid,onnx,quota,char):
            capture.update(dense100=dense_ids,sparse100=[docs[i] for i in chosen],
                           hybrid100=hybrid,onnx100=onnx,quota100=quota,character800=char)
        retrieve.__globals__["_spec03d_capture"]=ranks
        for i,old in enumerate([ref[0],*ref]):
            key=old["candidate_id"]
            gold,digest=qrels[key]
            assert sha(questions[key].encode())==digest
            capture.clear()
            row=exp.observation(retrieve,boundaries,timing,(key,questions[key],gold),
                                "steady" if i else "warmup")
            if i and any(row[k]!=old[k] for k in ("pre_rerank","post_rerank","final","context_sha256")):
                raise ValueError(f"Frozen control parity differs on {key}")
            out.write(canonical({**row,**capture,**ab.memory()}).decode()+"\n")
            out.flush()
            print(f"{i}/100 {row['phase']} {row['t_total_ms']:.3f} ms",flush=True)
    after=fingerprint()
    receipt.update(before=before,after=after,protected_bytes_unchanged=before==after)
    if not all(receipt[key] for key in ("protected_bytes_unchanged","isolated_storage_removed",
                                        "collection_absent_after_deactivate")):
        raise ValueError("Rollback failed")
    dump(RECEIPT,receipt)


if __name__=="__main__":
    run()
