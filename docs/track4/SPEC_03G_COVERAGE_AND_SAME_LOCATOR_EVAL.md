# SPEC-03G — Coverage and same-Locator diagnostic

**DIAGNOSTIC_ONLY_KEEP_SPEC03E**

Measured HEAD was a6275c8. The stated d8bbcd4 base was its parent, and the intervening SPEC-03F commit contains a timing harness and results. The frozen trace, qrels and SPEC-03E rule were reused unchanged.

G1 proposes same-Locator siblings of the first three final results, optionally adding same-source and same-region adjacent chunks at distance one. G2 uses the top 40 or 80 character-ranked chunks outside both original channel Top100s. Queries use normalized lexical overlap and three fixed reviewed alias groups. A candidate must beat the existing tail by weighted term overlap and character rank, have positive lexical overlap, and add at most 128 indexed chunk tokens. It replaces at most one tail slot. The first nine ranks and the upstream 100 ONNX pairs are preserved.

Pre-rerank and post-rerank metrics are shared across all arms because these arms modify the final tail only. Indexed token estimates exclude prompt formatting. Context character counts cover complete rendered Context. Replay timing measures selection and Context assembly increment in alternating order with an already loaded lexical index. Live end-to-end and fresh candidate ONNX scores were not measured.

## N=100

### full (100 queries)

| Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 | Target pairs | Perfect queries | Mean Δ indexed tokens | Mean Δ Context chars | Mean replay Δ ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pre_rerank | 0.305000 | 0.441667 | 0.516667 | 0.660333 | 0.568437 | 0.800000 | — | — | — | — | — |
| post_rerank | 0.345000 | 0.506667 | 0.593667 | 0.689000 | 0.631071 | 0.870000 | — | — | — | — | — |
| SPEC03E | 0.328333 | 0.548333 | 0.648667 | 0.735667 | 0.633123 | 0.890000 | 0 | 59 | +0.000 | +0.000 | — |
| SPEC03E+G1_adjacent | 0.328333 | 0.548333 | 0.648667 | 0.742333 | 0.632123 | 0.880000 | 1 | 61 | -4.210 | -20.640 | +0.202195 |
| SPEC03E+G1_locator | 0.328333 | 0.548333 | 0.648667 | 0.742333 | 0.632123 | 0.880000 | 1 | 61 | -4.210 | -20.640 | +0.180561 |
| SPEC03E+G2_character40 | 0.328333 | 0.548333 | 0.648667 | 0.732333 | 0.633123 | 0.890000 | 0 | 59 | -2.280 | +10.800 | +0.130177 |
| SPEC03E+G2_character80 | 0.328333 | 0.548333 | 0.648667 | 0.732333 | 0.633123 | 0.890000 | 0 | 59 | -1.630 | +17.190 | +0.206485 |
| V4 | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 | 0 | 59 | +0.000 | +0.000 | — |
| V4+G1_adjacent | 0.328333 | 0.533333 | 0.645333 | 0.732333 | 0.632984 | 0.880000 | 0 | 59 | -0.460 | -12.650 | +0.203392 |
| V4+G1_locator | 0.328333 | 0.533333 | 0.645333 | 0.732333 | 0.632984 | 0.880000 | 0 | 59 | -0.460 | -12.650 | +0.192288 |
| V4+G2_character40 | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 | 0 | 59 | -0.390 | +0.840 | +0.126547 |
| V4+G2_character80 | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 | 0 | 59 | +0.000 | +3.000 | +0.191471 |

### targeted (21 queries)

| Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 | Target pairs | Perfect queries | Mean Δ indexed tokens | Mean Δ Context chars | Mean replay Δ ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pre_rerank | 0.119048 | 0.142857 | 0.166667 | 0.214286 | 0.356481 | 0.523810 | — | — | — | — | — |
| post_rerank | 0.103175 | 0.253968 | 0.269841 | 0.285714 | 0.405215 | 0.666667 | — | — | — | — | — |
| SPEC03E | 0.119048 | 0.222222 | 0.253968 | 0.269841 | 0.420635 | 0.619048 | 0 | 0 | +0.000 | +0.000 | — |
| SPEC03E+G1_adjacent | 0.119048 | 0.222222 | 0.253968 | 0.293651 | 0.420635 | 0.619048 | 1 | 1 | -4.857 | -19.619 | +0.181120 |
| SPEC03E+G1_locator | 0.119048 | 0.222222 | 0.253968 | 0.293651 | 0.420635 | 0.619048 | 1 | 1 | -4.857 | -19.619 | +0.163986 |
| SPEC03E+G2_character40 | 0.119048 | 0.222222 | 0.253968 | 0.269841 | 0.420635 | 0.619048 | 0 | 0 | -1.714 | +14.381 | +0.138459 |
| SPEC03E+G2_character80 | 0.119048 | 0.222222 | 0.253968 | 0.269841 | 0.420635 | 0.619048 | 0 | 0 | -1.190 | +23.286 | +0.226333 |
| V4 | 0.119048 | 0.198413 | 0.253968 | 0.269841 | 0.416667 | 0.619048 | 0 | 0 | +0.000 | +0.000 | — |
| V4+G1_adjacent | 0.119048 | 0.198413 | 0.253968 | 0.269841 | 0.416667 | 0.619048 | 0 | 0 | -1.381 | +6.762 | +0.170821 |
| V4+G1_locator | 0.119048 | 0.198413 | 0.253968 | 0.269841 | 0.416667 | 0.619048 | 0 | 0 | -1.381 | +6.762 | +0.156911 |
| V4+G2_character40 | 0.119048 | 0.198413 | 0.253968 | 0.269841 | 0.416667 | 0.619048 | 0 | 0 | -1.476 | +6.810 | +0.121281 |
| V4+G2_character80 | 0.119048 | 0.198413 | 0.253968 | 0.269841 | 0.416667 | 0.619048 | 0 | 0 | -0.048 | +6.762 | +0.183203 |

### healthy (59 queries)

| Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 | Target pairs | Perfect queries | Mean Δ indexed tokens | Mean Δ Context chars | Mean replay Δ ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pre_rerank | 0.420904 | 0.627119 | 0.737288 | 0.915254 | 0.679157 | 0.932203 | — | — | — | — | — |
| post_rerank | 0.488701 | 0.694915 | 0.813559 | 0.906780 | 0.745803 | 0.966102 | — | — | — | — | — |
| SPEC03E | 0.454802 | 0.762712 | 0.898305 | 0.991525 | 0.740981 | 1.000000 | 0 | 58 | +0.000 | +0.000 | — |
| SPEC03E+G1_adjacent | 0.454802 | 0.762712 | 0.898305 | 0.991525 | 0.740981 | 1.000000 | 0 | 58 | -5.271 | -22.373 | +0.210806 |
| SPEC03E+G1_locator | 0.454802 | 0.762712 | 0.898305 | 0.991525 | 0.740981 | 1.000000 | 0 | 58 | -5.271 | -22.373 | +0.187148 |
| SPEC03E+G2_character40 | 0.454802 | 0.762712 | 0.898305 | 0.991525 | 0.740981 | 1.000000 | 0 | 58 | -1.949 | +11.068 | +0.131460 |
| SPEC03E+G2_character80 | 0.454802 | 0.762712 | 0.898305 | 0.991525 | 0.740981 | 1.000000 | 0 | 58 | -0.814 | +18.729 | +0.213568 |
| V4 | 0.454802 | 0.745763 | 0.898305 | 1.000000 | 0.743005 | 1.000000 | 0 | 59 | +0.000 | +0.000 | — |
| V4+G1_adjacent | 0.454802 | 0.745763 | 0.898305 | 1.000000 | 0.743005 | 1.000000 | 0 | 59 | -2.847 | -25.949 | +0.213164 |
| V4+G1_locator | 0.454802 | 0.745763 | 0.898305 | 1.000000 | 0.743005 | 1.000000 | 0 | 59 | -2.847 | -25.949 | +0.204727 |
| V4+G2_character40 | 0.454802 | 0.745763 | 0.898305 | 1.000000 | 0.743005 | 1.000000 | 0 | 59 | -0.763 | -3.136 | +0.132321 |
| V4+G2_character80 | 0.454802 | 0.745763 | 0.898305 | 1.000000 | 0.743005 | 1.000000 | 0 | 59 | -1.881 | -5.102 | +0.201170 |

The best stacked diagnostic changed full-cohort Final Recall@10 by +0.006667 and MRR@10 by -0.001000. On V4-perfect queries it caused 0 new Recall@10 drops and 0 new MRR@10 drops versus SPEC-03E. SPEC-03E retained 58 of 59 V4-perfect queries, and the expansion did not repair that inherited loss.

The N=100 gate requires a strict Final Recall@10 improvement over SPEC-03E, no global MRR@10 drop versus either parent, and perfect Recall@10 for every baseline-perfect question. Any winner is frozen before opening the N=299 trace. Disjoint validation requires no Recall@10 or MRR@10 drop versus SPEC-03E and perfect Recall@10 on baseline-perfect N=299 queries.

Best stacked diagnostic was `SPEC03E+G1_adjacent`. No arm passed N=100. Candidate validation on N=299 and N=399 was skipped.

The 30 targeted hits count exact frozen query–chunk pairs. They measure coverage under the existing labels. Evidence sufficiency remains separate.

Recompute the saved metrics and report with `python3 -B benchmarks/track4_recall/run_spec03g_coverage.py --check`.
