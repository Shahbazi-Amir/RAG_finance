# SPEC-03C — Bounded final promotion

**HOLD_BASELINE**

This is deterministic final-stage replay. N=100 uses the archived SPEC-02B run with worker-owned Qdrant reuse. Any remainder validation uses the frozen V4 snapshot. No retrieval settings, Hybrid100 membership, ONNX scores, or candidate count changed. Both references already scored 100 pairs per query. No new inference was performed.

Policies promote at most one candidate from the first 1, 3, or 5 ONNX results if absent from the frozen final Top10. The candidate is inserted at position 8 or 10 and the old tail is dropped. Policies optionally require agreement with Hybrid Top10. All preserve the first five final ranks. Selection used strictly higher Recall@10, then MRR@10, with a deterministic grid order for ties.

The frozen selection SHA-256 is `06942a3828f6a3bae845726235dcfe6dfc8afb24f863e36fffc073e9e3106463`.

| ONNX depth | Insert at | Require Hybrid Top10 | N=100 Recall@10 | N=100 MRR@10 | Promotions |
|---:|---:|---|---:|---:|---:|
| 1 | 8 | True | 0.729000 | 0.632984 | 0 |
| 1 | 8 | False | 0.729000 | 0.632984 | 0 |
| 1 | 10 | True | 0.729000 | 0.632984 | 0 |
| 1 | 10 | False | 0.729000 | 0.632984 | 0 |
| 3 | 8 | True | 0.729000 | 0.632984 | 0 |
| 3 | 8 | False | 0.729000 | 0.632984 | 4 |
| 3 | 10 | True | 0.729000 | 0.632984 | 0 |
| 3 | 10 | False | 0.729000 | 0.632984 | 4 |
| 5 | 8 | True | 0.729000 | 0.632984 | 0 |
| 5 | 8 | False | 0.724000 | 0.632984 | 23 |
| 5 | 10 | True | 0.729000 | 0.632984 | 0 |
| 5 | 10 | False | 0.724000 | 0.632984 | 23 |

No bounded candidate passed the N=100 gate. The candidate row below is the best screened policy `[3, 8, False]` and is shown for diagnosis.

The N=100 selection was persisted before any N=299 candidate evaluation. Adoption also requires no final Recall@10 drop on the disjoint remainder or rollup.

| Cohort | Arm | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |
|---|---|---:|---:|---:|---:|---:|---:|
| N=100 | baseline | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 |
| N=100 | candidate | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 |

## Timing and scope

Baseline totals are measured archive values. The replay micro-benchmark alternates baseline and candidate promotion plus Context assembly 15 times per query and records the median of the paired differences. Adding that difference to the archived total produces a projection. Candidate end-to-end wall time was not measured. N=399 totals use the original snapshot timing for all 399 rows.

| Cohort | Changed Top10s | Archived total mean ms | Mean replay delta ms | Projected mean ms |
|---|---:|---:|---:|---:|
| N=100 | 4 | 26603.618 | +0.000819 | 26603.619 |

N=299 and N=399 candidate evaluation was skipped because N=100 did not produce a winner. N=299 baseline macro means are derived from the committed N=399 and N=100 summary means.

| Baseline cohort | Recall@10 | MRR@10 |
|---|---:|---:|
| N=299 | 0.674176 | 0.697193 |
| N=399 | 0.687916 | 0.681101 |

The early ONNX ranks left very few eligible replacements. The next ranking experiment should capture full Hybrid100, ONNX100 and character ranks and test evidence-aware promotion below ONNX rank 5 with a blind validation remainder. The 30 misses outside both channel Top100s require a separate coverage arm.

The archived cohorts are Development data. The disjoint N=299 checks transfer beyond the tuning prefix. It is not the held-out C056 Test split.

Reproduce with `python3 -B benchmarks/track4_recall/run_spec03c.py --out-dir /tmp/spec03c-repro`. Use `--check` on the committed artifacts to rederive the report.
