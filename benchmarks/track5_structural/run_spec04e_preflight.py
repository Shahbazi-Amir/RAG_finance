"""Verify clean Frozen V4 evidence and inventory the offline SPEC-04E model inputs."""
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from statistics import mean
import sys

from build_isolated_index import HERE, fingerprint
from run_spec04c import canonical, inputs, load, read_rows, sha
from run_spec03c import reference100, score
from run_spec03d import TRACE, validate_row


def package_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def model_inventory():
    hub = Path.home() / ".cache/huggingface/hub"
    models = []
    for repo in sorted(hub.glob("models--*")):
        if not repo.is_dir():
            continue
        model_id = repo.name.removeprefix("models--").replace("--", "/", 1)
        for snapshot in sorted((repo / "snapshots").glob("*")):
            assets = sorted(str(path.relative_to(snapshot)) for path in snapshot.rglob("*")
                            if path.is_file() and path.stat().st_mode & 0o777 != 0o600
                            and path.suffix in {".onnx", ".safetensors", ".gguf"})
            models.append(dict(model_id=model_id, revision=snapshot.name, assets=assets))
    return models


def preflight():
    before = fingerprint()
    receipt = load(HERE / "spec04b_rollback_receipt.json")
    if len(before) != 17 or before != receipt["before"] or before != receipt["after"]:
        raise ValueError("Frozen reference hashes differ")
    manifest, _, qrels = inputs()
    audit = load(TRACE.parent / "spec03d_coverage_audit.json")
    raw = TRACE.read_bytes()
    if sha(raw) != audit["trace_sha256"]:
        raise ValueError("SPEC-03D trace digest differs")
    rows = read_rows(raw)
    control_file = HERE / "spec04b_control_rows.jsonl"
    control_raw = control_file.read_bytes()
    sanity = load(HERE / "spec04b_control_sanity.json")
    if sha(control_raw) != sanity["rows_sha256"]:
        raise ValueError("SPEC-04B control trace digest differs")
    control = {row["candidate_id"]: row for row in read_rows(control_raw) if row["phase"] == "steady"}
    early = []
    final_missed = []
    metrics = []
    hybrid = []
    for row, reference in zip(rows, reference100(manifest), strict=True):
        key = row["candidate_id"]
        gold, question_hash = qrels[key]
        validate_row(row, reference, gold)
        if question_hash != row["question_sha256"] or any(
            row[field] != control[key][field] for field in ("hybrid100", "final", "context_sha256")
        ):
            raise ValueError(f"Clean control differs for {key}")
        covered = gold.intersection(row["hybrid100"])
        final = row["final"]["top10"]
        early.extend(dict(candidate_id=key, chunk_id=cid, frozen_final_hit=cid in final)
                     for cid in sorted(covered.difference(row["hybrid100"][:10])))
        final_missed.extend(dict(candidate_id=key, chunk_id=cid)
                            for cid in sorted(covered.difference(final)))
        metrics.append(score(final, gold))
        hybrid.append(len(covered) / len(gold))
    recorded = sanity["populations"]["100"]
    computed = {key: mean(row[key] for row in metrics) for key in recorded["final"]}
    if (len(rows), len(early), len(final_missed)) != (100, 40, 28) or any(
        abs(computed[key] - value) > 1e-12 for key, value in recorded["final"].items()
    ) or abs(mean(hybrid) - recorded["hybrid100_recall"]) > 1e-12 or sum(
        row["Recall@10"] == 1 for row in metrics
    ) != recorded["healthy_total"]:
        raise ValueError("Frozen V4 recomputation differs")
    inventory = model_inventory()
    after = fingerprint()
    if before != after:
        raise ValueError("Protected files changed during SPEC-04E preflight")
    return {
        "spec": "SPEC-04E",
        "status": "BLOCKED_LOCAL_MODEL_PREFLIGHT",
        "verdict": "HOLD_BASELINE",
        "source": "Clean Frozen V4, SPEC-04B control measurements and SPEC-03D frozen rank trace",
        "runtime": {name: package_version(name) for name in (
            "onnxruntime", "onnx", "torch", "transformers", "qdrant-client", "optimum")},
        "model_inventory": inventory,
        "control_n100": recorded,
        "slice": {"hybrid100_outside_initial_top10": len(early),
                  "recovered_by_frozen_final": sum(row["frozen_final_hit"] for row in early),
                  "hybrid100_outside_frozen_final_top10": len(final_missed),
                  "initial_misses": early, "final_misses": final_missed},
        "gates": {"n100_hybrid100_min": 0.920, "n100_final_recall10_min": 0.850,
                  "n100_healthy_drop_max": 0, "n100_healthy_population": 59,
                  "n399_final_recall10_min": 0.750, "n399_healthy_drop_max": 0,
                  "n399_healthy_population": 212},
        "stage1": {"status": "NOT_RUN", "reason": "No locally runnable alternate ONNX reranker",
                   "n100": None, "recovered_pairs": None},
        "stage2": {"status": "NOT_RUN", "reason": "No eligible cached alternate multilingual embedding",
                   "collection": None, "standalone_n100": None, "paired_n100": None},
        "validation": {"n299": None, "n399": None, "healthy_regressions": None,
                       "reason": "No measured candidate qualified for validation"},
        "cleanup": {"scratch_created": False, "collection_created": False,
                    "protected_hashes_matching": len(before), "before": before, "after": after},
    }


if __name__ == "__main__":
    sys.stdout.buffer.write(canonical(preflight()) + b"\n")
