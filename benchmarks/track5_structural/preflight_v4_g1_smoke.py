"""Read-only prerequisite and reference check for the five-query live Smoke."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
BASE = "benchmarks/baseline_v1/baseline_manifest.json"
DIR = "benchmarks/track4_recall"
REPLAY = "benchmarks/track5_structural/v4_g1_independent_replay.json"
DESIGN = "docs/track5/V4_G1_INDEPENDENT_REPLAY.md"
DESIGN_COMMIT = "30964a58d461a65675fbc0dbc5ac5dceae86e751"
PREFIX = "golden_v2_candidate_"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return (ROOT / path).read_bytes()


def load(path):
    return json.loads(read(path))


def main():
    start = time.perf_counter()
    if git("branch", "--show-current").decode().strip() != "feat/track5-structural-recall-85":
        raise SystemExit("Incorrect branch")
    design = git("show", f"{DESIGN_COMMIT}:{DESIGN}")
    table = design.decode().split("## کوچک‌ترین آزمون زندهٔ پیشنهادی برای تشخیص", 1)[1]
    ids = [PREFIX + line.split("`")[1] for line in table.splitlines()
           if line.startswith("| `")]
    if len(ids) != 5 or len(set(ids)) != 5:
        raise ValueError("Invalid locked Smoke cohort")

    manifest = load(BASE)
    replay = load(REPLAY)
    trace_path = f"{DIR}/spec03e_n299_rank_trace.jsonl"
    trace_raw = read(trace_path)
    trace_sha = sha(trace_raw)
    if trace_sha != replay["inputs_sha256"][trace_path] or trace_sha != load(
            f"{DIR}/spec03e_results.json")["remainder_trace_sha256"]:
        raise ValueError("N=299 trace digest mismatch")
    trace = {row["candidate_id"]: row for row in map(json.loads, trace_raw.splitlines())}
    saved = {row["candidate_id"]: row for row in replay["rows"][100:]}
    if len(trace) != 299 or list(trace) != list(saved):
        raise ValueError("Disjoint reference order mismatch")

    pins = load("artifacts/phase3/checkpoints/00_phase2_handoff.json")["pinned_external_assets"]
    external = []
    for pin in pins:
        path = ROOT / pin["path"]
        # The P3M00 paths are labels for external assets. Never follow links outside checkout.
        in_checkout = path.resolve().is_relative_to(ROOT) and path.exists()
        external.append({
            "reference": pin["path"],
            "sha256": pin["expected_sha256"],
            "hash_scope": pin["hash_scope"],
            "checkout_status": "PRESENT_AT_RECORDED_RELATIVE_PATH" if in_checkout else
                               "NOT_AVAILABLE_AT_RECORDED_PATH_IN_CHECKOUT",
            "required_for_retrieval": not path.name.startswith("C340."),
            "external_bytes_verified": False,
        })

    local = {}
    dense = load("artifacts/phase2/dense_index/dense_index_release_v1.json")
    sparse = load("artifacts/phase2/sparse_index/sparse_index_release_v1.json")
    dense_manifest = load(dense["manifest"]["path"])
    sparse_manifest = load(sparse["manifest"]["path"])
    local_pins = [dense["manifest"], dense["snapshot"], sparse["manifest"]]
    local_pins.extend(sparse_manifest["files"].values())
    local_pins.extend({"path": f'{dense["backend"]["storage_path"]}/{row["path"]}',
                       "sha256": row["sha256"]} for row in dense_manifest["storage_inventory"]["files"])
    chunk_pin = dense["inputs"]
    local_pins.append({"path": chunk_pin["chunk_path"], "sha256": chunk_pin["chunk_sha256"]})
    for pin in local_pins:
        path = pin["path"]
        file = ROOT / path
        observed = sha(file.read_bytes()) if file.is_file() else None
        local[path] = {"expected_sha256": pin["sha256"], "observed_sha256": observed,
                       "matches": observed == pin["sha256"]}

    rows = []
    for pos, key in enumerate(ids):
        row, expected = trace[key], saved[key]
        control, candidate = expected["baseline"], expected["arms"]["G1_locator"]
        if row["context_sha256"] != control["context_sha256"]:
            raise ValueError(f"Control Context reference mismatch: {key}")
        if row["final"]["metrics"] != control["metrics"]:
            raise ValueError(f"Control score reference mismatch: {key}")
        top10 = row["final"]["top10"]
        replacement = candidate["replaced_tail"]
        if replacement and replacement[0] != top10[-1]:
            raise ValueError(f"Unexpected replacement tail: {key}")
        stages = {name: sha(json.dumps(row[name], separators=(",", ":")).encode())
                  for name in ("dense100", "sparse100", "hybrid100", "onnx100", "quota100",
                               "character800")}
        rows.append({
            "candidate_id": key, "question_sha256": row["question_sha256"],
            "planned_order": ["V4", "G1_locator"] if pos % 2 == 0 else ["G1_locator", "V4"],
            "stage_order_reference_sha256_for_both_arms": stages,
            "saved_replay_reference": {
                "V4": {**control, "top10": top10},
                "G1_locator": {**candidate, "top10": top10[:9] + [replacement[1]]
                               if replacement else top10},
            },
            "live": {"V4": None, "G1_locator": None, "elapsed_ms": None,
                     "stage_parity": None, "context_parity": None, "member_locator_parity": None,
                     "recall": None, "source_validity": None},
        })

    result = {
        "smoke_status": "BLOCKED_BEFORE_EXECUTION",
        "engine_decision": "HOLD_BASELINE",
        "primary_blocker": "PINNED_RUNTIME_ASSETS_NOT_VERIFIED_WITHIN_AUTHORIZED_CHECKOUT",
        "live_runs": {"V4": 0, "G1_locator": 0},
        "live_elapsed_ms": None, "design_commit": DESIGN_COMMIT,
        "reference_hashes": {DESIGN: sha(design), BASE: sha(read(BASE)), REPLAY: sha(read(REPLAY)),
                             trace_path: trace_sha},
        "frozen_model_manifest_id": manifest["settings"]["onnx"]["model_id"],
        "external_pins": external, "checkout_file_checks": local, "rows": rows,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    print(f"Preflight only: {(time.perf_counter() - start) * 1000:.3f} ms",
          file=sys.stderr)


if __name__ == "__main__":
    main()
