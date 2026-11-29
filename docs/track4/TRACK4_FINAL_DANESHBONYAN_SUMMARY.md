# Track 4 closure and Danesh-Bonyan technical dossier

Track 4 benchmark work is closed. Production integration remains with Codex-1. The benchmark scope runs from question retrieval through Context assembly. It supplies evidence coverage and timing results but does not establish answer accuracy, faithfulness, or citation sufficiency.

The requested starting point was `a6275c8c9880e2ed6d12a98b9442f577c6ec1337`. Closure used `c143cf6c7125410f4e0fdaa9866b35b6f78dc179`, its SPEC-03G successor. No earlier evidence was edited.

## Maturity and integration handoff

| Tier | Scope | Validated evidence | Next gate |
|---|---|---|---|
| `DEPLOYED_IN_V0.2` | Worker-owned Qdrant snapshot reuse | Reported v0.2 production status from the SPEC-03H handoff. SPEC-02C measured 24.395% mean and 26.962% median paired total reduction, with 15/15 exact Top-10 and Context parity and zero Recall delta. | Codex-1 records the deployment receipt and verifies the rollout pin and rollback path. |
| `ADOPT_FOR_CANDIDATE_TRACK` | SPEC-03E quota/character 0.80/0.20 and ONNX promotion depth 10 | N=100 selection, disjoint N=299, N=399 rollup, live N=15 replay parity | Run live target-environment parity, Recall, MRR, latency and security checks before promotion. |
| `DIAGNOSTIC_ONLY` | SPEC-03G G1 same-Locator and adjacent-chunk replacement at rank 10 | N=100 replay. G1 raised Recall but failed the MRR and inherited healthy-query gate. | A revised rule must pass N=100, then disjoint N=299 and live timing before promotion. |

The engine repository records the SPEC-02C production-track decision and the earlier queued rollout. The v0.2 deployment status comes from the handoff. This closure did not inspect the application repository or a deployment receipt.

## Priority 2 performance evidence

- SPEC-01 and SPEC-01B established a frozen N=100 gate and N=399 snapshot. N=100 mean/p50/p95 total were **20131.495 / 18836.515 / 28584.870 ms**. Stop-at-399 preserved the original records and froze the first 100 in that order.
- SPEC-02A selected four intra-op threads from the 2/4/8 sweep. SPEC-02B preserved exact quality on N=100. Its separately timed end-to-end run was slower than the historical comparison, so SPEC-02C used interleaved AB/BA to isolate the snapshot change.
- SPEC-02C had 15/15 paired wins. Dense mean fell by 9517.603 ms with +84.304 MB peak RSS.
- SPEC-02D kept batch 4. Batch 2 had 0/5 final Top-10 and Context matches and -1.006% paired median rerank speedup.
- SPEC-02E attributed 98.316% of rerank to ONNX inference. SPEC-02F found that DynamicQuantizeMatMul plus MatMulIntegerToFloat took 72.046% of profiled inference. Keep batch 4, four intra-op threads, 100 pairs, original pair order, dynamic padding and the 512-token cap. The profiling run measures operator execution under instrumentation.

## Priority 4 retrieval and evidence

- SPEC-03A found a pre-rerank miss on 40/41 N=100 and 177/187 N=399 final-miss queries. This is query co-occurrence. SPEC-03D used full traces to locate the missing pairs.
- SPEC-03A’s wider scan found 126 «واریس» occurrences across 115 files. The indexed corpus in SPEC-03B had one «واریس» occurrence in one chunk, and 75 «واریز» occurrences in 55 chunks. Neither term appears in N=100. The typo-bearing gold chunk was retrieved, so the orthography arm yielded no causal lift.
- SPEC-03B depth-150 fusion improved pre/post Recall@10 but lowered Final Recall@10 from 0.729000 to 0.727333. SPEC-03C screened 12 tail policies and returned `HOLD_BASELINE`.
- SPEC-03D recaptured baseline ordered Top-10s and Context on 100/100 queries. Of 75 pre-rerank misses, 40 were already at Hybrid ranks 11–100, 5 were lost in fusion, and 30 were outside both Top100s. The last group included 12 weak same-Locator support cases (40%) and 5 boundary cases. Of final misses inside ONNX100, 17 were at ranks 6–20, 7 at 21–50 and 4 at 51–100.
- The NB22/NB12 audit distinguishes NB22E-v4 research from NB23 C018 and the private executable V4. Golden v2 has 3,813 questions and 3,924 locators. C056 provenance and the committed rank exports bind 2,664 Development and 1,149 Test questions. The N=100 and N=399 records are Development. N=299 excludes the N=100 selection prefix.

### SPEC-03E frozen-rule validation

| Development cohort | Baseline Final Recall@10 | Frozen rule | Δ Recall | Baseline MRR@10 | Frozen rule MRR@10 | Δ MRR |
|---|---:|---:|---:|---:|---:|---:|
| N=100 | 0.729000 | 0.735667 | +0.006667 | 0.632984 | 0.633123 | +0.000139 |
| N=299 | 0.674176 | 0.675569 | +0.001394 | 0.697193 | 0.696218 | -0.000975 |
| N=399 | 0.687916 | 0.690631 | +0.002715 | 0.681101 | 0.680404 | -0.000696 |

Recall@1, @3 and @5 held or improved on the disjoint remainder. MRR@10 declined slightly on N=299 and N=399. The adoption decision applies to the candidate track under the frozen Recall gate.

### SPEC-03F live verification

| Arm | Total mean / p50 / p95 ms | Final fusion mean ms | Peak RSS MB | Final Recall@10 | MRR@10 | Exact Top-10 / Context |
|---|---:|---:|---:|---:|---:|---|
| A | 16972.431 / 17397.494 / 19316.037 | 1.381 | 1597.526 | 0.800000 | 0.705556 | 15/15 / 15/15 |
| B | 18866.964 / 17411.194 / 26115.689 | 1.312 | 1627.472 | 0.877778 | 0.731111 | 15/15 / 15/15 |

Paired mean and median total deltas were **+1894.533 ms** and **+12.625 ms**. B won 7/15 pairs. A matched frozen V4; B matched the SPEC-03E replay. In this run mean rerank was higher while final fusion was slightly lower. The comparison establishes live parity and does not attribute host variation to fusion. The N=15 timing subset belongs to the N=100 selection cohort.

### SPEC-03G and NB24 limits

| Cohort | V4 Recall / MRR | SPEC-03E Recall / MRR | Best stacked G1 Recall / MRR |
|---|---:|---:|---:|
| full (100) | 0.729000 / 0.632984 | 0.735667 / 0.633123 | 0.742333 / 0.632123 |
| targeted (21) | 0.269841 / 0.416667 | 0.269841 / 0.420635 | 0.293651 / 0.420635 |
| healthy (59) | 1.000000 / 0.743005 | 0.991525 / 0.740981 | 0.991525 / 0.740981 |

G1 recovered 1/30 target pairs. On 59 V4-perfect questions it caused zero new drops relative to SPEC-03E and did not repair the one inherited loss. Full N=100 MRR fell by 0.001000 relative to SPEC-03E. G2 recovered zero target pairs, and neither arm advanced. No N=299, N=399 or live G1 experiment was run.

NB24/C017 checkpoints bound 500 exact pairs across five cases. There were 382 nonblank agreements, 17 conflicts and 101 unresolved pairs. N=100 shared no cases. N=399 shared one case with 100 checkpoint pairs and one exact qrels pair rated SUFFICIENT by both reviewers. The 21 SPEC-03D cases / 30 pairs had no checkpoint overlap. The full blind ZIP and a final adjudication receipt were unavailable. Reviewer labels belong in an independent evidence-sufficiency audit. Frozen qrels remain unchanged.

## Codex-1 technical checklist

- [ ] Bind integration PR to Track 2 interleaved evidence `9d0c4471ed8dbcf15624d1402d9d601c01cb5b6d`, SPEC-03E validation `c4be0bc2bf498ee904c114ca6060bbe54eb40d1c`, and live SPEC-03F verification `a6275c8c9880e2ed6d12a98b9442f577c6ec1337`. Record the exact SPEC-03E rule lock SHA-256 `417010dfc3282a5aa2c0ea5d7a145218ea0c605d027497bd926383a63c914c5e` and target v0.2 rollout receipt.
- [ ] Keep one verified, immutable Qdrant snapshot per worker. Verify point count, point IDs, vectors and payload digest at startup. Close the client before deleting worker scratch. Preserve the frozen E5/ONNX identities and CPU settings. Keep the 100 candidate and pair budget and original candidate order.
- [ ] Apply final RRF k=10 with quota weight 0.80 and character weight 0.20. Promote at most one omitted ONNX Top-10 result to final rank 10 if it ranks ahead of the tail in both ONNX and quota order. Preserve the frozen rule’s ordering and tie behavior.
- [ ] Require exact live ordered Top-10 and Context hash parity against the SPEC-03E replay, and verify baseline output parity under the rollback route. Recheck the frozen N=100 and disjoint N=299 Recall cutoffs. Record MRR separately, including the disjoint drop. Preserve the held-out Test split.
- [ ] Measure paired AB/BA latency on target hardware, separating startup, warmup and steady latency. Record p50/p95, wins, peak RSS and resource cleanup. Compare with the target service budgets agreed in Control Room before promotion. Retain a switch back to the current v0.2 ranking.
- [ ] Limit changes to the approved app deployment PR. Preserve existing access controls, secret handling, source permissions and private scratch isolation. Verify no staged credentials, review startup/cleanup failure behavior, and record rollback and approval in Control Room. Keep G1 and G2 out of the integration.

## Evidence index

- [Frozen baseline](../benchmarks/BASELINE_RAG_PHASE2.md)
- [Track 2 closure](../benchmarks/TRACK2_SPEED_SUMMARY.md)
- [Qdrant comparison](../benchmarks/SPEED_EXP_01_QDRANT_REUSE.md)
- [SPEC-03A](SPEC_03A_ERROR_ANALYSIS.md)
- [SPEC-03B](SPEC_03B_RECALL_IMPROVEMENT.md)
- [NB22/NB12](NB22_V4_AND_NB12_GOLDEN_AUDIT.md)
- [SPEC-03C](SPEC_03C_FINAL_FUSION_VALIDATION.md)
- [SPEC-03D](SPEC_03D_COVERAGE_AND_RANK_AUDIT.md)
- [SPEC-03E](SPEC_03E_N299_VALIDATION.md)
- [SPEC-03F](SPEC_03F_LIVE_E2E_TIMING.md)
- [SPEC-03G](SPEC_03G_COVERAGE_AND_SAME_LOCATOR_EVAL.md)
- [NB24/C017](NB24_C017_OVERLAP_CHECK.md)
- [Machine-readable dossier](../../benchmarks/track4_recall/track4_final_summary.json)
