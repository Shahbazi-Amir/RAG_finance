#!/usr/bin/env python3
"""Build a local P3M00 evidence packet. Requires Python 3.11+ and jsonschema."""

import hashlib
import json
import re
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
BRANCH = "feat/track5-structural-recall-85"
BASELINE = "benchmarks/baseline_v1/baseline_manifest.json"
NOTEBOOK = "notebooks/phase2/23_phase3_handoff.ipynb"
LOCK = "config/phase3/knowledge_release.lock"
CHECKPOINT = "artifacts/phase3/checkpoints/00_phase2_handoff.json"
REPORT = "reports/phase3/phase2_compatibility_report.md"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def local_path(path):
    candidate = ROOT / path
    if not candidate.resolve().is_relative_to(ROOT):
        raise ValueError(f"Outside the repository: {path}")
    return candidate


def read_json(path):
    return json.loads(local_path(path).read_bytes())


def digest(path):
    with local_path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def publish(path, content):
    target = local_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


# Structural checks from NB23.C009, applied to the immutable fixture corpus.
def check_bundle(case, validators, policy, source, synthetic_catalog):
    request_validator, response_validator, citation_validator = validators
    fp = source["source_fingerprint"]
    lock = source["version_trace"]
    if not request_validator.is_valid(case["request"]):
        return False, "REQUEST_SCHEMA_INVALID"

    r = case["response"]

    if not response_validator.is_valid(r):
        return False, "RESPONSE_SCHEMA_INVALID"

    trace = r["version_trace"]

    if (
        r["source_fingerprint"] != fp
        or trace["source_fingerprint"] != fp
        or trace["adapter_version"] != lock["adapter_version"]
        or trace["release_id"] != lock["release_id"]
    ):
        return False, "SOURCE_VERSION_LOCK_MISMATCH"

    status = r["outcome"]
    rule = policy["states"][status]

    if (
        rule["answer_text"] == "REQUIRED"
        and not (
            isinstance(r["answer_text"], str)
            and r["answer_text"].strip()
        )
    ):
        return False, "REQUIRED_ANSWER_TEXT_MISSING"

    if (
        rule["answer_text"] == "NULL"
        and r["answer_text"] is not None
    ):
        return False, "ERROR_RESPONSE_MUST_NOT_HAVE_TEXT"

    if (
        rule["claims_and_citations"] == "EMPTY"
        and (r["claims"] or r["citations"])
    ):
        return False, "CLAIMS_FORBIDDEN_FOR_STATUS"

    if (
        rule["claims_and_citations"] == "LINKED_NONEMPTY"
        and not (r["claims"] and r["citations"])
    ):
        return False, "SUPPORTED_ANSWER_REQUIRES_LINKED_REFERENCES"

    if rule["error"] == "NULL" and r["error"] is not None:
        return False, "UNEXPECTED_RUNTIME_ERROR"

    if (
        rule["error"] == "REQUIRED"
        and (
            r["error"] is None
            or r["error"]["code"] not in policy["error_codes_draft"]
        )
    ):
        return False, "UNKNOWN_OR_MISSING_RUNTIME_ERROR"

    if r["outcome"] == "ERROR" and r["confidence"] is not None:
        return False, "ERROR_CONFIDENCE_FORBIDDEN"

    claim_map = {
        c["claim_id"]: c for c in r["claims"]
    }
    citation_map = {
        c["citation_id"]: c for c in r["citations"]
    }

    if (
        len(claim_map) != len(r["claims"])
        or len(citation_map) != len(r["citations"])
    ):
        return False, "DUPLICATE_CLAIM_OR_CITATION_ID"

    for c in r["claims"]:
        if not c["citation_ids"]:
            return False, "CLAIM_WITHOUT_CITATION"

        for cite_id in c["citation_ids"]:
            if (
                cite_id not in citation_map
                or c["claim_id"]
                not in citation_map[cite_id]["claim_ids"]
            ):
                return False, "BROKEN_CLAIM_CITATION_LINK"

    for c in r["citations"]:
        for claim_id in c["claim_ids"]:
            if (
                claim_id not in claim_map
                or c["citation_id"]
                not in claim_map[claim_id]["citation_ids"]
            ):
                return False, "BROKEN_CITATION_CLAIM_LINK"

    detailed = case["resolved_citations"]

    if len(detailed) != len(citation_map):
        return False, "DETAILED_CITATION_CARDINALITY_MISMATCH"

    detailed_ids = set()

    for citation in detailed:
        if not citation_validator.is_valid(citation):
            return False, "CITATION_SCHEMA_INVALID"

        cid = citation["citation_id"]

        if (
            cid in detailed_ids
            or cid not in citation_map
            or citation["claim_ids"] != citation_map[cid]["claim_ids"]
        ):
            return False, "CITATION_PROJECTION_OR_DUPLICATE_MISMATCH"

        detailed_ids.add(cid)

        if (
            citation["source_type"] == "transcript"
            and citation["locator"]["source_line_start"]
            > citation["locator"]["source_line_end"]
        ):
            return False, "TRANSCRIPT_LINE_RANGE_INVALID"

        # This is a synthetic catalog, not real document resolution.
        role = cid.removeprefix("fixture-citation-")

        if (
            role not in synthetic_catalog
            or citation != synthetic_catalog[role]
        ):
            return False, "MOCK_CATALOG_DOCUMENT_OR_ATTRIBUTION_MISMATCH"

    return True, "SYNTHETIC_CROSS_CONTRACT_VALID_ONLY"



def notebook_receipt(notebook, cell_id):
    for cell in notebook["cells"]:
        if not "".join(cell["source"]).startswith(f"# NB23.{cell_id} —"):
            continue
        for output in cell.get("outputs", []):
            value = "".join(output.get("text", []))
            if value.lstrip().startswith("{"):
                return json.loads(value)
    raise ValueError(f"Saved receipt not found: {cell_id}")


def run_contract(fixtures, policy, source, contracts):
    cases = fixtures["fixture_cases"]
    census = (len(cases), sum(case["expected_valid"] is True for case in cases),
              sum(case["expected_valid"] is False for case in cases))
    if census != (41, 15, 26) or len({case["name"] for case in cases}) != 41:
        raise ValueError(f"C009 fixture census invalid: {census}")
    validators = tuple(Draft202012Validator(contracts[key])
                       for key in ("request", "response", "citation"))
    catalog = {}
    for case in cases:
        prefix = "positive_source_"
        if case["name"].startswith(prefix):
            citation, = case["bundle"]["resolved_citations"]
            catalog[case["name"].removeprefix(prefix)] = citation
    if len(catalog) != 6:
        raise ValueError("C009 source role coverage changed")
    results = []
    for case in cases:
        actual, reason = check_bundle(case["bundle"], validators, policy, source, catalog)
        expected = case["expected_valid"]
        results.append({"case": case["name"], "expected_valid": expected, "observed_valid": actual,
                        "reason": reason, "result": "PASS" if actual is expected else "FAIL"})
    return {"scope": "SYNTHETIC_C009", "positive": census[1], "negative": census[2],
            "passed": sum(row["result"] == "PASS" for row in results),
            "failed": sum(row["result"] == "FAIL" for row in results), "cases": results}


class Inventory:
    def __init__(self, tracked, groups):
        self.tracked = tracked
        self.groups = {group: {} for group in groups}

    def file(self, group, path, source, expected=None):
        path = str(path)
        key = (path, expected)
        if key in self.groups[group]:
            row = self.groups[group][key]
            if source not in row["sources"]:
                row["sources"].append(source)
            return row
        candidate = local_path(path)
        actual = digest(path) if candidate.is_file() else None
        status = "missing_checkout_asset"
        if actual is not None:
            status = "observed_checkout_sha256" if expected is None else (
                "verified_checkout_asset" if actual == expected else "hash_mismatch")
        row = {"path": path, "sources": [source], "sha256": actual,
               "expected_sha256": expected, "git_tracked": path in self.tracked, "status": status}
        self.groups[group][key] = row
        return row

    def external(self, group, path, expected, source, hash_scope="file_bytes", **metadata):
        self.groups[group][(path, expected)] = {
            "path": path, "expected_sha256": expected, "hash_scope": hash_scope,
            "sources": [source], "status": "pinned_external_asset",
            "verification": "NOT_VERIFIED", **metadata,
        }

    def references(self, group, node, source):
        if isinstance(node, dict):
            if isinstance(node.get("path"), str):
                expected = node.get("file_bytes_sha256", node.get("sha256"))
                if isinstance(expected, str) and re.fullmatch(r"[a-f0-9]{64}", expected):
                    self.file(group, node["path"], source, expected)
            for key, value in node.items():
                if key.endswith("_path") and isinstance(value, str):
                    expected = node.get(key.removesuffix("_path") + "_sha256")
                    if isinstance(expected, str) and re.fullmatch(r"[a-f0-9]{64}", expected):
                        self.file(group, value, source, expected)
                if isinstance(value, (dict, list)):
                    self.references(group, value, f"{source}.{key}")
        elif isinstance(node, list):
            for value in node:
                self.references(group, value, source)


def index_and_retrieval(inventory):
    group = "embedding_index"
    releases = {}
    for name in ("embedding", "dense_index", "sparse_index", "hybrid_retrieval", "reranking",
                 "context_builder"):
        category = group if name in ("embedding", "dense_index", "sparse_index") else (
            "retrieval_reranker_context")
        filename = "reranker" if name == "reranking" else name
        path = f"artifacts/phase2/{name}/{filename}_release_v1.json"
        inventory.file(category, path, path)
        release = releases[name] = read_json(path)
        inventory.references(category, release, path)
        if "manifest" in release:
            manifest = release["manifest"]["path"]
            if local_path(manifest).is_file():
                manifest_data = read_json(manifest)
                # Dense inventory paths are relative to the Qdrant storage root.
                manifest_data.pop("storage_inventory", None)
                inventory.references(category, manifest_data, manifest)

    context = releases["context_builder"]
    for name, path in context["input_paths"].items():
        if name in context["input_sha256"]:
            inventory.file("retrieval_reranker_context", path, "NB19 input_sha256",
                           context["input_sha256"][name])
    dense = releases["dense_index"]
    manifest = read_json(dense["manifest"]["path"])
    backend = dense["backend"]
    for entry in manifest["storage_inventory"]["files"]:
        inventory.file(group, f'{backend["storage_path"]}/{entry["path"]}',
                       "dense_index_manifest.storage_inventory", entry["sha256"])
    return releases, {
        "collection": backend["collection_name"], "point_count": dense["point_count"],
        "payload_schema": dense["payload_schema"], "vector_schema": dense["vector"],
        "logical_index_sha256": dense["logical_index_sha256"],
        "snapshot": dense["snapshot"], "receipt": dense["manifest"],
        "metadata_validation": "RELEASE_RECEIPTS_AGREE" if (
            backend == manifest["backend"] and dense["payload_schema"] == manifest["payload_schema"]
            and dense["point_count"] == manifest["index_content"]["point_count"]
            and dense["logical_index_sha256"] == manifest["index_content"]["logical_index_sha256"]
        ) else "RELEASE_RECEIPT_MISMATCH",
        "startup_validation": "NOT_EXECUTED",
    }


def main():
    if git("branch", "--show-current").strip() != BRANCH:
        raise SystemExit(f"Run only on {BRANCH}")
    tracked = set(git("ls-files", "-z").split("\0"))
    baseline = read_json(BASELINE)
    notebook = read_json(NOTEBOOK)
    c8 = notebook_receipt(notebook, "C008")
    c9 = notebook_receipt(notebook, "C009")
    c10 = notebook_receipt(notebook, "C010")
    c12 = notebook_receipt(notebook, "C012")
    groups = c8["authoritative_components_unresolved"]
    inventory = Inventory(tracked, groups)
    inventory.file("code", BASELINE, BASELINE)
    inventory.file("code", NOTEBOOK, NOTEBOOK)
    builder = Path(__file__).resolve().relative_to(ROOT).as_posix()
    inventory.file("code", builder, "P3M00 builder")
    inventory.file("code", "benchmarks/baseline_v1/run_baseline.py", BASELINE + ".reproduction")
    engine = baseline["engine"]
    inventory.external("code", engine["path"], engine["sha256"], BASELINE + ".engine")
    boundary = engine["c011"]
    inventory.external("code", "_RAG_finance_NB22E_v4_outputs/" + boundary["filename"],
                       boundary["sha256"], BASELINE + ".engine.c011")

    inventory.references("dataset_chunk", baseline["dataset"], BASELINE + ".dataset")
    split = baseline["dataset"]["split_receipt"]["path"]
    inventory.references("dataset_chunk", read_json(split)["input_file_receipts"], split)
    for path in sorted(local_path("artifacts/phase2/chunking").glob("*.json")):
        relative = path.relative_to(ROOT).as_posix()
        inventory.file("dataset_chunk", relative, relative)
        inventory.references("dataset_chunk", read_json(relative), relative)
    for name, expected in baseline["frozen_sha256"].items():
        inventory.file("evaluation", str(Path(BASELINE).parent / name), BASELINE + ".frozen_sha256",
                       expected)
    inventory.file("evaluation", split, BASELINE + ".dataset.split_receipt",
                   baseline["dataset"]["split_receipt"]["sha256"])
    inventory.file("evaluation", c12["readiness_gate_path"], NOTEBOOK + "#C012",
                   c12["readiness_gate_sha256"])
    inventory.file("evaluation", c10["matrix_path"], NOTEBOOK + "#C010", c10["matrix_sha256"])
    inventory.file("evaluation", c10["report_path"], NOTEBOOK + "#C010", c10["report_sha256"])
    inventory.file("evaluation", c12["evidence_index_path"], NOTEBOOK + "#C012",
                   c12["evidence_index_sha256"])
    inventory.file("policy", c8["source_version_lock_path"], NOTEBOOK + "#C008",
                   c8["source_version_lock_sha256"])
    releases, qdrant = index_and_retrieval(inventory)

    e5 = releases["embedding"]["embedding"]
    inventory.external("embedding_index", f'{e5["model_id"]}@{e5["revision"]}',
                       e5["snapshot_content_identity_sha256"], "embedding_release_v1.embedding",
                       hash_scope="snapshot_content_identity")
    onnx = baseline["settings"]["onnx"]
    model_ref = f'{onnx["model_id"]}@{onnx["revision"]}'
    inventory.external("model_prompt", f'{model_ref}/{onnx["model_alias_relative_inside_snapshot"]}',
                       onnx["model_sha256"], BASELINE + ".settings.onnx")
    for name, pin in onnx["tokenizer"]["files"].items():
        inventory.external("model_prompt", f"{model_ref}/{name}", pin["sha256"],
                           BASELINE + ".settings.onnx.tokenizer.files")
    prompt_cell = next("".join(cell["source"]) for cell in notebook["cells"]
                       if re.search(r'^    c340_sha = "[a-f0-9]{64}"$', "".join(cell["source"]),
                                    re.MULTILINE))
    prompt_sha = re.search(r'^    c340_sha = "([a-f0-9]{64})"$', prompt_cell, re.MULTILINE)[1]
    inventory.external("model_prompt", f"_RAG_finance_C340_preflight_outputs/C340.frozen_template.{prompt_sha}.json",
                       prompt_sha, NOTEBOOK + "#C014")

    schema_names = {"document": "document.schema.json", "request": "rag_request.schema.json",
                    "response": "rag_response.schema.json", "citation": "rag_citation.schema.json",
                    "status_policy": "rag_status_policy.v1.json"}
    schemas, contracts = {}, {}
    c9_report = read_json(c9["report_path"])
    inventory.file("policy", c9["report_path"], NOTEBOOK + "#C009", c9["report_sha256"])
    for kind, name in schema_names.items():
        path = f"schemas/phase2/{name}"
        pin = c9_report["contract_file_sha256"].get(kind)
        if kind == "document":
            c6 = notebook_receipt(notebook, "C006")
            c6_report = read_json(c6["report_path"])
            inventory.file("policy", c6["report_path"], NOTEBOOK + "#C006", c6["report_sha256"])
            pin = c6_report["nb07_document_schema_sha256"]
            inventory.file("dataset_chunk", "data/phase2/processed/documents_unified_v1.jsonl",
                           NOTEBOOK + "#C006", c6_report["nb07_canonical_documents_file_sha256"])
        schemas[kind] = inventory.file("policy", path, NOTEBOOK + "#C006/C009", pin)
        contracts[kind] = read_json(path)
        if kind != "status_policy":
            Draft202012Validator.check_schema(contracts[kind])

    prompt_checks = []
    for path in sorted(local_path("src/generation/policies").glob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT).as_posix()
        inventory.file("policy", relative, "src/generation/policies")
        if path.suffix == ".json":
            policy = read_json(relative)
            observed = hashlib.sha256(policy["system_prompt"].encode()).hexdigest()
            prompt_checks.append({"path": relative, "expected_sha256": policy["system_prompt_sha256"],
                                  "observed_sha256": observed,
                                  "match": observed == policy["system_prompt_sha256"]})
    inventory.file("policy", c9["fixture_path"], NOTEBOOK + "#C009", c9["fixture_sha256"])
    fixtures = read_json(c9["fixture_path"])
    source = {"source_fingerprint": c8["source_fingerprint"],
              "version_trace": {"adapter_version": c8["source_adapter_version"],
                                "release_id": c8["release_id_from_normalized_input"]}}
    tests = run_contract(fixtures, contracts["status_policy"], source, contracts)
    status_match = set(contracts["status_policy"]["states"]) == set(
        contracts["response"]["properties"]["outcome"]["enum"])
    component_rows = {group: list(rows.values()) for group, rows in inventory.groups.items()}
    component_hashes = {group: hashlib.sha256(encode(entries)).hexdigest()
                        for group, entries in component_rows.items()}
    rows = [row for entries in component_rows.values() for row in entries]
    mismatches = {(row["path"], row["expected_sha256"]) for row in rows
                  if row["status"] == "hash_mismatch"}
    counters = {"hash_mismatch": len(mismatches) + sum(not row["match"] for row in prompt_checks),
                "broken_contract": tests["failed"] + int(not status_match),
                "broken_locator": None, "invalid_attribution": None}
    partition = {status: sorted({row["path"] for row in rows if row["status"] == status})
                 for status in sorted({row["status"] for row in rows})}
    gate = read_json(c12["readiness_gate_path"])
    release_id = gate["formal_release_id"]
    # This producer collects evidence and does not execute the runtime acceptance gates.
    accepted = False
    head = git("rev-parse", "HEAD").strip()
    lock = {"schema_version": "p3m00.knowledge_release.lock.v1", "packet_id": "P3M00",
            "release_id": release_id, "accepted_for_phase3": accepted, "source_git_head": head,
            "components": component_rows, "component_evidence_sha256": component_hashes,
            "component_hash_scope": "UTF8_SORTED_JSON_EVIDENCE_ROWS",
            "schemas": schemas, "qdrant": qdrant,
            "baseline_model_pins": baseline["settings"],
            "rollback": {"target": "Frozen V4", "decision": "HOLD_BASELINE", "manifest": BASELINE,
                         "manifest_sha256": digest(BASELINE), "engine_sha256": engine["sha256"],
                         "execution_status": "NOT_EXECUTED"}}
    lock_bytes = encode(lock)
    checkpoint = {"schema_version": "p3m00.checkpoint.v1", "release_id": release_id,
                  "accepted_for_phase3": accepted, "formal_readiness": "BLOCKED",
                  "contract": tests, "counters": counters,
                  "counter_scope": {"hash_mismatch": "FILE_PINS_AND_POLICY_PROMPTS",
                                    "broken_contract": "SYNTHETIC_C009_AND_STATUS_SCHEMA",
                                    "broken_locator": "RUNTIME_NOT_EXECUTED",
                                    "invalid_attribution": "RUNTIME_NOT_EXECUTED"},
                  "asset_partition": partition,
                  "pinned_external_assets": [row for row in rows
                                             if row["status"] == "pinned_external_asset"],
                  "policy_prompt_hashes": prompt_checks, "qdrant": qdrant,
                  "upstream_gate": {"path": c12["readiness_gate_path"],
                                    "sha256": c12["readiness_gate_sha256"],
                                    "status": c12["formal_readiness"],
                                    "unresolved": groups},
                  "knowledge_release_lock": {"path": LOCK,
                                             "sha256": hashlib.sha256(lock_bytes).hexdigest()},
                  "end_to_end_smoke": "NOT_EXECUTED"}
    checkpoint_bytes = encode(checkpoint)
    report = f"""# گزارش سازگاری P3M00

وضعیت پذیرش رسمی `BLOCKED` · `accepted_for_phase3=false` · `release_id={json.dumps(release_id)}`.

| بررسی | نتیجه | شاهد |
|---|---|---|
| قرارداد C009 | {tests['passed']}/41 PASS، {tests['failed']} FAIL (۱۵ مثبت، ۲۶ منفی) | Fixture پین‌شده و اجرای محلی |
| تمامیت بایتی | {counters['hash_mismatch']} مغایرت، {len(partition.get('missing_checkout_asset', []))} فایل محلی غایب | تفکیک و هش‌ها در Lock و Checkpoint |
| Qdrant | `{qdrant['metadata_validation']}`، {qdrant['point_count']} Point طبق رسید | `{qdrant['receipt']['path']}` |
| Locator و Attribution اجرایی | اجرا نشده، هر دو شمارنده `null` | C009 فقط نمونهٔ ساختگی |
| سازگاری عقب‌رو C010 | {c10['actual_cross_version_tests']} آزمون واقعی بین نسخه‌ها | `{c10['matrix_path']}` |
| Smoke سرتاسری و Rollback | اجرا نشده | مرجع بازگشت در Lock |

پین‌های بیرونی شامل هش ثبت‌شده‌اند. پین E5 هویت محتوایی کل Snapshot است.
C012 پذیرش بالادست و اتصال قطعی هفت گروه به انتشار واحد را تأیید نکرده است.

- Lock — `{LOCK}`
- Checkpoint — `{CHECKPOINT}`
- SHA-256 Checkpoint — `{hashlib.sha256(checkpoint_bytes).hexdigest()}`
"""
    publish(LOCK, lock_bytes)
    publish(CHECKPOINT, checkpoint_bytes)
    publish(REPORT, report.encode())
    print(json.dumps({"contract": {k: v for k, v in tests.items() if k != "cases"},
                      "counters": counters, "accepted_for_phase3": accepted,
                      "assets": {k: len(v) for k, v in partition.items()}}, ensure_ascii=False))
    return int(bool(counters["hash_mismatch"] or counters["broken_contract"]
                    or partition.get("missing_checkout_asset")
                    or qdrant["metadata_validation"] == "RELEASE_RECEIPT_MISMATCH"))


if __name__ == "__main__":
    raise SystemExit(main())
