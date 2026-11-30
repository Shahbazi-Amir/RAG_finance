"""Evaluate copied BGE-M3 vectors on the covered locked N=100 questions."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import tempfile
from time import perf_counter
from unittest.mock import patch

import numpy as np

from build_isolated_index import build, fingerprint, redirect
from run_spec04e1b_cache import HERE, GOLD, TRACE, git_input, verify_cache, read_copy
from run_spec04e1b_reranker import atomic_write
from run_spec03c import canonical, inputs, read_rows, sha
from run_spec03d import ANCHOR, HOOK, exp
import run_interleaved_ab as ab


def main():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    from qdrant_client import QdrantClient, models

    before = fingerprint()
    frozen_receipt = json.loads((HERE / "spec04b_rollback_receipt.json").read_bytes())
    if len(before) != 17 or before != frozen_receipt["after"]:
        raise ValueError("Frozen reference differs")
    receipt, passages, queries = verify_cache(include_vectors=True)
    _, _, qrels = inputs()
    question_rows = read_rows(git_input(GOLD))
    questions = {r["candidate_id"]: r["evaluation_content"]["question"] for r in question_rows}
    refs = [row for row in read_rows(TRACE.read_bytes()) if row["candidate_id"] in queries]
    if len(refs) != receipt["query_coverage"]["100"] or not refs:
        raise ValueError("No verified locked questions")
    digest = sha(canonical({"copy_sha256": receipt["copy_sha256"], "dimension": 1024,
                           "distance": "cosine", "source": "C055"}))
    collection = "track5_04e1b_bgem3_" + digest[:12]
    capture, timing, results = {}, {}, []
    with tempfile.TemporaryDirectory(dir=HERE, prefix=collection + "_") as directory:
        scratch = Path(directory)
        with ExitStack() as stack:
            client = QdrantClient(path=str(scratch / "qdrant"))
            stack.callback(client.close)
            client.create_collection(collection, vectors_config=models.VectorParams(
                size=1024, distance=models.Distance.COSINE))
            points = list(passages.items())
            for start in range(0, len(points), 128):
                client.upsert(collection, points=[models.PointStruct(
                    id=i, vector=vector.tolist(), payload={"chunk_id": key})
                    for i, (key, vector) in enumerate(points[start:start+128], start)])
            if client.count(collection, exact=True).count != 3488:
                raise ValueError("Isolated point count differs")
            with build(before) as (dense, lexical, clone, clone_receipt), ExitStack() as worker:
                with redirect(exp, dense, lexical, clone):
                    pinned = exp.baseline.pinned

                    def instrument(path, expected):
                        raw = pinned(path, expected)
                        if path == exp.baseline.ENGINE:
                            if raw.count(ANCHOR) != 1:
                                raise ValueError("Frozen source anchor differs")
                            return raw.replace(ANCHOR, ANCHOR + HOOK, 1)
                        return raw

                    with patch.object(exp.baseline, "pinned", instrument):
                        retrieve, boundaries, _, _ = exp.prepare_worker(worker, timing)
                env = retrieve.__globals__

                def capture_stage(dense_ids, docs, selected, hybrid, onnx, quota, character):
                    capture.update(hybrid100=hybrid, dense100=dense_ids, character800=character,
                                   sparse100=[docs[i] for i in selected])

                def search(**kwargs):
                    started = perf_counter()
                    response = client.query_points(collection_name=collection, query=current.tolist(),
                                                   limit=kwargs["limit"], with_payload=True,
                                                   with_vectors=False)
                    timing["t_qdrant_search_ms"] = (perf_counter() - started) * 1000
                    return response

                def cached_vector(*args, **kwargs):
                    started = perf_counter()
                    # The frozen engine validates a 384d E5 vector. The dense search adapter
                    # consumes the bound 1024d cache vector directly instead of this sentinel.
                    vector = np.zeros((1, 384), dtype=np.float32)
                    vector[0, 0] = 1
                    timing["t_e5_encode_ms"] = (perf_counter() - started) * 1000
                    return vector

                env.update(_spec03d_capture=capture_stage, _worker_qdrant_search=search)
                embedder = env["_d08_worker_state"]["embedder"]
                with patch.object(embedder, "encode", cached_vector):
                    for i, old in enumerate([refs[0], *refs]):
                        key = old["candidate_id"]
                        relevant, digest_q = qrels[key]
                        if sha(questions[key].encode()) != digest_q:
                            raise ValueError("Locked question text differs")
                        current = queries[key]
                        capture.clear()
                        row = exp.observation(retrieve, boundaries, timing,
                                              (key, questions[key], relevant), "steady" if i else "warmup")
                        if capture["sparse100"] != old["sparse100"] or capture["character800"] != old["character800"]:
                            raise ValueError("Frozen lexical ranks differ")
                        if i:
                            results.append({**row, **capture, **ab.memory()})
                        print(f"Part A {i}/{len(refs)}", flush=True)
            client.delete_collection(collection)
            absent = not client.collection_exists(collection)
    if (not absent or scratch.exists() or fingerprint() != before
            or not clone_receipt["isolated_storage_removed"] or not clone_receipt["collection_absent_after_deactivate"]
            or sha(canonical({name: sha(raw) for name, raw in read_copy().items()})) != receipt["copy_sha256"]):
        raise ValueError("Part A cleanup or reference integrity failed")
    atomic_write(HERE / "spec04e1b_embedding_receipt.json",
                 dict(cache=receipt, collection=collection, collection_absent=absent,
                      scratch_removed=True, references_matching=len(before), rows=results))


if __name__ == "__main__":
    main()
