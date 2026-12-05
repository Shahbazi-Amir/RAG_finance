"""Verify the named local V4 assets without importing the engine or model libraries."""
import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HUB = Path.home() / ".cache/huggingface/hub"
BRANCH = "feat/track5-structural-recall-85"


def read(path):
    return json.loads((ROOT / path).read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def snapshot_identity(folder):
    inventory = {path.relative_to(folder).as_posix(): {
        "size": path.stat().st_size, "sha256": digest(path)
    } for path in sorted(folder.rglob("*")) if path.is_file()}
    if not inventory:
        return None, 0
    payload = json.dumps(inventory, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest(), len(inventory)


def display(path):
    if path.is_relative_to(Path.home() / ".cache"):
        return "${HOME}/" + path.relative_to(Path.home()).as_posix()
    if path.is_relative_to(ROOT):
        return path.relative_to(ROOT).as_posix()
    return "../" + path.relative_to(ROOT.parent).as_posix()


def verify_asset(pin):
    reference = pin["path"]
    count = None
    if "@" in reference:
        model, revision_and_file = reference.split("@", 1)
        revision, _, filename = revision_and_file.partition("/")
        path = HUB / ("models--" + model.replace("/", "--")) / "snapshots" / revision
        if filename:
            path /= filename
            observed = digest(path) if path.is_file() else None
        else:
            observed, count = snapshot_identity(path)
    else:
        path = ROOT.parent / reference
        observed = digest(path) if path.is_file() else None
    return {
        "expected_reference": reference,
        "observed_local_path": display(path) if observed is not None else None,
        "resolved_bytes_path": display(path.resolve()) if path.is_file() else None,
        "expected_sha256": pin["expected_sha256"],
        "observed_sha256": observed,
        "hash_scope": pin["hash_scope"], "inventory_file_count": count,
        "matches": observed == pin["expected_sha256"],
    }


def installed(name):
    if name == "python":
        return platform.python_version()
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def main():
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True)
    if branch.strip() != BRANCH:
        raise SystemExit("Incorrect branch")
    checkpoint = read("artifacts/phase3/checkpoints/00_phase2_handoff.json")
    assets = [verify_asset(pin) for pin in checkpoint["pinned_external_assets"]]
    baseline = read("benchmarks/baseline_v1/baseline_manifest.json")
    receipt = baseline["engine"]["c011"]
    path = ROOT.parent / "_RAG_finance_NB22E_v4_outputs" / receipt["filename"]
    inputs, runtime = {}, {}
    if path.is_file() and digest(path) == receipt["sha256"]:
        contract = json.loads(path.read_bytes())["execution_contract"]
        for name, pin in contract["input_pins"].items():
            file = ROOT / pin["path"]
            if not file.resolve().is_relative_to(ROOT):
                raise ValueError(f"C011 input escapes checkout: {name}")
            actual = digest(file) if file.is_file() else None
            inputs[name] = {"path": pin["path"], "expected_sha256": pin["file_bytes_sha256"],
                            "observed_sha256": actual, "matches": actual == pin["file_bytes_sha256"]}
        for name, expected in contract["runtime_versions"].items():
            actual = installed(name)
            runtime[name] = {"expected": expected, "observed": actual, "matches": actual == expected}
    stage_ready = (all(a["matches"] for a in assets)
                   and bool(inputs) and all(v["matches"] for v in inputs.values())
                   and bool(runtime) and all(v["matches"] for v in runtime.values()))
    print(json.dumps({"scope": "LOCAL_READ_ONLY_BYTE_AUDIT",
                      "status": "ASSET_PINS_MATCH" if stage_ready else "ASSET_PREREQUISITE_OPEN",
                      "runtime_initialization": "NOT_EXECUTED", "smoke": "NOT_EXECUTED",
                      "host_architecture": platform.machine(), "assets": assets,
                      "c011_inputs": inputs, "c011_runtime_metadata": runtime},
                     ensure_ascii=False, indent=2))
    return 0 if stage_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
