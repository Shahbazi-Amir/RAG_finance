"""Verify copied C055 vector identity and coverage without opening its original."""
from collections import defaultdict
import json
from pathlib import Path
import stat
import subprocess

import numpy as np

from run_spec04e1b_reranker import ROOT, HERE, GOLD, TRACE, inputs, read_rows, sha, atomic_write
from run_spec03c import canonical
from verify_gates import ordered_reference

COPY = ROOT.parent / "_track5_c055_readonly_copy"
CONTRACT = "7843b367ff034c7c9b20c0c326266d21c112f5c60cfb9022b065b0d06f00a059"
HYBRID = "data/phase2/retrieval/hybrid_retrieval_v1/hybrid_candidates_v1.jsonl"


def git_input(path):
    return subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT)


def validation_ids(chunks, questions, qrels):
    dev = sorted(row["candidate_id"] for row in read_rows(git_input(HYBRID))
                 if row["split"] == "development")
    parent = dict(zip(dev, dev))

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    seen = {}
    for key in dev:
        for cid in qrels[key][0]:
            source = chunks[cid]["source_id"]
            a, b = find(key), find(seen.setdefault(source, key))
            parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for key in dev:
        groups[find(key)].append(key)
    strata = defaultdict(list)
    for key, group in groups.items():
        label = ",".join(sorted({s for query in group for s in questions[query]["source_types"]}))
        strata[label].append(key)
    result = []
    for label, keys in strata.items():
        keys.sort(key=lambda key: (sha(("NB22F_COMPONENT_SPLIT_V1" + label + key).encode()), key))
        n = max(1, len(keys) // 5)
        result.extend(query for key in keys[-2*n:-n] for query in groups[key])
    if len(dev) != 2664 or len(result) != 533:
        raise ValueError("Historical cache population differs")
    return sorted(result)


def read_copy():
    if COPY.resolve(strict=True) != COPY or not COPY.is_dir():
        raise ValueError("C055 copy path is indirect")
    subdir = COPY / CONTRACT
    if subdir.resolve(strict=True) != subdir:
        raise ValueError("C055 contract path is indirect")
    files = {}
    for path in sorted(subdir.iterdir()):
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) == 0o600
                or not path.name.startswith("batch_") or path.suffix != ".json"):
            raise ValueError("Unexpected C055 copied artifact")
        files[path.name] = path.read_bytes()
    if len(files) != 504:
        raise ValueError("C055 copied inventory differs")
    return files


def verify_cache(include_vectors=False):
    manifest, chunks, qrels = inputs()
    gold_raw = git_input(GOLD)
    if sha(gold_raw) != "b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2":
        raise ValueError("Historical Golden bytes differ")
    questions = {row["candidate_id"]: row for row in read_rows(gold_raw)}
    query_ids = validation_ids(chunks, questions, qrels)
    texts = [chunks[key]["content"] for key in sorted(chunks)]
    texts.extend(questions[key]["evaluation_content"]["question"] for key in query_ids)
    files = read_copy()
    hashes = {name: sha(raw) for name, raw in files.items()}
    vector_batches = []
    for start in range(0, len(texts), 16):
        end = min(start + 16, len(texts))
        key = f"batch_{start:06d}_{end:06d}"
        response = json.loads(files[key + ".response.json"])
        attempt = json.loads(files[key + ".attempt.json"])
        identity = dict(contract=CONTRACT, start=start, end=end,
                        request_sha256=sha(canonical(dict(model="Bge-m3", input=texts[start:end]))))
        if response["identity"] != identity or attempt["identity"] != identity:
            raise ValueError(f"C055 request identity differs at offset {start}")
        content = response["response_text"]
        if response["http_status"] != 200 or sha(content.encode()) != response["response_sha256"]:
            raise ValueError("C055 response integrity differs")
        body = json.loads(content)
        records = sorted(body["data"], key=lambda row: row["index"])
        vectors = np.asarray([row["embedding"] for row in records], dtype=np.float32)
        if (body["model"] != "Bge-m3" or [r["index"] for r in records] != list(range(end-start))
                or vectors.shape != (end-start, 1024) or not np.isfinite(vectors).all()
                or not (np.linalg.norm(vectors, axis=1) > 0).all()):
            raise ValueError("Invalid C055 copied vectors")
        if include_vectors:
            vector_batches.append(vectors)
    if hashes != {name: sha(raw) for name, raw in read_copy().items()}:
        raise ValueError("C055 copy changed during verification")
    ordered = [row["candidate_id"] for row in ordered_reference(manifest)]
    if ordered[:100] != [row["candidate_id"] for row in read_rows(TRACE.read_bytes())]:
        raise ValueError("Locked N=100 order differs")
    cached = set(query_ids)
    cohorts = {"100": ordered[:100], "299": ordered[100:], "399": ordered}
    coverage = {n: sum(key in cached for key in keys) for n, keys in cohorts.items()}
    receipt = dict(chunks=len(chunks), dimensions=1024, cached_queries=len(query_ids),
                   copy_files=len(hashes), copy_sha256=sha(canonical(hashes)), query_coverage=coverage)
    if include_vectors:
        matrix = np.concatenate(vector_batches)
        return receipt, dict(zip(sorted(chunks), matrix[:len(chunks)], strict=True)), dict(
            zip(query_ids, matrix[len(chunks):], strict=True))
    return receipt


if __name__ == "__main__":
    result = verify_cache()
    atomic_write(HERE / "spec04e1b_cache_receipt.json", result)
    print(json.dumps(result))
