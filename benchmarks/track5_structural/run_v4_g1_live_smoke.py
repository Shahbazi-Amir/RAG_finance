"""Run the pinned five-query retrieval-only V4/G1 smoke in disposable storage."""
import argparse
from contextlib import ExitStack
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "track4_recall"))

from audit_spec03d import token_set
from run_spec03c import GOLD, canonical, inputs, read_rows, score, sha
from run_spec03d import ANCHOR, HOOK, exp
from run_spec03g_coverage import POLICIES, TOKEN_LIMIT, choose, make_index
from audit_v4_g1_local_assets import HUB, digest, snapshot_identity

PREFLIGHT = HERE / "v4_g1_live_smoke_preflight.json"
ASSETS = HERE / "v4_g1_local_asset_audit.json"
RULE_LOCK = HERE.parent / "track4_recall/spec03g_selection_lock.json"
DOCUMENTS = ROOT / "data/phase2/processed/documents_unified_v1.jsonl"
TAIL = b'    need(len(set(top)) == 10, "FINAL_TOP10_INCOMPLETE")'
OUT = HERE / "v4_g1_live_smoke_results.json"


def copy_pinned(source, target, expected):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    if digest(target) != expected:
        raise ValueError(f"Staged digest mismatch: {target.name}")


def prepare_lab(lab, reference):
    repo, hub = lab / "repo", lab / "hf/hub"
    for path, pin in reference["checkout_file_checks"].items():
        copy_pinned(ROOT / path, repo / path, pin["expected_sha256"])
    dense_manifest = json.loads((repo / "data/phase2/index/dense_index_v1/dense_index_manifest.json").read_bytes())
    # prepare_worker makes its own writable clone of these two receipt-bound storage files.
    storage = repo / dense_manifest["backend"]["storage_path"]
    if {str(p.relative_to(storage)) for p in storage.rglob("*") if p.is_file()} != {
            item["path"] for item in dense_manifest["storage_inventory"]["files"]}:
        raise ValueError("Isolated Qdrant file inventory differs")
    engine = None
    outputs = lab / "_RAG_finance_NB22E_v4_outputs"
    for pin in reference["external_pins"]:
        if not pin["required_for_retrieval"]:
            continue
        path, expected = pin["reference"], pin["sha256"]
        if "@" not in path:
            copy_pinned(ROOT.parent / path, lab / path, expected)
            if path.endswith(".py"):
                engine = lab / path
            continue
        model, tail = path.split("@")
        revision, _, filename = tail.partition("/")
        relative = Path("models--" + model.replace("/", "--")) / "snapshots" / revision
        if filename:
            copy_pinned(HUB / relative / filename, hub / relative / filename, expected)
        else:
            shutil.copytree(HUB / relative, hub / relative)
            if snapshot_identity(hub / relative)[0] != expected:
                raise ValueError("Staged E5 content identity differs")
    if engine is None:
        raise ValueError("Missing isolated engine")
    return repo, outputs, engine


def source_check(evidence, chunks, documents):
    missing, mismatch = [], []
    for item in evidence:
        chunk = chunks[item["chunk_id"]]
        for member in item["member_locators"]:
            key = member["document_id"]
            doc = documents.get(key)
            if doc is None:
                missing.append(key)
            elif (doc["source_id"] != chunk["source_id"] or doc["locator"] != member["locator"]
                  or doc["source_type"] != chunk["source_type"]):
                mismatch.append(key)
    return {"scope": "PINNED_NB07_DOCUMENT_SOURCE_AND_LOCATOR_IDENTITY",
            "missing_documents": sorted(set(missing)), "mismatched_documents": sorted(set(mismatch)),
            "pass": not missing and not mismatch,
            "semantic_citation_and_public_access": "NOT_TESTED"}


def run(result, lab):
    reference = json.loads(PREFLIGHT.read_bytes())
    if reference["reference_hashes"] != {path: digest(ROOT / path)
                                        for path in reference["reference_hashes"]}:
        raise ValueError("Preflight reference digests changed")
    result["phase"] = "validate_assets"
    audit_script = HERE / "audit_v4_g1_local_assets.py"
    audit = subprocess.check_output([sys.executable, "-B", str(audit_script)], cwd=ROOT)
    if audit != ASSETS.read_bytes():
        raise ValueError("Local asset audit differs from pinned receipt")
    manifest, chunks, qrels = inputs()
    questions = {r["candidate_id"]: r["evaluation_content"]["question"]
                 for r in read_rows((ROOT / GOLD).read_bytes())}
    document_sha = digest(DOCUMENTS)
    if document_sha != "4ad6c3bcb1580d49f692e1d8a0406ee4c08bbf580cbb473e37baa107e89f5f04":
        raise ValueError("NB07 canonical document bytes differ from C006")
    needed = {doc for chunk in chunks.values() for doc in chunk["member_document_ids"]}
    documents = {doc["document_id"]: doc for doc in read_rows(DOCUMENTS.read_bytes())
                 if doc["document_id"] in needed}
    rules = json.loads(RULE_LOCK.read_bytes())
    policy = POLICIES["G1_locator"]
    if rules["policies"]["G1_locator"] != list(policy) or rules["token_cap"] != TOKEN_LIMIT:
        raise ValueError("Frozen G1 selection lock mismatch")
    index = make_index(chunks)
    result["phase"] = "stage_lab"
    repo, outputs, engine = prepare_lab(lab, reference)
    result["staged"] = True
    result["hashes"] = {"runner": digest(Path(__file__)), "preflight": digest(PREFLIGHT),
                        "asset_audit": digest(ASSETS), "rule_lock": digest(RULE_LOCK),
                        "nb07_documents": document_sha, "engine": manifest["engine"]["sha256"]}
    result["environment"] = {name: importlib.metadata.version(name) for name in
                             ("numpy", "onnxruntime", "qdrant-client", "transformers",
                              "tokenizers", "sentence-transformers", "torch", "huggingface-hub")}

    captured, active = {}, {}
    original = exp.baseline.pinned
    timing = {}

    def instrument(path, expected):
        raw = original(path, expected)
        if path != engine:
            return raw
        if raw.count(ANCHOR) != 1 or raw.count(TAIL) != 1:
            raise ValueError("Frozen source anchors differ")
        return raw.replace(ANCHOR, ANCHOR + HOOK, 1).replace(
            TAIL, b"    top = _smoke_tail(top); " + TAIL.lstrip(), 1)

    def capture(dense, docs, chosen, hybrid, onnx, quota, char):
        if captured:
            raise ValueError("Unexpected second ranking capture")
        captured.update(dense100=dense, sparse100=[docs[i] for i in chosen], hybrid100=hybrid,
                        onnx100=onnx, quota100=quota, character800=char)

    def tail(top):
        return choose(captured, top, token_set(active["question"]), policy, chunks, index)             if active["arm"] == "G1_locator" else top

    def deny_network(*args, **kwargs):
        raise RuntimeError("SMOKE_NETWORK_DISABLED")

    tmp = lab / "tmp"
    tmp.mkdir()
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {"HF_HOME": str(lab / "hf"),
            "HF_HUB_CACHE": str(lab / "hf/hub"), "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1", "HF_HUB_DISABLE_TELEMETRY": "1",
            "TOKENIZERS_PARALLELISM": "false"}))
        for name in ("connect", "connect_ex", "sendto"):
            stack.enter_context(patch.object(socket.socket, name, deny_network))
        stack.enter_context(patch.object(socket, "getaddrinfo", deny_network))
        stack.enter_context(patch.object(tempfile, "tempdir", str(tmp)))
        for key, path in (("ROOT", repo), ("OUT", outputs), ("ENGINE", engine)):
            stack.enter_context(patch.object(exp.baseline, key, path))
        result["phase"] = "initialize_worker"
        started = time.perf_counter()
        with patch.object(exp.baseline, "pinned", instrument):
            retrieve, boundaries, dense_ms, dense_sha = exp.prepare_worker(stack, timing)
        result["startup_ms"] = (time.perf_counter() - started) * 1000
        result["qdrant_startup_ms"] = dense_ms
        result["dense_logical_sha256"] = dense_sha
        retrieve.__globals__.update(_spec03d_capture=capture, _smoke_tail=tail)
        for expected in reference["rows"]:
            key = expected["candidate_id"]
            gold, question_hash = qrels[key]
            if sha(questions[key].encode()) != question_hash or question_hash != expected["question_sha256"]:
                raise ValueError("Smoke question binding differs")
            for arm in expected["planned_order"]:
                result["phase"] = "retrieve"
                result["active_case"] = {"candidate_id": key, "arm": arm}
                captured.clear()
                timing.clear()
                active.update(question=questions[key], arm=arm)
                output, durations = exp.baseline.measure(retrieve, boundaries, questions[key])
                if output["generation_calls"] != 0 or output["fresh_reranker_pairs"] != 100:
                    raise ValueError("Frozen pair budget or generation invariant differs")
                evidence = output["final_top10"]
                top = [item["chunk_id"] for item in evidence]
                observed = {"top10": top, "context_sha256": sha(output["context"].encode()),
                            "member_locators_sha256": sha(canonical([e["member_locators"] for e in evidence])),
                            "metrics": score(top, gold)}
                wanted = expected["saved_replay_reference"][arm]
                stage_hashes = {name: sha(canonical(order)) for name, order in captured.items()}
                stages = expected["stage_order_reference_sha256_for_both_arms"]
                parity = {name: observed[name] == wanted[name] for name in observed}
                parity["question_sha256"] = output["question_sha256"] == question_hash
                parity["stage_orders"] = stage_hashes == stages
                healthy = expected["saved_replay_reference"]["V4"]["metrics"]["Recall@10"] == 1
                source = source_check(evidence, chunks, documents)
                result["rows"].append({"candidate_id": key, "arm": arm, **observed,
                    "stage_order_sha256": stage_hashes,
                    "different_stages": [name for name in stages if stage_hashes.get(name) != stages[name]],
                    "parity": parity, "healthy_v4": healthy,
                    "healthy_drop": healthy and observed["metrics"]["Recall@10"] < 1,
                    "source_check": source, "timings_ms": {**durations, **timing}})
                print(f"{len(result['rows'])}/10 {arm} {durations['t_total_ms']:.0f} ms",
                      file=sys.stderr, flush=True)
        result["phase"] = "cleanup_worker"
    result.pop("active_case", None)
    result["phase"] = "completed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    options = parser.parse_args()
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
    if branch != "feat/track5-structural-recall-85":
        raise SystemExit("Incorrect branch")
    result = {"scope": "FIVE_QUERY_RETRIEVAL_AND_NB07_RESOLUTION", "status": "BLOCKED_BEFORE_EXECUTION",
              "engine_decision": "HOLD_BASELINE", "phase": "preflight", "rows": []}
    started = time.perf_counter()
    with options.output.open("x", encoding="utf-8") as stream:
        try:
            with tempfile.TemporaryDirectory(prefix="track5-v4-g1-") as directory:
                lab = Path(directory)
                run(result, lab)
            result["status"] = "PASS" if all(all(r["parity"].values()) and not r["healthy_drop"]
                and r["source_check"]["pass"] for r in result["rows"]) else "FAIL"
        except Exception as error:
            message = str(error).replace(str(ROOT), "<repo>").replace(str(Path.home()), "<home>")
            if "lab" in locals():
                message = message.replace(str(lab), "<lab>")
            result["error"] = {"type": type(error).__name__, "message": message}
            if result["phase"] in ("retrieve", "cleanup_worker"):
                result["status"] = "ERROR_DURING_EXECUTION"
        finally:
            result["elapsed_ms"] = (time.perf_counter() - started) * 1000
            result["live_runs"] = {arm: sum(r["arm"] == arm for r in result["rows"])
                                   for arm in ("V4", "G1_locator")}
            json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    print(result["status"], result["phase"], result["live_runs"], result.get("error"))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
