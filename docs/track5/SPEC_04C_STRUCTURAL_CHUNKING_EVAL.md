# SPEC-04C — Structural chunking and same-Locator evaluation

**HOLD_BASELINE**

Both isolated collections use the frozen point vectors and BM25 scores. The structural collection binds a sidecar of exact-Locator siblings and same-region neighbors. From Hybrid Top10 anchors, the arm may replace at most four Hybrid100 tail children with linked children whose fixed-corpus IDF-weighted overlap beats the displaced tail. Inserted children retain their canonical IDs and get up to 220 characters of adjacent context on each side for ONNX scoring. Other pairs and final Context rendering retain their original text. The ONNX pair count remains 100. No embedding model, BM25 configuration or qrels changed. The topology, policy and parameters were locked before the first query.

Control collection `track5_04c_control_f0485a313a92`. Structural collection `track5_04c_structure_f4e77bdc7dc2`. Rule lock SHA-256 `5426eb6ade4b5c92dc775a1ef3109e8d118a8f90abd8f66ccd225df50b11deab`.

| N=100 gate | Control | Structural | Threshold |
|---|---:|---:|---:|
| Hybrid100 | 0.845000 | 0.848333 | ≥0.855 |
| Recall@1 | 0.328333 | 0.328333 | report |
| Recall@3 | 0.533333 | 0.533333 | report |
| Recall@5 | 0.645333 | 0.645333 | report |
| Recall@10 | 0.729000 | 0.729000 | ≥0.760 |
| MRR@10 | 0.632984 | 0.633540 | report |
| Healthy regressions | 0/59 | 0/59 | 0/59 |
| Total mean ms | 28566.772 | 19966.358 | observed |
| Total p50 ms | 27876.218 | 17257.172 | observed |
| Total p95 ms | 39039.420 | 28038.625 | observed |
| Peak RSS MB | 1890.374 | 2261.361 | observed |

Timing is live retrieval through Context, excluding one warmup per arm. The two arms ran serially in separate workers. Differences can include host variability.

| SPEC-03D slice | Pairs | Control Hybrid/Final hits | Structural Hybrid/Final hits |
|---|---:|---:|---:|
| locator_scope | 12 | 0 / 0 | 1 / 0 |
| boundary | 5 | 0 / 0 | 0 / 0 |

Structure injected 103 candidate–query pairs. Frozen qrels count selected atomic children. Neighbor context supplies evidence to the reranker and earns no extra qrels credit.

Both rollback drills removed their collections and scratch. All 17 reference file hashes matched SPEC-04B throughout.

N=100 Hybrid100 shortfall was 0.006667, Final Recall@10 shortfall was 0.031000, and healthy regressions were 0/59. No N=299 or N=399 candidate run was made and parameters were not retuned.

Recompute and verify the report with `python3 -B benchmarks/track5_structural/run_spec04c.py --check`. SPEC-04D awaits supervisor decision.
