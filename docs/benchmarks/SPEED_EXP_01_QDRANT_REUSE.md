# SPEC-02B — Worker-owned Qdrant snapshot reuse

This report covers 100 locked steady queries. The summary SHA-256 is `cc2a8d32b74524ae2ef9ed419c51ab23037928c0a11e6e27a8e276ac8e356867`.

Mean changes versus the frozen run were -5675.624 ms for Dense, +10473.928 ms for rerank, and +6472.123 ms end to end.

The measured end-to-end mean increased. Use a matched, interleaved before/after run to check the rerank variance before adopting the change for end-to-end speed.

The harness loads SHA-pinned NB23 private V4 and adapts its Dense block in memory. It copies the index to worker-private scratch, checks the frozen point count, point IDs, payloads and vectors against the frozen logical SHA-256, and sends every query to that client. Qdrant closes before the scratch copy is removed. The frozen baseline, production code and external bundle are read-only.

ONNX uses four intra-op threads. Each run has one excluded warmup. The reference is the recorded locked run on the same candidate IDs. These are separate serial runs, so differences in untargeted stages can reflect run conditions.

## Five-query advance gate

Exact pre/post/final/Context matches were 5, 5, 5, 5 out of 5. Recall non-regression passed = True. Mean total reduction was 24.020854%. Advanced = True.

Five-query worker startup was 25003.456 ms, including 4389.087 ms for Qdrant copy/open/verification.

## Latency

Worker startup for the reported run was 24760.762 ms. Qdrant startup within that was 5081.069 ms. Warmup was 30810.370 ms. Baseline startup was unrecorded.

Figures per cell are before → after in ms (percent reduction). Component rows overlap their parent stages.

| Stage | Mean | p50 | p95 |
|---|---:|---:|---:|
| `t_embedding_ms` | 27.844 → 86.486 (-210.611%) | 26.618 → 45.345 (-70.355%) | 37.289 → 305.462 (-719.173%) |
| `t_dense_ms` | 5676.619 → 0.994 (99.982%) | 5383.541 → 0.882 (99.984%) | 7315.444 → 1.535 (99.979%) |
| `t_preprocess_ms` | 0.175 → 0.247 (-41.411%) | 0.169 → 0.209 (-23.833%) | 0.269 → 0.501 (-85.893%) |
| `t_sparse_ms` | 351.104 → 640.212 (-82.343%) | 330.755 → 594.815 (-79.836%) | 433.598 → 1020.424 (-135.338%) |
| `t_hybrid_fusion_ms` | 0.724 → 1.010 (-39.465%) | 0.693 → 0.913 (-31.845%) | 0.856 → 1.650 (-92.711%) |
| `t_rerank_ms` | 12190.066 → 22663.994 (-85.922%) | 11215.849 → 20993.824 (-87.180%) | 17604.646 → 34598.397 (-96.530%) |
| `t_char_ms` | 602.188 → 917.242 (-52.318%) | 570.172 → 823.075 (-44.356%) | 803.366 → 1383.111 (-72.164%) |
| `t_char_fusion_ms` | 1.655 → 2.571 (-55.371%) | 1.452 → 1.942 (-33.738%) | 2.339 → 6.337 (-170.962%) |
| `t_context_build_ms` | 0.115 → 0.244 (-111.764%) | 0.106 → 0.130 (-21.696%) | 0.157 → 0.426 (-171.314%) |
| `t_retrieval_ms` | 6632.289 → 1562.028 (76.448%) | 6295.346 → 1431.051 (77.268%) | 8437.873 → 2164.036 (74.353%) |
| `t_total_ms` | 20131.495 → 26603.618 (-32.149%) | 18836.515 → 24661.378 (-30.923%) | 28584.870 → 39681.714 (-38.821%) |
| `t_unaccounted_ms` | 1281.006 → 2290.619 (-78.814%) | 1202.102 → 1998.761 (-66.272%) | 1683.957 → 3496.493 (-107.635%) |
| `t_e5_encode_ms` | — → 86.116 | — → 44.944 | — → 304.979 |
| `t_qdrant_search_ms` | — → 251.878 | — → 227.319 | — → 416.318 |

## Recall and ranking parity

Recall non-regression passed = True. Exact Top-10 and Context match counts were {"pre_rerank": 100, "post_rerank": 100, "final": 100, "context_sha256": 100} out of 100.

| Ranking | K | Recall before → after | MRR before → after |
|---|---:|---:|---:|
| pre_rerank | 1 | 0.305000 → 0.305000 | 0.480000 → 0.480000 |
| pre_rerank | 3 | 0.441667 → 0.441667 | 0.530000 → 0.530000 |
| pre_rerank | 5 | 0.516667 → 0.516667 | 0.548000 → 0.548000 |
| pre_rerank | 10 | 0.660333 → 0.660333 | 0.568437 → 0.568437 |
| post_rerank | 1 | 0.345000 → 0.345000 | 0.520000 → 0.520000 |
| post_rerank | 3 | 0.506667 → 0.506667 | 0.595000 → 0.595000 |
| post_rerank | 5 | 0.593667 → 0.593667 | 0.617500 → 0.617500 |
| post_rerank | 10 | 0.689000 → 0.689000 | 0.631071 → 0.631071 |
| final | 1 | 0.328333 → 0.328333 | 0.510000 → 0.510000 |
| final | 3 | 0.533333 → 0.533333 | 0.596667 → 0.596667 |
| final | 5 | 0.645333 → 0.645333 | 0.626667 → 0.626667 |
| final | 10 | 0.729000 → 0.729000 | 0.632984 → 0.632984 |

## Reproduction

```sh
python3 -B benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py --n 5 --out-dir /tmp/spec02b_repro_n5
python3 -B benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py --n 100 --n5-summary /tmp/spec02b_repro_n5/exp_summary.json --out-dir /tmp/spec02b_repro_n100
```
