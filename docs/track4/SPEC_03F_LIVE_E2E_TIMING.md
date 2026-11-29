# SPEC-03F — Live timing verification for the frozen rule

The requested base SHA was `c4be0bc2bf498ee904c114ca6060bbe54eb40d1c`. The measured checkout was `d8bbcd4735d94d1150cea40137a8b864f7f8bc0b`, which adds the NB24/C017 audit to that base.

The first 15 locked Development queries were used, matching the SPEC-02C ordering. A and B ran in separate persistent workers, one at a time, with a first-query warmup per arm excluded. Both reused a verified Qdrant snapshot and scored the same 100 ONNX pairs with four intra-op threads. B applies the frozen rule inside the engine before Context assembly. Times cover retrieval through Context. LLM generation is outside this run.

Each cell gives mean / p50 / p95. Deltas and percentages are computed per pair before aggregation. Final fusion is a component of the existing stage timing.

| Stage | A ms | B ms | B − A paired ms | B − A paired % |
|---|---:|---:|---:|---:|
| t_total_ms | 16972.431 / 17397.494 / 19316.037 | 18866.964 / 17411.194 / 26115.689 | 1894.533 / 12.625 / 12741.780 | 15.032 / 0.079 / 103.946 |
| t_retrieval_ms | 1082.639 / 1104.538 / 1290.724 | 1102.491 / 1139.010 / 1255.292 | 19.852 / 52.428 / 128.089 | 2.487 / 4.545 / 13.668 |
| t_rerank_ms | 14239.015 / 14896.455 / 16764.605 | 16099.414 / 14554.314 / 23601.223 | 1860.399 / -115.837 / 12699.362 | 18.605 / -0.800 / 127.176 |
| t_char_ms | 657.208 / 666.022 / 831.560 | 654.008 / 658.558 / 811.169 | -3.200 / 21.751 / 101.198 | 0.901 / 3.266 / 19.084 |
| t_final_fusion_ms | 1.381 / 1.470 / 1.717 | 1.312 / 1.220 / 1.964 | -0.069 / -0.125 / 0.404 | -5.878 / -10.912 / 24.577 |

B was faster in 7/15 total-latency pairs.

| Arm | Final Recall@10 | MRR@10 | Top10 exact | Context hash exact | Peak RSS MB | Startup ms | Warmup ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0.800000 | 0.705556 | 15/15 | 15/15 | 1597.526 | 29646.877 | 16980.029 |
| B | 0.877778 | 0.731111 | 15/15 | 15/15 | 1627.472 | 21220.644 | 15498.737 |

Peak RSS change was +29.946 MB.
Arm A parity uses the frozen V4 output. Arm B parity uses the exact offline SPEC-03E Top10 and its reconstructed Context hash from pinned chunks. Peak RSS is the worker lifetime high-water mark. The 15-query timing subset is part of the Development selection cohort. SPEC-03E remains the disjoint quality validation.

Verify from disk with `python3 -B benchmarks/track4_recall/run_spec03f_live_timing.py --check`.
