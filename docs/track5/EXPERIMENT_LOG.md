# Track 5 experiment registry

Branch `feat/track5-structural-recall-85`. Frozen V4 and Golden v2 are the control. N=100 contains 181 relevant query–chunk pairs across 100 questions and 3,488 chunks. Coverage is macro recall over the pool. Healthy means Frozen V4 Final Recall@10 = 1 (59 queries); pool preservation means all relevant chunks are in the pool. Percentages below are rounded to four decimal places. Overall engine verdict remains **HOLD_BASELINE**.

## E1 — FAIL (coverage screen)

Full local BGE-M3 N=100 encoding completed (3,488/3,488 chunks, 100/100 questions). Coverage: E5 78.0000%, BM25 79.3000%, BGE-M3 81.0000%, BGE+BM25 RRF 84.3333%, Frozen Hybrid100 84.5000%, 80/20 sidecar 85.1667% (59/59 preserved), three-channel union 89.6667%. Sidecar missed the 89% gate. Local encoding took 5,902.612 s for chunks and 8.137 s for queries. Historical cache compatibility failed. C055 N=26 diagnostic sidecar 91.6667%, BGE+BM25 RRF 90.3846%, Frozen Hybrid100 93.5897%; the diagnostic failed its screen. Receipts: `tmp/track5-bge-m3-n100/summary.json`, `tmp/track5-bge-m3-c055-final/summary.json`, `tmp/track5-bge-m3-untrusted-cache-diagnostic/summary.json`.

## E1.5 — PASS (150-budget coverage); HOLD for engine

Read-only diagnostic, 2026-12-20. Saved depths E5 150, BM25 150 (gold-only ranks through 1,880), BGE-M3 100. At depth 100 all-channel union 89.6667%; available-depth lower bounds at 150 and 500 were 91.0000% and 93.0000%. E5/BM25 union at 150 was 89.0000%; BM25 alone at 150/200/500 was 82.3000%/83.5000%/88.3333%. Other unsaved depths are UNKNOWN.

| Fixed budget | Coverage | Healthy |
|---|---:|---:|
| Frozen V4 100 | 84.5000% | 59/59 |
| E1 sidecar 100 | 85.1667% | 59/59 |
| Best tested three-channel RRF 100 | 87.1667% | 59/59 |
| BGE sidecar 150 | 88.6667% | 59/59 |
| Tuned RRF 150 (0.30/0.20/0.50; k=60) | 89.1667% | 59/59 |

Sidecar's 32 missed pairs, by first observed rank: ≤100: 7; 101–150: 2; 151–200: 1; 201–500: 3; >500: 9; UNKNOWN: 10. Historical training pool `tmp/golden-research-pool-v1/pairs.jsonl` has 2,659 unique pairs across 118 queries and 1,308 binary candidates across 100 queries (214 positive, 1,094 negative); `training_approved=false`. Prior read-only session results, with E2 clean replay confirming the tuned150 coverage. Defer fine-tuning pending E2.

## E2 — FAIL (final quality); HOLD_BASELINE

Clean N=100 Frozen V4 MiniLM/Quota/Character replay, 400/400 evaluations. Pool coverage and final recall are separate metrics. Frozen reference: coverage 84.5000%, final Recall@10 72.9000%, MRR@10 63.3000%, 59/59 healthy.

| Arm | Coverage | Final R@10 | MRR@10 | Final healthy | Healthy/all regressions | MiniLM/final pool misses | Median/mean ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Equal100 | 85.3333% | 72.2333% | 63.1000% | 56/59 | 3/4 | 35/32 | 12659.48/13573.68 |
| Equal150 | 88.1667% | 72.2333% | 63.0167% | 56/59 | 3/4 | 42/36 | 19144.64/20583.73 |
| Tuned100 | 82.5000% | 69.7333% | 62.5000% | 52/59 | 7/9 | 35/29 | 12823.80/13619.65 |
| Tuned150 | 89.1667% | 70.9000% | 62.9762% | 54/59 | 5/7 | 43/40 | 18925.99/20608.58 |

Receipts: `tmp/track5-e2-clean-n100/{config.json,pools.json,observations.jsonl,summary.json}`. Two alias-expanded BM25 queries cleaned. No advance to N=299.

## E3.1 — PASS (diagnostic); FAIL (MiniLM quality)

Read-only decomposition of saved raw ranks. Per-pair logits were not persisted. Frozen / Tuned150 raw MiniLM Recall@10 68.9000% / 68.4000%; final 72.9000% / 70.9000%. Raw gold misses 34 / 43; recovered by post-processing 11 / 11; still missing 23 / 32; displaced by post-processing 5 / 8; final pool misses 28 / 40. Tuned150 healthy regressions: 2 raw ranking, 3 post-processing. Previous BGE reranker N=27: 70.37% → 74.69%, 1 healthy regression, 278.6 s/query. Previous Qwen3-30B-A3B N=15: MRR 80.89% → 74.29%, 10.59 s/query. Prior read-only session results and saved E2 observations / V4 trace.

## E3.2 — HOLD (gateway DNS; funnel shortfall)

Saved tuned150 pure RRF / tuned MiniLM / frozen MiniLM macro coverage by depth:

| K | Pure RRF | Tuned MiniLM | Frozen MiniLM |
|---:|---:|---:|---:|
| 10 | 66.0667% | 68.4000% | 68.9000% |
| 20 | 73.8000% | 75.9333% | 79.2667% |
| 30 | 77.3000% | 81.9333% | 80.2667% |
| 40 | 78.8000% | 82.4333% | 80.6000% |
| 50 | 80.5000% | 82.7667% | 83.1333% |
| 60 | 81.5000% | 85.3000% | 83.8333% |

No pure-RRF depth met the original 86.5% target. Original K=50 pilot selected 10 healthy and 10 rescue queries. Frozen pilot R@10 64.5000%, healthy 100%, rescue 29%, MRR 60.9167%, 10/10 healthy. 0/20 completed, 0 successful API calls (`BLOCKED_GATEWAY_DNS`). Receipt `tmp/track5_e32/blocked_summary.json`.

## E3.2b — FAIL (88% coverage gate); HOLD pilot

Zero-inference search on the E2 equal150 saved pool and E1.5 channel ranks. RRF weights 1/3 each, rank constant 60. Round-robin takes the next unique chunk in E5/BM25/BGE-M3 order. Anchored interleaving reconstructs the full Frozen V4 final 75/25 quota/character ranking from saved ranks (verified Top-10 parity for all 100), takes Top-30, then BGE-M3/E5/BM25. Two cleaned BM25 queries use verified clean saved Top-100; neither interleaving consumes an unknown tail through K=120.

| K | Equal RRF coverage / healthy | Round-robin coverage / healthy | V4-anchored coverage / healthy |
|---:|---:|---:|---:|
| 60 | 82.5000% / 58 | 82.8333% / 58 | 85.8333% / 59 |
| 80 | 84.1667% / 58 | 83.6667% / 58 | 86.6667% / 59 |
| 100 | 85.3333% / 59 | 87.6667% / 59 | 86.6667% / 59 |
| 120 | 86.6667% / 59 | 87.6667% / 59 | 87.6667% / 59 |

No eligible configuration. Best exploratory candidate is round-robin K=100 (87.66666666666667%, 59/59), 0.333333 percentage points below gate. Runner `benchmarks/track5_structural/run_e32b_pilot.py` retains the exact original 20-query cohort. The default run is gated; explicit `--allow-below-gate` permits an exploratory pilot only. Two concurrent 50-chunk batches select 12 IDs each; final 24 candidates select 10. Temperature zero, strict JSON ID array, one invalid-output retry per stage, 50/50 safety RRF with Frozen V4 (k=10). Outputs are under ignored `tmp/track5_e32b/`. No external calls performed in E3.2b.
