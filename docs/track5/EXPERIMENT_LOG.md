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

### E3.2b DeepSeek-V4-Flash pilot — FAIL

20/20 evaluated using exploratory round-robin K=100. Six invalid queries, 20 invalid attempts out of 68 HTTP 200 responses. All 20 invalid attempts consumed the 180 completion-token cap; saved receipts omit content and finish reason on parsing errors, so truncation is strongly indicated and exact formatting/ID errors are unverified. Four healthy queries were invalid, two valid healthy queries had incomplete recall (0 and 0.5). The original 50/50 safety blend preserved healthy recall but reduced MRR. Exact metrics from `tmp/track5_e32b/DeepSeek-V4-Flash/summary.json`:

```json
{
  "frozen": {
    "healthy": 1.0,
    "healthy_preserved": 10,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "rescue": 0.29
  },
  "raw": {
    "completion_tokens": 265.8,
    "healthy": 0.45,
    "healthy_preserved": 4,
    "invalid": 6,
    "mean_s": 9.486828255144065,
    "median_s": 9.130390417500166,
    "mrr": 0.2115079365079365,
    "overall": 0.3516666666666667,
    "prompt_tokens": 39989.95,
    "rescue": 0.25333333333333335
  },
  "safety": {
    "completion_tokens": 265.8,
    "healthy": 1.0,
    "healthy_preserved": 10,
    "invalid": 6,
    "mean_s": 9.486828255144065,
    "median_s": 9.130390417500166,
    "mrr": 0.5192261904761905,
    "overall": 0.7016666666666667,
    "prompt_tokens": 39989.95,
    "rescue": 0.4033333333333333
  }
}
```

## E3.2c — FAIL (Gemini pilot); HOLD_BASELINE

Same exploratory funnel, cohort, and candidate ordering. Integer indices are local to each call; strict count, uniqueness, membership, and integer checks apply to one JSON array (plain, fenced, or surrounded by prose). Compact 32-character titles, 24-character source locators, 160-character snippets, compact row arrays, and concise system instruction. Completion cap 320; temperature 0; one retry. Estimated 2.70x reduction in serialized prompt bytes. Calibrated against the saved DeepSeek usage, approximately 12.1k prompt tokens for three calls without retries (11.7k–12.9k across the pilot), 14.8k average with the previous retry/failure mix. Measured Gemini usage follows below.

Safety preserves Frozen V4 ranks 1–9 and returns exact V4 if any stage is invalid or retried, if the raw rank-1 pick is already in V4, or if fewer than three V4 top-five chunks occur in the raw top five. Otherwise the new raw rank-1 pick replaces slot 10. A confident promotion can still affect a query whose first relevant chunk is at rank 10. New receipts under `tmp/track5_e32c/` preserve prior E3.2b results. Offline runner preparation made no network calls.

### E3.2c Gemini-2.5-Flash-lite live results — FAIL

20/20 evaluated locally using exploratory round-robin K=100. `tmp/track5_e32c_gemini.log` and `tmp/track5_e32c/Gemini-2.5-Flash-lite/summary.json` agree exactly. Same 20-query cohort and frozen reference as E3.2b. The safety arm returned the exact Frozen V4 rankings for all 20 queries. Exact recorded metrics:

```json
{
  "frozen": {
    "healthy": 1.0,
    "healthy_preserved": 10,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "rescue": 0.29
  },
  "raw": {
    "completion_tokens": 130.2,
    "healthy": 0.4,
    "healthy_preserved": 3,
    "invalid": 1,
    "mean_s": 9.427573185798247,
    "median_s": 6.5467212239746,
    "mrr": 0.3067261904761905,
    "overall": 0.44333333333333336,
    "prompt_tokens": 9736.65,
    "rescue": 0.4866666666666667
  },
  "safety": {
    "completion_tokens": 130.2,
    "healthy": 1.0,
    "healthy_preserved": 10,
    "invalid": 1,
    "mean_s": 9.427573185798247,
    "median_s": 6.5467212239746,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "prompt_tokens": 9736.65,
    "rescue": 0.29
  }
}
```

| Pass gate | Observed | Verdict |
|---|---:|---|
| Invalid ≤1/20 | 1/20 | PASS |
| Mean prompt tokens ≤15,000 | 9,736.65 | PASS |
| Median latency ≤4.0 s | 6.5467212239746 s | FAIL |
| Safety healthy preserved =10/10 | 10/10 | PASS |
| Safety MRR@10 ≥60.0% | 60.91666666666666% | PASS |
| Safety rescue recall ≥49.0% | 29.0% | FAIL |

Overall FAIL (4/6 gates); HOLD_BASELINE. Frozen V4 17/17 hashes and Golden v2 byte digest match the pinned E2 and baseline manifests. No advance to N=299.

### Gateway policy

- Standardize reranker trials on `Gemini-2.5-Flash-lite` via `rag-finance-diag` (`ai-diag.ragfinance.ir`, confirmed from `.env` host); reserve production `rag-finance` and `gateway-x525p` (`local_rag`).
- Avoid spending reranker quota on `GPT-5-Mini` (costly) or `Qwen3-30B-A3B` (costly, prior MRR drop).
- Avoid spending reranker quota on `DeepSeek-V4-Flash` (oversized prompts and truncation).

## E3.2d — FAIL / HOLD_BASELINE (offline forensic replay)

Saved Gemini pilot: 20 queries, 19 valid Raw Top-10 rankings (all unique), one invalid query. Six malformed attempts across 65 calls: one duplicate index, two wrong counts, three invalid indices (including two final-stage failures on the same query). All had finish reason `stop`. Of 15 healthy gold pairs, all 15 were in the 100-candidate pool, 6 reached Raw Top-10, and 9 were missed (6 eliminated by batch selection, 1 dropped by a valid final ranking, 2 lost to an invalid final response). The 10 rescue queries contained 27 gold pairs: Frozen found 8, Gemini found 11, including 7 new pairs and 4 lost Frozen hits. Healthy macro recall fell to 40.00% (3/10 preserved), rescue rose from 29.00% to 48.6667%. Two verified truncated answers: `05f8941e` (assets definition) and `08724e61` (first expense-reduction step, recording expenses); their sole gold chunks were eliminated in the batch round, and the answer text was beyond the 160-character excerpts.

Safety returned all 20 exact Frozen Top-10 rankings: 1 invalid, 4 retried, 10 valid/confident with raw rank 1 already in V4, 5 rejected for insufficient top-five agreement. Latency including retries (median seconds / mean prompt tokens / mean completion tokens): batch 1 = 2.780413 / 3761.45 / 45.9; batch 2 = 3.095227 / 4126.65 / 49.05; final = 2.313157 / 1848.55 / 35.25. Concurrent batch critical path median 3.262376 s (13/20 ≤4.0 s), total median 6.546721 s. Removing the sequential final phase has promising latency; a larger single call is unmeasured.

| Offline blend | Overall R@10 | Healthy recall | Rescue recall | MRR@10 | Healthy preserved |
|---|---:|---:|---:|---:|---:|
| V4-Top3 + Gemini fill | 71.00% | 90.00% | 52.00% | 60.5139% | 8/10 |
| V4-Top5 + Gemini fill | 72.00% | 95.00% | 49.00% | 60.7976% | 9/10 |
| RRF 70/30 (k=10) | 64.50% | 100.00% | 29.00% | 56.7500% | 10/10 |
| RRF 50/50 (k=10) | 69.50% | 95.00% | 44.00% | 45.0893% | 9/10 |

Additional anchors K=4/6/7 preserved 8/9/9 of 10; none qualified. No blend meets all gates (10/10 healthy, MRR ≥59%, rescue ≥39%, overall ≥69.5%). Top5 passes three of four. Receipts: `tmp/track5_e32c/Gemini-2.5-Flash-lite/summary.json`, `tmp/track5_e32c_gemini.log`.

## E3.2e — FAIL (live parallel pilot); HOLD_BASELINE

All 2,000 candidate occurrences (1,460 unique chunks) in the exact 20-query round-robin K=100 pools have raw character lengths min/median/p95/max = 32/1200/1200/1200. Use full untruncated chunks with a 1200-character cap verified against the pinned corpus. Both E3.2d answer strings are retained. Estimated mean 42,466 prompt tokens/query (33,490–44,502, no retries) using prior Gemini first-attempt token counts scaled by serialized UTF-8 prompt bytes; measured usage follows below. Four concurrent 25-candidate batches, max 10 integer-index/score pairs per batch, score 1–3, temperature zero, 220 completion-token cap, no sequential final call. New runner `benchmarks/track5_structural/run_e32e_parallel_pilot.py`; receipts under `tmp/track5_e32e/`. Mocked offline checks passed, Frozen V4 17/17 hashes and Golden byte hash matched. Offline preparation made no network calls.

### E3.2e Gemini-2.5-Flash-lite live results — FAIL

20/20 queries evaluated locally, same cohort as E3.2c. `tmp/track5_e32e_gemini.log` agrees exactly with `tmp/track5_e32e/summary.json`; all 20 query receipts and 83 batch attempts match. HTTP 200: 83; HTTP 429: 0; other HTTP/network errors: 0. Four invalid attempts (2 invalid JSON, 2 invalid fences), three retries. One rescue query (`golden_v2_candidate_03dfcc4837c7990e730ca129`) remained invalid after batch 2 returned `invalid_fence` twice. Partial valid batch scores were retained as specified by the runner. Exact measured results (the `api` section applies to all parallel scored arms):

```json
{
  "api": {
    "completion_tokens": 95.35,
    "invalid": 1,
    "mean_s": 4.402168055353104,
    "median_s": 3.6794307554955594,
    "prompt_tokens": 39254.45
  },
  "frozen": {
    "healthy": 1.0,
    "healthy_preserved": 10,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "rescue": 0.29
  },
  "raw_parallel": {
    "healthy": 0.9,
    "healthy_preserved": 8,
    "mrr": 0.6201388888888889,
    "overall": 0.685,
    "rescue": 0.47
  },
  "v4_top3_score_fill": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6258333333333334,
    "overall": 0.7,
    "rescue": 0.45
  },
  "v4_top3_unfiltered": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6258333333333334,
    "overall": 0.7,
    "rescue": 0.45
  },
  "v4_top5_score_fill": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6208333333333333,
    "overall": 0.685,
    "rescue": 0.42
  },
  "v4_top5_unfiltered": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6208333333333333,
    "overall": 0.685,
    "rescue": 0.42
  }
}
```

| Pass gate | Observed (best anchored blend: V4-Top3 + Score Fill, tied with unfiltered) | Verdict |
|---|---:|---|
| Invalid ≤1/20 | 1/20 | PASS |
| Median latency ≤4.0 s | 3.6794307554955594 s | PASS |
| Healthy preserved =10/10 | 9/10 | FAIL |
| MRR@10 ≥60.0% | 62.58333333333334% | PASS |
| Rescue recall ≥49.0% | 45.0% | FAIL |
| Overall Recall@10 ≥74.5% | 70.0% | FAIL |

Overall FAIL (3/6 gates); HOLD_BASELINE. Mean prompt tokens 39,254.45/query, approximately 4.03× E3.2c and 3,925,445 projected for N=100 at the same usage. Optimize evidence prompts before N=100; the quality gates also remain unmet. Frozen V4 17/17 hashes and Golden v2 byte digest match the pinned manifests.
