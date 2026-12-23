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

## E3.2f — FAIL / HOLD_BASELINE (offline forensic replay)

Query 10/20 `03dfcc4837c7990e730ca129` (rescue): batch 2 twice returned `invalid_fence`, HTTP 200, finish `stop`, 40/45 completion tokens of 220; response text was not retained, so exact malformed fence is unknown. Other three batches returned 30 scores. Raw recall 20%, Top3 Score Fill recall 0% on this query.

Two healthy queries lost one gold each in Raw Parallel. `0590a1a7`: gold `156321d18f51576feee594ff`, RR rank 11, batch 1, unreturned despite valid batch; gold `7cc0f3b48383436d18512cdd`, RR rank 7, batch 1, score 3, retained. Top3 restored both. `00bb65ab`: gold `7637cff7f68d22c5fd8c6034`, RR rank 25, batch 1, score 1, ranked 19th behind 16 higher scores and missed by Raw and Top3; other gold `bcaff349b6f76c01a1de4a26`, RR rank 5, batch 1, score 3, retained. All four were in K=100. Gold IDs use the prefix `chunk:baseline_phase1_char_safe:retrieval:`.

Top3 missed 17 rescue gold pairs of 27: 2 absent from pool, 11 unreturned by valid batches, 3 scored but excluded (1 threshold, 2 score-3 cutoff), 1 within invalid batch of query 10. Query 10 accounts for five misses (one invalid-batch, three valid-batch unreturned, one score-3 cutoff). Score histogram across 20×100 candidates: score 3 = 182 (9.10/query), score 2 = 96 (4.80/query), score 1 = 34 (1.70/query), unreturned = 1,688 (84.40/query). The original contiguous batches concentrated high scores in batch 1 (91 score-3 results versus 36/29/26 in batches 2/3/4).

| Full V4 rank tie-break (then RR) | Overall R@10 | Healthy recall | Rescue recall | MRR@10 | Healthy preserved |
|---|---:|---:|---:|---:|---:|
| K=0 Raw | 69.1667% | 90.00% | 48.3333% | 66.2698% | 8/10 |
| K=3 Score Fill (≥2) | 71.6667% | 95.00% | 48.3333% | 61.8889% | 9/10 |
| K=5 Score Fill (≥2) | 69.3333% | 95.00% | 43.6667% | 62.3115% | 9/10 |

Tie-break alone did not clear the quality gates. The second E3.2e invocation reused all 20 cached query results; semantic summary equality was confirmed, but numeric batch mapping keys serialized in numeric order initially and in lexical string order after JSON reload, causing `ValueError: Artifact mismatch: summary.json`. No duplicate API calls. Do not advance to N=100; test exhaustive graded scoring first.

## E3.2g — FAIL (live stratified exhaustive pilot); HOLD_BASELINE

New runner `benchmarks/track5_structural/run_e32g_scored_pilot.py`, same exact 20-query cohort, K=100 and full 1,200-character text. Four 25-candidate batches assigned by zero-based RR rank modulo four. Require every integer index to receive integer score 0–10; max completion tokens 450 per batch, temperature zero, thinking disabled. Tolerant single-array extraction, retry invalid response once, capped 400-character diagnostic content; HTTP errors terminate with receipts. Full V4 rank then RR tie-breaking. K=0 Raw, Top3 thresholds ≥6 and ≥4, Top5 threshold ≥6. Diagnostics report 17 distinct target gold pairs, including the 11 previously unreturned rescue pairs. Estimated 38,019 prompt tokens/query (28,779–40,284, no retries) using prior first-attempt Gemini usage scaled by serialized UTF-8 prompt bytes; approximately 522 completion tokens/query extrapolated from valid E3.2e output pairs (measured usage below). Mocked 20-query cache rerun returned byte-identical summary with zero duplicate calls; exhaustive parsing, stratification, fence/prose tolerance, 17/17 Frozen V4 hashes, Golden byte hash passed. Offline preparation made no external calls. Receipts under `tmp/track5_e32g/`.

### E3.2g Gemini-2.5-Flash-lite live results — FAIL

20/20 pilot queries evaluated, same cohort as E3.2e. `tmp/track5_e32g_gemini.log`, `tmp/track5_e32g/summary.json`, all 20 query receipts, and all 84 batch attempts agree. HTTP 200: 84; HTTP 429: 0; other HTTP/network errors: 0. Four retries and five invalid attempts (four duplicate-index, one invalid-score); one healthy query `05f8941ee6be25c3b4e17eb7` remained invalid with 75/100 scores after batch 2 failed twice. Exact metrics (API costs shared across scored arms):

```json
{
  "api": {
    "completion_tokens": 623.35,
    "invalid": 1,
    "mean_s": 5.406670329644112,
    "median_s": 4.958179796987679,
    "prompt_tokens": 40017
  },
  "frozen": {
    "healthy": 1.0,
    "healthy_preserved": 10,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "rescue": 0.29
  },
  "raw_k0": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6770833333333334,
    "overall": 0.7183333333333334,
    "rescue": 0.48666666666666664
  },
  "v4_top3_score_fill_ge4": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6238888888888889,
    "overall": 0.7183333333333334,
    "rescue": 0.48666666666666664
  },
  "v4_top3_score_fill_ge6": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6238888888888889,
    "overall": 0.7183333333333334,
    "rescue": 0.48666666666666664
  },
  "v4_top5_score_fill_ge6": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6231150793650794,
    "overall": 0.7116666666666667,
    "rescue": 0.47333333333333333
  }
}
```

| Pass gate | Observed (K=0 Raw, highest MRR, tied on recall with both Top3 arms) | Verdict |
|---|---:|---|
| Invalid ≤1/20 | 1/20 | PASS |
| Zero HTTP 429 | 0 | PASS |
| Median latency ≤4.5 s | 4.958179796987679 s | FAIL |
| Healthy preserved =10/10 | 9/10 | FAIL |
| MRR@10 ≥61.0% | 67.70833333333334% | PASS |
| Rescue ≥52.0% | 48.666666666666664% | FAIL |
| Overall ≥76.0% | 71.83333333333334% | FAIL |

All arms fail the quality gate. Overall FAIL (3/7 gates); HOLD_BASELINE. Mean 40,017 prompt tokens/query, 623.35 completion tokens/query; 4,001,700 projected prompt tokens for N=100. No advance at the estimated ~128K Tomans. Frozen V4 17/17 hashes and Golden byte hash matched.

#### Diagnostic gold scores

Eleven formerly unreturned rescue pairs: 9 scored ≥6 (scores 6, 7, 8, 8, 9, 9, 9, 9, 10), 1 scored 4–5 (score 4), 1 scored 0–3 (score 3), 0 invalid/absent. Three spotlight queries: `0590a1a7` = 10/10; `00bb65ab` = 7/10; `03dfcc48` = 7/7/7/9/10 (individual scores in chunk-ID order). These overlap three of the eleven rescue pairs. All 17 distinct target scores: ≥6 =15, 4–5 =1, 0–3 =1, invalid/absent =0. Gold chunk ID prefix `chunk:baseline_phase1_char_safe:retrieval:`.

| Score group | Query ID | Gold chunk ID | Pool rank | Batch | Score | Reason |
|---|---|---|---:|---:|---:|---|
| >=6 | `00bb65abf424b81d2d6f83cd` | `bcaff349b6f76c01a1de4a26` | 5 | 1 | 10 | target_query |
| >=6 | `03dfcc4837c7990e730ca129` | `f407c72a40d257f59f1c4991` | 21 | 1 | 10 | target_query, previously_unreturned_rescue |
| >=6 | `0590a1a785f5ae84f9f027fb` | `156321d18f51576feee594ff` | 11 | 3 | 10 | target_query |
| >=6 | `0590a1a785f5ae84f9f027fb` | `7cc0f3b48383436d18512cdd` | 7 | 3 | 10 | target_query |
| >=6 | `0168524c1db2d3aa10620317` | `85b091953b88f97b0d10231a` | 18 | 2 | 9 | previously_unreturned_rescue |
| >=6 | `02892c7b81cec0ed44891574` | `0b5d702511d3dc30ad26ed9d` | 30 | 2 | 9 | previously_unreturned_rescue |
| >=6 | `03dfcc4837c7990e730ca129` | `e0ed4915eaa95ea77f456baf` | 6 | 2 | 9 | target_query, previously_unreturned_rescue |
| >=6 | `074f4a68d1347f8e1cf68cb3` | `b8359b080f2e47db43222909` | 50 | 2 | 9 | previously_unreturned_rescue |
| >=6 | `0062eaec0ff770e1005ee1a3` | `0b61220e844dc3979d099aed` | 42 | 2 | 8 | previously_unreturned_rescue |
| >=6 | `077f21bcb15b5f927f2c9569` | `bd7c93c7f7ab0d712422637e` | 52 | 4 | 8 | previously_unreturned_rescue |
| >=6 | `00bb65abf424b81d2d6f83cd` | `7637cff7f68d22c5fd8c6034` | 25 | 1 | 7 | target_query |
| >=6 | `03dfcc4837c7990e730ca129` | `392dea799858a34bd8f07a3b` | 39 | 3 | 7 | target_query |
| >=6 | `03dfcc4837c7990e730ca129` | `9bfa9065ec9e6ec9c060ff66` | 3 | 3 | 7 | target_query, previously_unreturned_rescue |
| >=6 | `03dfcc4837c7990e730ca129` | `b5f5c809531576345bb1a050` | 19 | 3 | 7 | target_query |
| >=6 | `0062eaec0ff770e1005ee1a3` | `d7c38fea2b523e1b07d45ce6` | 59 | 3 | 6 | previously_unreturned_rescue |
| 4-5 | `077f21bcb15b5f927f2c9569` | `3a695edb3114db4b013f2e17` | 13 | 1 | 4 | previously_unreturned_rescue |
| 0-3 | `019ff81d98e242e4c5a4120c` | `525a16d5f0433b10a2d11e35` | 10 | 2 | 3 | previously_unreturned_rescue |

#### Invalid response previews

All five invalid outputs had finish reason `stop`, below the 450 completion-token cap. The actual returned arrays show repeated index 1 in place of other indices and one score of 17. Exact capped previews from saved receipts (JSON-escaped newlines):

```json
[
  {
    "candidate_id": "golden_v2_candidate_05f8941ee6be25c3b4e17eb7",
    "batch": 2,
    "attempt": 1,
    "error": "duplicate_index",
    "status": 200,
    "finish_reason": "stop",
    "completion_tokens": 169,
    "raw_response_text": "```json\n[[1,9],\n [2,9],\n [3,8],\n [4,7],\n [5,9],\n [6,3],\n [7,6],\n [8,7],\n [9,5],\n [10,6],\n [11,7],\n [12,7],\n [1,0],\n [14,7],\n [15,4],\n [16,0],\n [17,7],\n [18,2],\n [19,0],\n [20,8],\n [21,3],\n [22,7],\n [23,6],\n [24,2],\n [25,0]]\n```"
  },
  {
    "candidate_id": "golden_v2_candidate_05f8941ee6be25c3b4e17eb7",
    "batch": 2,
    "attempt": 2,
    "error": "duplicate_index",
    "status": 200,
    "finish_reason": "stop",
    "completion_tokens": 169,
    "raw_response_text": "```json\n[[1,9],\n [2,9],\n [3,8],\n [4,7],\n [5,9],\n [6,3],\n [7,6],\n [8,7],\n [9,5],\n [10,7],\n [11,7],\n [12,8],\n [1,3],\n [14,7],\n [15,4],\n [16,1],\n [17,8],\n [18,3],\n [19,2],\n [20,8],\n [21,5],\n [22,7],\n [23,6],\n [24,2],\n [25,1]]\n```"
  },
  {
    "candidate_id": "golden_v2_candidate_05f8941ee6be25c3b4e17eb7",
    "batch": 3,
    "attempt": 1,
    "error": "duplicate_index",
    "status": 200,
    "finish_reason": "stop",
    "completion_tokens": 169,
    "raw_response_text": "```json\n[[1,10],\n [2,8],\n [3,2],\n [4,8],\n [5,7],\n [6,6],\n [7,7],\n [8,8],\n [9,5],\n [10,7],\n [11,6],\n [1,1],\n [13,7],\n [14,2],\n [15,1],\n [16,8],\n [1,1],\n [18,6],\n [19,8],\n [20,4],\n [21,5],\n [22,7],\n [23,1],\n [24,6],\n [25,5]]\n```"
  },
  {
    "candidate_id": "golden_v2_candidate_08724e61ad1570c007cb18ad",
    "batch": 3,
    "attempt": 1,
    "error": "invalid_score",
    "status": 200,
    "finish_reason": "stop",
    "completion_tokens": 125,
    "raw_response_text": "```json\n[[1,10],[2,5],[3,10],[4,10],[5,1],[6,7],[7,4],[8,1],[9,2],[10,6],[11,3],[12,4],[13,3],[14,1],[15,8],[16,7],[1,17],[18,2],[19,3],[20,3],[21,6],[22,2],[23,3],[24,3],[25,1]]\n```"
  },
  {
    "candidate_id": "golden_v2_candidate_00bb65abf424b81d2d6f83cd",
    "batch": 2,
    "attempt": 1,
    "error": "duplicate_index",
    "status": 200,
    "finish_reason": "stop",
    "completion_tokens": 124,
    "raw_response_text": "```json\n[[1,8],[2,10],[3,10],[4,2],[5,5],[6,1],[7,7],[8,10],[9,5],[10,7],[11,6],[1,1],[13,1],[14,8],[15,1],[16,7],[17,8],[18,1],[19,1],[20,3],[21,1],[22,1],[23,7],[24,1],[25,1]]\n```"
  }
]
```

## E3.2h — HOLD_BASELINE (offline headroom analysis)

Saved E3.2g exhaustive scores, full Frozen V4 tie-break. Macro Recall@K over the 20 pilot queries; K=100 is the unranked pool oracle, not inferred scores for the missing batch.

| K | Overall | Healthy | Rescue | Healthy preserved |
|---|---:|---:|---:|---:|
| 10 | 71.8333% | 95.00% | 48.6667% | 9/10 |
| 15 | 73.5000% | 95.00% | 52.0000% | 9/10 |
| 20 | 77.6667% | 100.00% | 55.3333% | 10/10 |
| 25 | 78.6667% | 100.00% | 57.3333% | 10/10 |
| 30 | 80.3333% | 100.00% | 60.6667% | 10/10 |
| 50 | 89.6667% | 100.00% | 79.3333% | 10/10 |
| 100 pool oracle | 96.6667% | 100.00% | 93.3333% | 10/10 |

Average per-query score histogram across 100 candidates: 10=8.80, 9=6.95, 8=6.35, 7=6.05, 6=5.65, 5=2.20, 4=5.90, 3=4.45, 2=9.55, 1=10.30, 0=32.55, invalid/missing=1.25. Fully 28.15 candidates/query scored ≥7.

- Invalid healthy query `05f8941e`: batch 2 twice duplicated index 1 instead of index 13 (169/450 completion tokens, finish `stop`); 75 scores accepted from other batches. Its gold was retrieved, so the invalid batch caused no Raw Top-10 gold miss.
- Dropped healthy `00bb65ab`: gold `bcaff349b6f76c01a1de4a26` score 10 at rank 1; gold `7637cff7f68d22c5fd8c6034` score 7 at rank 17 (RR pool rank 25, batch 1). The latter was outranked by 15 higher-scoring non-gold chunks, with four same-score non-gold chunks behind it.
- All 16 Raw Top-10 gold misses: 2 absent from pool, 0 invalid-batch, 3 scored <7, 11 scored ≥7 and ranked outside Top-10 (10 rescue, 1 healthy). There are 42 gold pairs total (15 healthy, 27 rescue). Top-25 ceiling requires 96.61% conversion to reach 76% pilot recall; Top-50 gives a wider 89.6667% ceiling.

N=100: 59 healthy queries have 83/83 gold pairs in the RR K=100 pool; 20 E3.2c rescue-eligible queries have 47/51 (4 missing), and the other 21 have just 22/47 (25 missing across 17 queries). Overall 29/181 gold pairs missing, macro ceiling 87.6667%, requiring 96.96% conversion to reach 85% final Recall@10. Saved tuned RRF150 ceiling is 89.1667%, 26/181 missing (22 in those 21 queries). Revisit wider-pool retrieval before N=100. No API calls.

## E3.2i — FAIL (live Top-50 finalist pilot); HOLD_BASELINE

New runner `benchmarks/track5_structural/run_e32i_top50_finalist.py` uses exact saved E3.2g ranking Top-50 for the 20 pilot queries (zero stage-1 calls). Verified oracle 89.6667% overall, 100% healthy with 10/10 preserved, 79.3333% rescue. One comparative Gemini-2.5-Flash-lite call per query via diagnostic Gateway, full ≤1,200-character text, integer indices, exact 10 picks, temperature zero, thinking disabled, max completion tokens 120. One invalid-output retry with capped 400-character preview and fallback to saved E3.2g Top-10 if both attempts fail; HTTP/network errors stop with receipts. Evaluate Raw, V4 Top3 + Finalist, equal RRF(k=10) with E3.2g Top20 and track `00bb65ab` gold rank movement. Estimated 19,089 prompt tokens/query (14,613–20,325), 33.84 completion tokens/query; total 381,781 prompt and 677 completion tokens for 20 first attempts. Estimates scale saved E3.2g first-attempt token counts by serialized UTF-8 prompt bytes and use E3.2c successful final-call completion token mean. Mocked 20-query run including retry and fallback, byte-identical summary on cache rerun, and 17/17 Frozen V4 hashes plus Golden byte hash passed. Offline preparation made no external calls. Receipts under `tmp/track5_e32i/`.

### E3.2i Gemini-2.5-Flash-lite live results — FAIL

20/20 pilot queries evaluated, same cohort as E3.2g. All 20 query receipts, all 21 call attempts, `tmp/track5_e32i_gemini.log` and `tmp/track5_e32i/summary.json` agree exactly. HTTP 200: 21; HTTP 429: 0; other HTTP/network errors: 0. One malformed response recovered after retry; 0/20 invalid final results and zero fallbacks. Exact recorded results (API costs apply only to the finalist arms; E3.2g stage-1 results reused without new calls):

```json
{
  "api": {
    "attempts": 21,
    "completion_tokens": 36.5,
    "http_429": 0,
    "invalid": 0,
    "mean_call_s": 3.8121349496705945,
    "mean_s": 4.002741697154124,
    "median_call_s": 3.4898361819796264,
    "median_s": 3.6927340935217217,
    "other_http_or_network_errors": 0,
    "prompt_tokens": 20009.75
  },
  "e32g_raw": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.6770833333333334,
    "overall": 0.7183333333333334,
    "rescue": 0.48666666666666664
  },
  "finalist_e32g_rrf": {
    "healthy": 0.95,
    "healthy_preserved": 9,
    "mrr": 0.69375,
    "overall": 0.6683333333333333,
    "rescue": 0.38666666666666666
  },
  "finalist_raw": {
    "healthy": 0.9,
    "healthy_preserved": 8,
    "mrr": 0.6383333333333333,
    "overall": 0.6333333333333333,
    "rescue": 0.36666666666666664
  },
  "frozen": {
    "healthy": 1.0,
    "healthy_preserved": 10,
    "mrr": 0.6091666666666666,
    "overall": 0.645,
    "rescue": 0.29
  },
  "v4_top3_finalist": {
    "healthy": 0.9,
    "healthy_preserved": 8,
    "mrr": 0.5888888888888889,
    "overall": 0.6083333333333333,
    "rescue": 0.31666666666666665
  }
}
```

Historical E3.2g API metrics (reference only):

```json
{
  "completion_tokens": 623.35,
  "invalid": 1,
  "mean_s": 5.406670329644112,
  "median_s": 4.958179796987679,
  "prompt_tokens": 40017
}
```

| Pass gate | Observed (best new arm: Finalist + E3.2g RRF) | Verdict |
|---|---:|---|
| Invalid ≤1/20 | 0/20 | PASS |
| Zero HTTP 429 | 0 | PASS |
| Median latency ≤4.5 s | 3.6927340935217217 s | PASS |
| Healthy preserved =10/10 | 9/10 | FAIL |
| MRR@10 ≥62.0% | 69.375% | PASS |
| Rescue ≥52.0% | 38.666666666666664% | FAIL |
| Overall ≥76.0% | 66.83333333333333% | FAIL |

All finalist variants reduce recall relative to the saved E3.2g Raw reference (71.8333% overall, 48.6667% rescue); the best new arm raises MRR but reduces overall recall by 5 percentage points and rescue by 10 points. Overall FAIL (4/7 gates); HOLD_BASELINE. Do not advance to K=150/N=100 scaling on this finalist method. Frozen V4 17/17 hashes and Golden byte hash matched.

#### Rank-17 spotlight and invalid preview

`00bb65ab` gold chunk `7637cff7f68d22c5fd8c6034` was at Frozen V4 rank 8 and E3.2g full rank 17. It did not enter the Top-10 of any finalist arm. Exact movement and capped invalid response preview:

```json
{
  "spotlight_movement": {
    "candidate_id": "golden_v2_candidate_00bb65abf424b81d2d6f83cd",
    "chunk_id": "chunk:baseline_phase1_char_safe:retrieval:7637cff7f68d22c5fd8c6034",
    "e32g_full_rank": 17,
    "ranks": {
      "e32g_raw": null,
      "finalist_e32g_rrf": null,
      "finalist_raw": null,
      "frozen": 8,
      "v4_top3_finalist": null
    }
  },
  "invalid_attempts": [
    {
      "candidate_id": "golden_v2_candidate_057341c21ab3337192f24e4c",
      "attempt": 1,
      "status": 200,
      "error": "duplicate_index",
      "finish_reason": "stop",
      "completion_tokens": 35,
      "raw_response_text": "[1, 4, 14, 19, 20, 25, 45, 4, 4, 4]"
    }
  ]
}
```

## E3.2j — REJECTED / HOLD_BASELINE (offline fusion, normalization and document cap)

For all 11 E3.2g missed gold pairs with score ≥7, 396 outranking non-gold/gold comparisons: 7/396 shared the same underlying source document (canonical website page, transcript file, or book edition), 389/396 came from different documents. One shared an exact member document. Across 101 Top-10 non-gold/gold comparisons, 1 shared a source. Of the 389 cross-document comparisons, 42 had identical whitespace-normalized 120-character prefixes; none had identical normalized full text. 13/14 multi-gold pilot queries had all gold chunks in the same underlying document. Examples of potential alternative evidence include the cross-page identical excerpt for `074f4a68` and other budget definitions for `01a76744`. These are review hypotheses, not adjudicated labels.

| Offline arm (N=20) | Overall R@10 | Healthy recall | Rescue recall | MRR@10 | Healthy preserved |
|---|---:|---:|---:|---:|---:|
| E3.2g Raw reference | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 |
| Within-batch z-score, Equal RRF tie-break | 70.8333% | 95% | 46.6667% | 56.8532% | 9/10 |
| Raw score, Equal RRF tie-break | 71.8333% | 95% | 48.6667% | 62.4583% | 9/10 |
| RRF 70/30 E3.2g/Equal RRF | 71.8333% | 95% | 48.6667% | 65.7639% | 9/10 |
| RRF 50/50 E3.2g/Equal RRF | 72.0000% | 95% | 49.0000% | 59.8889% | 9/10 |
| Finalist rank 1 locked | 71.8333% | 95% | 48.6667% | 67.2917% | 9/10 |
| RRF 80/20 E3.2g/Finalist | 71.8333% | 95% | 48.6667% | 68.5417% | 9/10 |
| Document cap = 2 | 68.5000% | 95% | 42.0000% | 67.7083% | 9/10 |

Equal RRF tie-breaking/fusion used the clean E2 equal150 saved order; within-batch z-score used population standard deviation on each valid batch. RRF k=10. All policies failed healthy preservation. Pure fusion, normalization, document cap rejected.

| Budget (N=100) | Round-Robin coverage / healthy | Equal RRF coverage / healthy | V4-Anchored coverage / healthy |
|---:|---:|---:|---:|
| 100 | 87.6667% / 59 | 85.3333% / 59 | 86.6667% / 59 |
| 150 | 88.6667% / 59 | 88.1667% / 59 | 88.6667% / 59 |
| 200 | 89.1667% / 59 | 89.1667% / 59 | 89.1667% / 59 |

Only cached E5/BM25150 and BGE100 channels used; two queries exhausted unique candidates at 194 and 199. Two clean alias BM25 tails are not saved, but their unknown ranks cannot affect Recall@200: for the missing gold absent from all known channels, its maximum possible tail-only RRF score is 1/(3×161), below the known rank-200 score. Interleaving prefix checks also exclude consumption of the missing tail through K=200. Recommend targeted blind evidence review before spending reranker quota.

## E3.2k — HOLD_BASELINE (content dedup and blind audit preparation)

Historical overlap: the 35-pair target crosswalk (`tmp/golden-historical/followup.json`, underlying `GOLDEN_HISTORICAL_AUDIT*.md`) contains 3/7 of the current query IDs. Two of 11 missed gold pairs match exactly: `0062eaec` / `0b61220e844dc3979d099aed` and `01a76744` / `bff5d18bc2e5ee3b7c6f3ca1` (both fusion-excluded, non-priority, no archived exact-pair votes). `02892c7b` was flagged for a different gold chunk (`b7e026cb8ac4f56852194820`). None of these exact pairs was in the prior 13-priority review group; no prior adjudication can be reused for them.

Content normalization: Unicode NFC and collapsed whitespace. Dedup scans the saved E3.2g full ranked list, retains the first member of each cluster and selects up to ten. Duplicate clusters occur independently per K=100 query pool: full normalized text = 1 cluster (1 extra occurrence), first 120 normalized characters = 8 clusters (61 extra occurrences). Exact-text credit is separately reported using full normalized equality, a one-to-one gold match per ranked result and the original gold denominator. Prefix equivalence alone earns no credit. Strict ID qrels remain fixed.

| Arm | Overall R@10 | Healthy | Rescue | MRR@10 | Healthy preserved | K100 duplicate clusters |
|---|---:|---:|---:|---:|---:|---:|
| Original strict ID | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 | — |
| Full-text dedup, strict ID | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 | 1 |
| Full-text dedup, exact-text gold credit | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 | 1 |
| Prefix120 dedup, strict ID | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 | 8 |
| Prefix120 dedup, exact-text gold credit | 71.8333% | 95% | 48.6667% | 67.7083% | 9/10 | 8 |

No change in measured strict metrics or exact-text diagnostic credit. Content dedup alone does not close the gap. Prepared `E32K_GOLDEN_COMPETITOR_AUDIT.md` and separate `E32K_AUDIT_KEY.md`: seven unique queries, 11 missed gold pairs, top three competing non-gold chunks per query, 32 unique query/chunk pairs (31 distinct chunks), 35 displayed candidates including three repeated competitors for one query split into two panels of five. Each panel has four or five candidates in deterministic shuffled order. Excerpts use the same deterministic query-term window selection for all candidates without exposing IDs, labels, ranks, or scores in the blind sheet. Human review pending. No API calls or Golden edits.

### E3.2k human blind audit — PASS (diagnostic gate)

Review recorded in `docs/track5/E32K_GOLDEN_COMPETITOR_AUDIT.md`, commit `a05c16d`, reviewer Amir Shahbazi, 2026-12-21. Compared with the separate audit key: 9/11 REAL_LABEL_GAP, 2/11 DUPLICATE, 0/11 TRUE_MODEL_ERROR, 0/11 AMBIGUOUS. Gate PASSED (11/11 label gaps or duplicates ≥5/11). The label-gap classification includes unlabelled direct or complementary evidence in the reviewed excerpts; it does not automatically promote all such candidates to strict qrels. Q03.2 B/C-panel1, D/E-panel1, E/B-panel1 have exact matching chunk IDs; Q03.2 A is a distinct continuing/overlapping gold chunk with Q03.1 A. Across the audit, 35 displayed slots are 32 unique query/chunk pairs.

Full-text verification note: Q01 (`077f21bc`, gold `bd7c93c7f7ab0d712422637e`) discusses emotional shopping and the childlike buying pattern throughout, with no marketing-buying definition, consistent with the reviewer marking it irrelevant. Q02 (`0062eaec`, gold `0b61220e844dc3979d099aed`) contains material on inner joy and liberation/autonomy in a meaningful job outside the reviewed excerpt; treat the full text as potential partial support and verify before any proposed label removal. The original reviewer selections remain intact. This audit was asymmetrically selected from Gemini high-score gold misses and competitors, so its labels alone must not be used for an official V4-versus-Gemini metric comparison. Keep frozen v1 strict reporting and obtain symmetric, blinded candidate judgments across both systems before assembling an audited v2 research reference.

## E3.3 — HOLD_BASELINE / PARTIAL (N=100 completed)

Runner `benchmarks/track5_structural/run_e33_n100_scored.py` reuses the E3.2g batch prompt, exhaustive parser, request, retry, and merge functions unchanged. All 20 cached pilot jobs, 84 attempt receipts, candidate order/text/title/locator, stratified batch mappings, prompt messages, model/settings, score merge and full V4 tie-break verified exactly; imported 20 query results and 84 attempts to `tmp/track5_e33/`, 80 unseen queries pending. No new API calls. N=100 Frozen V4 strict Recall@10 72.9000%, Hybrid100 coverage 84.5000%, 59/59 healthy; Round-Robin K=100 coverage 87.6667% with 59/59 healthy. Reuse 20-query metrics, evaluate unseen 80 as the primary scoring holdout, and report full 100 separately. Rescue means all queries with Frozen V4 Recall@10 <1: N20 10 healthy/10 rescue, N80 49/31, N100 59/41. The unseen slice has no prior Gemini scoring; the retrieval funnel was already selected on N=100, so this is not an independent retrieval-parameter holdout.

Estimated unseen cost: 3,221,839 prompt tokens (scaled prior measured Gemini usage including retries by serialized prompt byte totals), 49,868 completion tokens (623.35/query pilot mean), approximately 102–103K Tomans using the prior ~128K Tomans/100 estimate. Actual cost unmeasured. One worker per stratified batch, `--limit` caps newly attempted queries per explicit `--run`; valid completed query receipts never call again. HTTP/network failure stops new queries, archives failed attempts and permits explicit resume using successful batch caches. Report query critical-path median/p95/mean and usage from completed query receipts, plus archived HTTP/network error counts. On 100/100 completion, export non-v1-gold members of the symmetric Top-10 set difference into shuffled anonymized `disagreement_pool.json` and a private `disagreement_key.json` for future unbiased review. Mocked 20/80/100 slice reporting, limited and interrupted resume, HTTP 429 archival, byte-identical complete rerun, independent symmetric export membership/origin isolation, 17/17 Frozen V4 hashes and Golden byte hash passed.

### E3.3 live N=100 results — HOLD_BASELINE / PARTIAL

100/100 completed, including 20 exact pilot reuses and 80 new scoring queries. The local log, all 100 query receipts and all 412 attempt receipts match. Strict frozen v1 qrels only. Rescue = V4 Recall@10 <1; N20 healthy/rescue 10/10, N80 49/31, N100 59/41. Exact per-slice metrics (all scored arms share the API metrics of their slice):

```json
{
  "N100_full": {
    "api": {
      "attempts": 412,
      "completion_tokens": 596.3,
      "http_429": 0,
      "invalid": 2,
      "mean_s": 11.90669675895304,
      "median_s": 10.786959903518436,
      "other_http_or_network_errors": 0,
      "p95_s": 21.128846802897158,
      "prompt_tokens": 39629.79
    },
    "complete": true,
    "completed_n": 100,
    "expected_n": 100,
    "frozen": {
      "healthy": 1.0,
      "healthy_preserved": 59,
      "mrr": 0.632984126984127,
      "overall": 0.729,
      "rescue": 0.3390243902439024
    },
    "healthy_n": 59,
    "raw_k0": {
      "healthy": 0.9491525423728814,
      "healthy_preserved": 54,
      "mrr": 0.65125,
      "overall": 0.7236666666666667,
      "rescue": 0.3991869918699187
    },
    "rescue_n": 41,
    "v4_top3_score_fill_ge6": {
      "healthy": 0.9661016949152542,
      "healthy_preserved": 55,
      "mrr": 0.6320515873015873,
      "overall": 0.7403333333333333,
      "rescue": 0.41544715447154473
    },
    "v4_top5_score_fill_ge6": {
      "healthy": 0.9661016949152542,
      "healthy_preserved": 55,
      "mrr": 0.6369126984126984,
      "overall": 0.7473333333333333,
      "rescue": 0.432520325203252
    }
  },
  "N20_reused": {
    "api": {
      "attempts": 84,
      "completion_tokens": 623.35,
      "http_429": 0,
      "invalid": 1,
      "mean_s": 5.406670329644112,
      "median_s": 4.958179796987679,
      "other_http_or_network_errors": 0,
      "p95_s": 9.242316934757401,
      "prompt_tokens": 40017
    },
    "complete": true,
    "completed_n": 20,
    "expected_n": 20,
    "frozen": {
      "healthy": 1.0,
      "healthy_preserved": 10,
      "mrr": 0.6091666666666666,
      "overall": 0.645,
      "rescue": 0.29
    },
    "healthy_n": 10,
    "raw_k0": {
      "healthy": 0.95,
      "healthy_preserved": 9,
      "mrr": 0.6770833333333334,
      "overall": 0.7183333333333334,
      "rescue": 0.48666666666666664
    },
    "rescue_n": 10,
    "v4_top3_score_fill_ge6": {
      "healthy": 0.95,
      "healthy_preserved": 9,
      "mrr": 0.6238888888888889,
      "overall": 0.7183333333333334,
      "rescue": 0.48666666666666664
    },
    "v4_top5_score_fill_ge6": {
      "healthy": 0.95,
      "healthy_preserved": 9,
      "mrr": 0.6231150793650794,
      "overall": 0.7116666666666667,
      "rescue": 0.47333333333333333
    }
  },
  "N80_unseen": {
    "api": {
      "attempts": 328,
      "completion_tokens": 589.5375,
      "http_429": 0,
      "invalid": 1,
      "mean_s": 13.531703366280272,
      "median_s": 11.884433261497179,
      "other_http_or_network_errors": 0,
      "p95_s": 24.787049937670233,
      "prompt_tokens": 39532.9875
    },
    "complete": true,
    "completed_n": 80,
    "expected_n": 80,
    "frozen": {
      "healthy": 1.0,
      "healthy_preserved": 49,
      "mrr": 0.6389384920634921,
      "overall": 0.75,
      "rescue": 0.3548387096774194
    },
    "healthy_n": 49,
    "raw_k0": {
      "healthy": 0.9489795918367347,
      "healthy_preserved": 45,
      "mrr": 0.6447916666666667,
      "overall": 0.725,
      "rescue": 0.3709677419354839
    },
    "rescue_n": 31,
    "v4_top3_score_fill_ge6": {
      "healthy": 0.9693877551020408,
      "healthy_preserved": 46,
      "mrr": 0.6340922619047619,
      "overall": 0.7458333333333333,
      "rescue": 0.3924731182795699
    },
    "v4_top5_score_fill_ge6": {
      "healthy": 0.9693877551020408,
      "healthy_preserved": 46,
      "mrr": 0.6403621031746032,
      "overall": 0.75625,
      "rescue": 0.41935483870967744
    }
  }
}
```

N80: 1/80 invalid, 0 HTTP 429 or other HTTP/network errors, 328 HTTP 200 attempts (320 initial + 8 retries), median 11.884433261497179 s, p95 24.787049937670233 s, mean 13.531703366280272 s. Prompt/completion totals 3,162,639/47,163 (mean 39,532.9875/589.5375 per query), including retry attempts. First attempts alone 3,085,845/45,946 tokens; retry increments 76,794/1,217. At 32,000/128,000 Tomans per million prompt/completion tokens, cost 107,241.312 Tomans. Median latency 2.3969× E3.2g (4.958179796987679 s).

New 51/80 `golden_v2_candidate_0588767d7c475905cab006b2` (rescue) had batch 2 twice return duplicate index 1 in place of index 19, finish `stop`, 128/125 completion tokens, 75/100 scores accepted; no transport error. Exact failed-attempt previews:

```json
[
  {
    "batch": 2,
    "attempt": 1,
    "error": "duplicate_index",
    "finish_reason": "stop",
    "completion_tokens": 128,
    "preview": "```json\n[[1,10],[2,10],[3,10],[4,10],[5,10],[6,8],[7,8],[8,4],[9,6],[10,3],[11,6],[12,1],[13,1],[14,10],[15,8],[16,4],[17,4],[18,8],[1,1],[20,8],[21,6],[22,6],[23,10],[24,6],[25,1]]\n```"
  },
  {
    "batch": 2,
    "attempt": 2,
    "error": "duplicate_index",
    "finish_reason": "stop",
    "completion_tokens": 125,
    "preview": "```json\n[[1,10],[2,10],[3,10],[4,8],[5,8],[6,8],[7,5],[8,4],[9,6],[10,3],[11,4],[12,1],[13,1],[14,8],[15,8],[16,2],[17,5],[18,8],[1,1],[20,8],[21,4],[22,3],[23,10],[24,4],[25,1]]\n```"
  }
]
```

HOLD_BASELINE / PARTIAL: Raw K=0 N80 72.50% falls below Frozen V4 75.00%. Top5 ≥6 reaches 75.6250% N80 and 74.7333% N100 but preserves 46/49 and 55/59 healthy queries (drops 3 and 4, exceeding the allowed ≤2). Median latency 2.4× slower. No acceptance or N299 scaling without further validation. Frozen V4 17/17 hashes and Golden v1 byte hash verified.

#### EXPLORATORY — stricter thresholds; must be validated on untouched N=299

All thresholds selected/replayed on the completed N100; not independent validation. Columns contain overall / healthy / rescue / MRR / healthy preserved.

| Anchor | Threshold | N80 unseen | N100 full |
|---|---:|---|---|
| Top5 | ≥7 | 75.6250% / 97.9592% / 40.3226% / 64.0362% / 47/49 | 74.7333% / 97.4576% / 42.0325% / 63.6913% / 56/59 |
| Top5 | ≥8 | 75.0000% / 97.9592% / 38.7097% / 64.0362% / 47/49 | 74.2333% / 97.4576% / 40.8130% / 63.6913% / 56/59 |
| Top5 | ≥9 | 73.7500% / 97.9592% / 35.4839% / 63.8403% / 47/49 | 73.2333% / 97.4576% / 38.3740% / 63.5345% / 56/59 |
| Top5 | ≥10 | 71.8750% / 94.8980% / 35.4839% / 63.7188% / 45/49 | 71.5667% / 95.7627% / 36.7480% / 63.3262% / 55/59 |
| Top7 | ≥7 | 76.8750% / 100.0000% / 40.3226% / 64.0188% / 49/49 | 75.4000% / 99.1525% / 41.2195% / 63.6345% / 58/59 |
| Top7 | ≥8 | 76.2500% / 100.0000% / 38.7097% / 64.0188% / 49/49 | 74.9000% / 99.1525% / 40.0000% / 63.6345% / 58/59 |
| Top7 | ≥9 | 75.0000% / 100.0000% / 35.4839% / 63.8800% / 49/49 | 73.9000% / 99.1525% / 37.5610% / 63.5234% / 58/59 |
| Top7 | ≥10 | 73.1250% / 96.9388% / 35.4839% / 63.7411% / 47/49 | 72.5667% / 97.4576% / 36.7480% / 63.3123% / 57/59 |

Raw lost five healthy queries (six gold pairs); Top5 ≥6 lost four healthy queries (four gold pairs). Every missed healthy gold was in RR-100. Top5 displaced exclusively V4 ranks 6–10; Raw also lost two early V4 golds. Gold-only miss details (no non-gold system mapping):

```json
{
  "raw_k0": [
    {
      "query": "golden_v2_candidate_005d9dadfce4b780f29b37cf",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 7,
          "in_pool": true,
          "score": 7,
          "scored_rank": 26
        }
      ]
    },
    {
      "query": "golden_v2_candidate_00bb65abf424b81d2d6f83cd",
      "slice": "pilot",
      "misses": [
        {
          "v4_rank": 8,
          "in_pool": true,
          "score": 7,
          "scored_rank": 17
        }
      ]
    },
    {
      "query": "golden_v2_candidate_00be7727b295239519c2bac9",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 2,
          "in_pool": true,
          "score": 2,
          "scored_rank": 29
        },
        {
          "v4_rank": 6,
          "in_pool": true,
          "score": 9,
          "scored_rank": 12
        }
      ]
    },
    {
      "query": "golden_v2_candidate_026a73abd26794ee69301ee5",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 3,
          "in_pool": true,
          "score": 0,
          "scored_rank": 32
        }
      ]
    },
    {
      "query": "golden_v2_candidate_086b108fcc6b2abb230b17c2",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 9,
          "in_pool": true,
          "score": 3,
          "scored_rank": 14
        }
      ]
    }
  ],
  "v4_top5_score_fill_ge6": [
    {
      "query": "golden_v2_candidate_005d9dadfce4b780f29b37cf",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 7,
          "in_pool": true,
          "score": 7,
          "scored_rank": 26
        }
      ]
    },
    {
      "query": "golden_v2_candidate_00bb65abf424b81d2d6f83cd",
      "slice": "pilot",
      "misses": [
        {
          "v4_rank": 8,
          "in_pool": true,
          "score": 7,
          "scored_rank": 17
        }
      ]
    },
    {
      "query": "golden_v2_candidate_00be7727b295239519c2bac9",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 6,
          "in_pool": true,
          "score": 9,
          "scored_rank": 12
        }
      ]
    },
    {
      "query": "golden_v2_candidate_086b108fcc6b2abb230b17c2",
      "slice": "unseen",
      "misses": [
        {
          "v4_rank": 9,
          "in_pool": true,
          "score": 3,
          "scored_rank": 14
        }
      ]
    }
  ]
}
```

Symmetric audit preparation: `docs/track5/E33_SYMMETRIC_AUDIT_SAMPLE.md` contains 12 blinded queries and 48 candidate slots (four healthy regression queries plus eight deterministic unseen rescue disagreements). Selection prioritizes candidates near the decision boundary and balances both sides when possible; all excerpts use the same deterministic query-term window, about 450 characters. Candidate origin, rank, IDs and private reverse mapping are withheld from the sheet and registry. Private key only in `tmp/track5_e33/e33_sample_key.json`; original `disagreement_key.json` hash verified unchanged. No API calls or Golden edits.

### E3.3 symmetric human audit closeout — MIXED

Amir Shahbazi, 2026-12-21, commit `20f0abb`. Of 12 queries and 48 candidates, 11 queries and 44 non-v1-gold candidates were scorable. Q08 was excluded from this audit as `UNDERSPECIFIED_QUERY` (N=80 unseen, Rescue). Relevant means Direct + Support.

| Top-10 origin | n | Direct | Support | Irrelevant | Relevant |
|---|---:|---:|---:|---:|---:|
| Frozen V4 only | 21 | 2 | 11 | 8 (38.1%) | 61.9% |
| E3.3 Raw only | 23 | 6 | 14 | 3 (13.0%) | 87.0% |

The four sampled V4-Top5 healthy regressions were Q06 `REAL_LABEL_GAP` and Q02/Q05/Q12 `AMBIGUOUS`. The displaced v1 gold chunks were unshown in all four cases and present in RR-100. Q06 included a promoted, unlabeled Direct chunk.

NB24/C017 overlap was 10 exact pairs, all scorable. In NB24 column order SUFFICIENT / PARTIAL / NONE, the human Direct row was 2 / 0 / 0, Support 3 / 1 / 1, and Irrelevant 0 / 0 / 3. Agreement was 6/10 (60%) on the three-way labels and 9/10 (90%) after binarizing Direct + Support versus Irrelevant and SUFFICIENT + PARTIAL versus NONE. Both human Direct judgments were SUFFICIENT and all three human Irrelevant judgments were NONE. Three of the four mismatches were human Support versus NB24 SUFFICIENT.

The small, selected disagreement sample measures relevance within this sample. Its results cannot establish whole-cohort recall or resolve the three ambiguous regressions. Ad-hoc manual labeling on N=100 is closed to limit overfitting and reviewer time. Future qualitative checks use automated hygiene flags, an optional cross-family secondary judge tagged `LLM-judged`, and a tiny final sign-off at release. Secondary model judgments do not enter human gold or frozen v1 qrels.

### EXPLORATORY — must be validated untouched on N=297

Replay the saved RR-100 score receipts with the gold sets fixed. For a Top5 or Top7 anchor, retain that V4 prefix, fill in descending Gemini score order, then backfill any vacancies in frozen order. Deduplicate in that order and take ten. Equal scores use the full V4 rank followed by RR position, exactly as in the cached score merge. Only accepted saved scores are eligible for scored fill. Removing the cutoff eliminates threshold-induced reordering of the fallback, while protecting a longer prefix does not guarantee gold preservation. The two comparison fusions use reciprocal ranks with constant 60 and V4:Gemini weights of 1:1 and 2:1 over the union of the full V4 ranking and Gemini's cached ranking. Missing ranks contribute zero. Break fusion ties by full V4 rank, then Gemini rank.

Each cell reports Overall R@10 / Healthy / Rescue / MRR@10 as percentages, followed by Healthy Preserved. Rescue means Frozen V4 Recall@10 < 1.

| Ranking | N=20 reused | N=80 unseen | N=100 full |
|---|---|---|---|
| Frozen V4 | 64.5000 / 100.0000 / 29.0000 / 60.9167 / 10/10 | 75.0000 / 100.0000 / 35.4839 / 63.8938 / 49/49 | 72.9000 / 100.0000 / 33.9024 / 63.2984 / 59/59 |
| V4-Top5 + score fill | 71.1667 / 95.0000 / 47.3333 / 62.3115 / 9/10 | 76.2500 / 96.9388 / 43.5484 / 64.0362 / 46/49 | 75.2333 / 96.6102 / 44.4715 / 63.6913 / 55/59 |
| V4-Top7 + score fill | 69.5000 / 95.0000 / 44.0000 / 62.0972 / 9/10 | 77.9167 / 98.9796 / 44.6237 / 64.0188 / 48/49 | 76.2333 / 98.3051 / 44.4715 / 63.6345 / 57/59 |
| RRF 1:1 | 66.0000 / 100.0000 / 32.0000 / 68.1448 / 10/10 | 73.1250 / 97.9592 / 33.8710 / 65.6369 / 47/49 | 71.7000 / 98.3051 / 33.4146 / 66.1385 / 57/59 |
| RRF 2:1 | 66.0000 / 100.0000 / 32.0000 / 65.5198 / 10/10 | 75.2083 / 100.0000 / 36.0215 / 63.6925 / 49/49 | 73.3667 / 100.0000 / 35.0407 / 64.0579 / 59/59 |

### N=297 holdout plan — scoring pending

The locked N=299 trace matches the frozen comparator's 299 remaining rows in order. Exclude exactly `golden_v2_candidate_1256f0208893f7e022c4e481` and `golden_v2_candidate_1668700fe05e5ac3f90a75f6`. Both have the exact same question text as N=100's `golden_v2_candidate_01a767445da0a5860422cdd9` and are the only N=299 rows with an exact N=100 question-text match. The remaining 297 unique IDs are disjoint from N=100. Keep their order, including all 152 baseline-healthy and 145 rescue queries, frozen for paired scoring.

RR interleaves E5, BM25 and BGE-M3. The `v4_anchored` pool starts with the frozen Top30, then interleaves BGE-M3, E5 and BM25. N=100 RR-100 candidate lists match the E3.3 cache exactly. Pool healthy preservation means all v1 gold is in the candidate pool for a baseline-healthy query. The overlap denominator is the number of slots in each proposed pool, counted separately per query. N=297 E5/BM25 and V4 traces are available, but none of the saved BGE-M3 rank caches covers any of the 297 IDs. All three N=297 pool metrics are therefore unmeasured. Generate BGE-M3 query ranks locally against the pinned passage vectors with the same encoder and contract before authorized scoring.

| Pool | N=100 coverage / healthy retained | N=100 overlap with cached RR-100 | N=297 prompt / completion estimate | N=297 est. toman | Batch median / p95 s | Query median / p95 s |
|---|---|---|---:|---:|---:|---:|
| RR-100 | 87.67% / 59/59 | 100.00% (10,000/10,000) | 11,741,297 / 175,093 | 398,133.408 | 8.00 / 18.44 | 11.88 / 24.79 |
| V4-anchored K=60 | 85.83% / 59/59 | 96.77% (5,806/6,000) | 7,100,209 / 105,056 | 240,653.856 | 4.82 / 10.93 | 7.29 / 15.03 |
| V4-anchored K=80 | 86.67% / 59/59 | 97.55% (7,804/8,000) | 9,437,251 / 140,074 | 319,921.504 | 6.36 / 14.57 | 9.69 / 19.44 |

Estimates use the 80 fresh E3.3 queries, all 328 attempts, four concurrent stratified batches of 25/15/20 rows for K=100/60/80, and rates of 32,000/128,000 toman per million prompt/completion tokens. For smaller pools, scale each batch's prompt tokens and latency by the counterfactual-to-RR serialized request byte ratio using the actual N=80 query and chunk texts. Scale completion tokens by row count. Extrapolate mean token usage to 297 queries and round to whole tokens. Batch latency includes retries. Query latency is the maximum of the four batch times. The linear latency estimate assumes unchanged retry behavior and no fixed overhead; actual gateway latency may be closer to RR-100. There is no N=297 usage, and candidate overlap conveys neither score-cache reuse for a different request nor a billing credit.

Freeze one challenger for N=297 based on N=100 only: RR-100 with V4-Top7 and descending score fill, without a threshold. It had the best unseen recall of the replayed arms (+2.92 points) and lost one healthy query on N=80 and two on N=100, within the E3.3 drop allowance. RR-100 retains the largest v1 pool coverage of these three options. Keep V4 as the paired comparator. Before scoring, pin the pool, ranker, prompt, model, batch/retry contract, exclusions, and hygiene rule. The exploratory results do not resolve the latency gate or promote the challenger.

Report strict Golden v1 paired totals for all 297 queries, including R@10, healthy/rescue recall, MRR@10, healthy preserved and individual drops, pool coverage, invalid responses, retries and HTTP errors, token totals, estimated cost and batch/query latency. Apply a frozen, offline query-text flag for standalone fragments, unbound references to previous material and missing referents. Report `self-contained` and `context-dependent` diagnostic strata with their denominators and keep the raw 297-query table primary so flag errors cannot hide misses. If separately authorized, run a small, predetermined symmetric disagreement sample through an independent LLM family, report provenance and agreement as `LLM-judged`, and keep it outside v1 metrics and human gold. Reserve the only human sign-off for release.

Offline closeout verification: all 17 Frozen V4 hashes match. The pinned Golden v1 byte digest matches HEAD and the working copy. Zero API calls.

## E3.4 — N=297 untouched holdout PASS

The preregistered primary arm was RR-100 + V4-Top7 with threshold-free descending Gemini score fill and the frozen V4 tie-break. All 297 results and 1,221 HTTP 200 attempt receipts were replayed against strict Golden v1. The archived HTTP 504 accounted for the remaining attempt. Recomputed results match `tmp/track5_e34/summary.json` and the final report in `tmp/track5_e34_rest_120_296.log`. Both previously pinned exact-text duplicates were excluded. The baseline has 152 healthy and 145 rescue queries, and RR-100 pool recall is 85.712282%, preserving all 152 healthy queries at the pool stage.

| Preregistered gate | Result | Verdict |
|---|---|---|
| Invalid ≤5% | 9/297 (3.03%) | PASS |
| Zero blocking HTTP 429s | 0 | PASS |
| Primary overall Recall@10 > Frozen V4 | 72.425044% vs 67.534873% | PASS |
| Primary healthy drops ≤2% | 2/152 (1.32%), maximum 3 | PASS |
| Primary MRR@10 ≥ Frozen V4 | 70.301026% vs 69.852092% | PASS |

| Arm | Overall R@10 | Healthy R@10 | Rescue R@10 | MRR@10 | Healthy preserved |
|---|---:|---:|---:|---:|---:|
| Frozen V4 | 67.534873% | 100.000000% | 33.502463% | 69.852092% | 152/152 |
| V4-Top7 score fill (primary) | 72.425044% | 99.342105% | 44.208539% | 70.301026% | 150/152 |
| V4-Top5 score fill | 72.829084% | 98.355263% | 46.070608% | 70.392149% | 148/152 |
| Raw K=0 | 71.108706% | 94.188596% | 46.914614% | 70.378120% | 138/152 |
| RRF V4:Gemini 2:1 | 69.555075% | 99.342105% | 38.330049% | 71.432580% | 151/152 |
| Simulated V4-anchored K=60 | 72.501203% | 99.342105% | 44.364532% | 70.258939% | 150/152 |
| Simulated V4-anchored K=80 | 72.649511% | 99.342105% | 44.668309% | 70.301026% | 150/152 |

API accounting: 1,222 attempts, including 33 additional HTTP 200 attempts over four batches × 297 queries and one archived HTTP 504. Usage was 11,762,825 prompt and 173,586 completion tokens. At 32,000/128,000 toman per million prompt/completion tokens, the known cost was **398,629.408 toman**. The HTTP 504 lacked both usage fields, so `cost_complete: false`. Completed-query critical-path latency was **14.41 s median / 47.92 s p95 / 20.53 s mean** with retries included in the completed receipts. Batch latency was 10.24 s median / 34.30 s p95 / 13.46 s mean. The earlier failed request is in the attempt count and outside the completed-query latency distribution. No latency threshold was preregistered for E3.4.

### N=297 paired statistics

Deltas are candidate minus Frozen V4 in percentage points. The 95% percentile bootstrap uses 10,000 paired query-level resamples, shared across systems and metrics, with NumPy PCG64 seed 340297. The two-sided Wilcoxon signed-rank p-values condition on the nonzero differences and enumerate their sign assignments via rank-sum counts. Equal absolute differences use average ranks. Exact rational metric differences preserve ties. The secondary comparisons are diagnostic with unadjusted p-values. Wilcoxon tests signed ranks, while the bootstrap interval estimates the mean delta.

| Arm | Recall delta [95% CI] | Recall Wilcoxon p | MRR delta [95% CI] | MRR Wilcoxon p |
|---|---:|---:|---:|---:|
| V4-Top7 score fill (primary) | +4.8902 [2.8620, 7.0988] | 2.52633e-6 | +0.4489 [0.2095, 0.7249] | 0.000488281 |
| V4-Top5 score fill | +5.2942 [2.9421, 7.7273] | 1.51415e-5 | +0.5401 [0.1594, 0.9501] | 0.0106983 |
| RRF V4:Gemini 2:1 | +2.0202 [0.5331, 3.6476] | 0.00576782 | +1.5805 [−0.2989, 3.4269] | 0.0189150 |
| Simulated V4-anchored K=60 | +4.9663 [2.9181, 7.1829] | 2.42400e-6 | +0.4068 [0.1767, 0.6631] | 0.000976563 |

### Combined N=397 (descriptive)

Each cell is Overall R@10 / Healthy / Rescue / MRR@10 in percent, then Healthy Preserved. N=100 is the E3.3 development replay. N=297 is the E3.4 holdout. The pooled column weights literal per-query metrics, including 211 healthy and 186 rescue queries. The combined column has no holdout gate or paired test.

| Arm | N=100 development | N=297 holdout | N=397 query-weighted |
|---|---|---|---|
| Frozen V4 | 72.900000 / 100.000000 / 33.902439 / 63.298413 / 59/59 | 67.534873 / 100.000000 / 33.502463 / 69.852092 / 152/152 | 68.886290 / 100.000000 / 33.590630 / 68.201291 / 211/211 |
| V4-Top7 score fill | 76.233333 / 98.305085 / 44.471545 / 63.634524 / 57/59 | 72.425044 / 99.342105 / 44.208539 / 70.301026 / 150/152 | 73.384311 / 99.052133 / 44.266513 / 68.621806 / 207/211 |
| V4-Top5 score fill | 75.233333 / 96.610169 / 44.471545 / 63.691270 / 55/59 | 72.829084 / 98.355263 / 46.070608 / 70.392149 / 148/152 | 73.434689 / 97.867299 / 45.718126 / 68.704270 / 203/211 |
| Raw K=0 | 72.366667 / 94.915254 / 39.918699 / 65.125000 / 54/59 | 71.108706 / 94.188596 / 46.914614 / 70.378120 / 138/152 | 71.425573 / 94.391785 / 45.372504 / 69.054916 / 192/211 |

### DIAGNOSTIC SIMULATION — V4-anchored pool depth

Preserve the V4 Top7, then fill by the cached RR-100 score ranking restricted to each anchored pool. Use the same frozen backfill. The overlap denominator is all N×K anchored slots. Anchored candidates outside the scored intersection receive no score. Project usage from matching E3.4 batch receipts, including parse retries, by scaling prompt tokens by serialized request bytes and completion tokens by row count. The HTTP 504 has no usage to project. These are counterfactual costs and rankings from cached scores, with actual standalone ranking and latency pending.

| K | Recall@10 | MRR@10 | Healthy preserved | RR-100 overlap | Projected prompt / completion tokens | Projected toman |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 70.817701% | 70.132676% | 151/152 | 93.23% (8,307/8,910) | 3,685,753 / 52,116 | 124,614.944 |
| 40 | 72.304794% | 70.292609% | 151/152 | 94.92% (11,277/11,880) | 4,828,641 / 69,434 | 163,404.064 |
| 60 | 72.501203% | 70.258939% | 150/152 | 96.62% (17,217/17,820) | 7,143,352 / 104,152 | 241,918.720 |
| 80 | 72.649511% | 70.301026% | 150/152 | 97.45% (23,155/23,760) | 9,463,592 / 138,869 | 320,610.176 |
| 100 | 72.593394% | 70.301026% | 150/152 | 95.74% (28,435/29,700) | 11,776,006 / 173,586 | 399,051.200 |

Raw V4 model scores and margins are absent from the saved trace. Two rank-only skip checks reverted the eligible queries to Frozen V4 while retaining the primary arm for all others. Quota/character Top-1 agreement would skip 119 queries and lower cohort Recall@10 by 0.841751 points. Dense/BM25 Top-1 agreement would skip 85 and lower it by 1.010101 points. Neither proxy supports a recall-safe skip rule on this replay.

- `golden_v2_candidate_1ab8dbf9c52f1166bd8a8834`: dropped V4 rank-9 gold scored 4. The sole newcomer was V4 rank 21, scored 7, at primary rank 10.
- `golden_v2_candidate_1f2fc1697b62a8195ad8b050`: dropped V4 rank-8 gold scored 2. The three newcomers had V4 ranks 17/117/177 and scored 8/8/7 at primary ranks 8/9/10.
- The frozen hygiene rule flags E3.3 Q08 («چه چیزی می‌تواند اتفاق بیفتد؟»), which is absent from N=297. It flags 0/297 and misses context-dependent patterns such as «گام دوم چیست؟». The full total and heuristic self-contained total therefore coincide. The frozen heuristic remains as preregistered and does not establish semantic self-containment.

Close Track 5 after a standalone K=60 validation of quality, latency and cost. Its cached simulation preserves the primary arm's 150/152 healthy results and projects 39.3% lower known cost. Treat any repeat on these 297 queries as a standalone configuration check on an already observed cohort. This closeout used zero API or network calls and verified all 17 Frozen V4 hashes and the pinned Golden v1 byte hash. No manual review sheets were generated.

## E3.5 — K=40 standalone stratified-60 technical PASS

The fixed smoke cohort contains 31 healthy and 29 rescue queries from the already observed N=297. All 60 results, 124 HTTP 200 attempt receipts, five archived transport errors and the final six progress lines match the recomputed report in `tmp/track5_e35_k40/summary_n60.json` and `tmp/track5_e35_k40_rest6.log`. The two technical gates passed with 0/60 invalid and zero blocking HTTP 429s. The 129 attempts include four parser retries, four HTTP 504s and one network error. Usage totals were 964,378 prompt and 14,258 completion tokens, for **32,685.120 toman** at 32,000/128,000 per million tokens. All five transport errors lacked usage, so `cost_complete: false`.

| Same 60 queries | Recall@10 | MRR@10 | Healthy preserved |
|---|---:|---:|---:|
| Frozen V4 | 72.333333% | 77.333333% | 31/31 |
| E3.4 cached K=40 simulation | 77.472222% | 77.541667% | 31/31 |
| E3.5 standalone K=40 | 74.500000% | 77.518519% | 31/31 |

Standalone completed-query latency, including parse retries, was **9.25 s median / 19.09 s p95 / 10.34 s mean**, versus 13.85 / 47.81 / 21.71 s for E3.4 on the same IDs. The full E3.4 reference was 14.41 / 47.92 / 20.53 s. Standalone matched the simulator's full ranking exactly on 3/60 queries. Spearman was 0.772866 across 2,276 matched scores and 0.570505 averaged over the 60 per-query coefficients.

### Paired statistics on the smoke cohort

Deltas compare standalone with the named reference in percentage points. The percentile bootstrap uses 10,000 paired query draws and NumPy PCG64 seed 3504060. Two-sided exact Wilcoxon signed-rank p-values condition on nonzero differences and average tied absolute ranks.

| Metric and reference | Delta | 95% CI | Wilcoxon p | Win / tie / loss |
|---|---:|---|---:|---|
| R@10 vs Frozen V4 | +2.1667 | [−0.3333, +5.5000] | 0.25 | 3 / 56 / 1 |
| R@10 vs cached simulation | −2.9722 | [−7.5556, +0.7778] | 0.25 | 1 / 54 / 5 |
| MRR@10 vs Frozen V4 | +0.1852 | [0.0000, +0.5556] | 1.00 | 1 / 59 / 0 |
| MRR@10 vs cached simulation | −0.0231 | [−0.6250, +0.5556] | 1.00 | 1 / 58 / 1 |

Three of the five recall losses were at zero-based indices 39, 44 and 52. The inclusive 39–53 window was 0 / 12 / 3 and contributed −2.9167 points to the full 60-query mean. Both recall intervals span zero.

### Batch and loss diagnostics

The shared scorer splits by stride using `pool[i::count]`. All 60 saved mappings verify alternating zero-based positions with no shuffle. Matched values below compare each question–chunk pair against its accepted E3.4 score.

| Batch | Slice | E3.5 all mean / median | Matched n | E3.5 matched mean / median | E3.4 matched mean / median | Matched mean shift | Lost gold |
|---|---|---|---:|---|---|---:|---:|
| 1 | `pool[0::2]` | 3.0925 / 2 | 1,141 | 3.1323 / 2 | 3.2165 / 2 | −0.0841 | 3 |
| 2 | `pool[1::2]` | 3.2483 / 2 | 1,135 | 3.2476 / 2 | 2.9366 / 1 | +0.3110 | 2 |

The per-query mean shift was 0.4180 score points greater in Batch 2 than Batch 1 (paired bootstrap 95% CI [0.0490, 0.8227]). Eight of the ten new non-gold fills on loss queries came from Batch 2. All ten were in RR-100, including two with no accepted E3.4 score. The K=40 population had 104/2,400 (4.33%) slots outside RR-100 and another 20 inside RR-100 without an accepted cached score. None of the outside-pool chunks produced these losses. Three lost gold chunks scored strictly below the cutoff and two tied it.

| Zero-based index | Query ID prefix | Lost gold batch | E3.4 → E3.5 gold score | E3.5 fills at ranks 8–10 (batch:score) | Gold in RR-100 |
|---:|---|---|---|---|---|
| 25 | `152b0500` | B1 | 9 → 7 | B2:9, B1:8, B2:8 | Yes |
| 34 | `1b988666` | B2 | 10 → 10 | B2:10, B2:10, B2:10 | Yes |
| 39 | `1d513381` | B1 | 9 → 8 | B2:10, B2:9, B2:9 | Yes |
| 44 | `1f5b2257` | B1 | 10 → 1 | B2:9, B2:9, B2:9 | Yes |
| 52 | `213fc4b1` | B2 | 6 → 2 | B1:3, B1:3, B2:2 | Yes |

**Diagnosis:** `BATCH_CALIBRATION_BIAS` describes the measured batch asymmetry. This run cannot isolate batch assignment causally from changes in prompt context and model outputs. On fixed common scored membership, substituting standalone scores accounted for −2.1389 points. Admitting the standalone-only scores accounted for the remaining −0.8333 points in that order of replay. Switching the cached tie order to the K=40 pool order alone changed recall on zero queries. Integer ties still decided two of the observed cutoffs.

**Next step:** Compare standalone K=60 on the same fixed 60 IDs before considering expansion. Both pools use 20 chunks per batch. This comparison checks the standalone quality, latency and cost trade-off on an observed cohort. All 17 Frozen V4 hashes and the Golden v1 byte hash matched. This closeout used zero API or network calls and generated no manual review sheets.

## E3.6 — K=37 fill-only 1×30 stratified-60 technical PASS, expansion FAIL

The E3.6 plan and all 60 results were replayed against the 64 saved attempt receipts. The recomputed report matches `tmp/track5_e36_k37/summary_n60.json` byte for byte. The ordered IDs are exactly the E3.5 smoke cohort (31 healthy and 29 rescue), drawn from the already observed N=297. The seven locked V4 chunks were excluded from the one-batch scoring payload. Technical status was `PASS` with `invalid_at_most_5_percent=true` and `zero_blocking_429=true`. The expansion gate failed on recall, so the K=37 full N=297 run is closed.

| Technical metric | E3.6 result |
|---|---|
| Completed | 60/60 |
| Attempts | 64 HTTP 200, including four parser retries |
| HTTP 429 / other transport errors / transport retries | 0 / 0 / 0, with 0 s backoff |
| Invalid output on final attempt | 2/60 (3.3333%) |
| Accepted overlap with E3.5 K=40 | 1,740/1,800 eligible scores |
| Prompt / completion usage | 741,765 / 11,224 tokens |
| Known cost | 25,173.152 toman, or 419.553 toman/query at 32,000/128,000 per million tokens |
| Usage completeness | `cost_complete: true`, with 0 attempts missing either token field |

Each invalid query lacked all 30 scores and fell back to the frozen V4 tail. `0a0df2d3` ended in `invalid_json` after an `invalid_score` retry trigger. `155a06a7` returned quoted numeric strings and failed `invalid_score` twice. Two `duplicate_index` retries recovered. Neither invalid query was among the five recall losses versus cached K=37.

| Same 60 IDs, query time (s) | Median | p95 | Mean |
|---|---:|---:|---:|
| E3.4 RR-100 | 13.849828 | 47.808437 | 21.710272 |
| E3.5 standalone K=40 | 9.247342 | 19.087664 | 10.338017 |
| E3.6 standalone K=37 | 8.834485 | 23.940169 | 10.056635 |
| E3.6 − E3.4 | −5.015343 | −23.868268 | −11.653637 |
| E3.6 − E3.5 | −0.412857 | +4.852505 | −0.281383 |

| Same 60 IDs | R@10 | MRR@10 | Healthy preserved | E3.6 recall win / tie / loss |
|---|---:|---:|---:|---|
| Frozen V4 | 72.333333% | 77.333333% | 31/31 | 3 / 56 / 1 |
| E3.4 cached K=37 simulation | 78.305556% | 77.708333% | 31/31 | 0 / 55 / 5 |
| E3.5 standalone K=40 | 74.500000% | 77.518519% | 31/31 | 1 / 58 / 1 |
| E3.6 standalone K=37 | 74.500000% | 77.333333% | 31/31 | — |

E3.6 improved recall by +2.166667 points versus Frozen V4, missed cached K=37 by −3.805556 points, and tied E3.5 on recall. Pooled / mean query Spearman was 0.746973 / 0.529965 versus E3.4 (1,629 common scores, 43 usable within-query coefficients), and 0.739966 / 0.633243 versus E3.5 (1,740 common scores, 43 usable within-query coefficients).

### E3.6 recall change traces

Scores and fills are in E3.4 cached K=37 / E3.5 standalone K=40 / E3.6 standalone K=37 order. None of the six E3.6 responses had a parser error. All focal gold chunks were scored in all three stages.

| Query ID prefix | Gold score chain | Fill scores at ranks 8–10 (E3.4 / E3.5 / E3.6) | Parser evidence and ranking change |
|---|---|---|---|
| `10bcd1e3` | 6 → 8 → 6 | 8/8/6 · 8/8/8 · 7/7/7 | E3.5 recovered a `wrong_count` retry. E3.6 valid; three score-7 competitors displaced the gold. |
| `152b0500` | 9 → 7 → 4 | 9/9/9 · 9/8/8 · 7/6/6 | No parser errors. Gold fell below the fill cutoff again. |
| `1b988666` | 10 → 10 → 10 | 10/10/10 · 10/10/10 · 10/10/10 | No parser errors. The full V4 tie-break favored three earlier V4 ranks in E3.6. |
| `1f5b2257` | 10 → 1 → 8 | 10/9/9 · 9/9/9 · 9/9/9 | E3.4 had a batch failure (`invalid_score`, then `duplicate_index)). E3.6 gold recovered to 8, below three 9s. |
| `213fc4b1` | 6 → 2 → 0 | 6/5/4 · 3/3/2 · 0/0/0 | No parser errors. Three zero-scored non-gold chunks won the V4 tie-break. |
| `1d513381` | 9 → 8 → 8 | 10/9/9 · 10/9/9 · 9/8/7 | E3.4 had a batch failure (two `duplicate_index` errors). E3.6 restored gold at rank 9 as the fill cutoff fell to 7. |

### Track 5 Final Closeout Table

| Configuration | Evaluation scope | R@10 vs V4 / cached simulation | Healthy preserved | Query median | Known API toman/query | Decision |
|---|---|---|---:|---:|---:|---|
| Frozen V4 | N=297 / same 60 IDs | 67.534873% / 72.333333% | 152/152 / 31/31 | Existing production baseline | 0 incremental Gemini cost | Default |
| E3.4 RR-100 + V4-Top7 | Untouched N=297 | 72.425044% vs 67.534873%, +4.890172 pp, Wilcoxon p=2.52633e-6 | 150/152 | 14.41 s | 1,342.187 | 5/5 PASS |
| E3.5 K=40 · 2×20 | Standalone, fixed 60 | 74.500000% vs 72.333333% / 77.472222% | 31/31 | 9.25 s | 544.752 | Technical PASS |
| E3.6 K=37 · 1×30 fill-only | Standalone, fixed 60 | 74.500000% vs 72.333333% / 78.305556% | 31/31 | 8.83 s | 419.553 | Technical PASS, expansion FAIL |

Shrinking the anchored pool concentrated likely hard negatives. On the shared 60 IDs, the share of scored non-v1-gold fill chunks rated ≥7 by the cached E3.4 scorer increased from 700/5,518 (12.69%) in RR-100 to 303/1,670 (18.14%) in K=37. This is a competition proxy because non-v1-gold chunks can still be relevant. The scorer assigns individual scores in a shared list prompt, so changing the list can shift calibration even with zero cross-batch drift. Cached RR-100 sub-pool simulations overestimated standalone recall by **2.97 pp in E3.5 and 3.81 pp in E3.6**. The density shift and paired score changes support recalibration as an explanation. The replay does not isolate a causal contribution from density, membership or response variability.

Track 5 usage-priced Gemini spend is **635,767.040 toman** (E3.2 72,038.048 + E3.3 fresh queries 107,241.312 + E3.4 398,629.408 + E3.5 32,685.120 + E3.6 25,173.152). E3.3's reused E3.2g pilot adds zero. E3.2b DeepSeek adds an estimated **35,399.626 toman** at its documented historical tariff, for **671,166.666 toman** combined. These are known usage and tariff estimates. Unreported attempt usage is excluded, and the total is not an invoice.

- **Option A — default for ragfinance.ir.** Keep Frozen V4 for the fast, low-cost path until a local cross-encoder or a confirmed latency budget supports a change.
- **Option B — opt-in deep retrieval.** Offer RR-100 + Top7 for high-value queries where the validated recall uplift justifies its latency and cost. K=37 is the lower-cost standalone candidate and remains limited to the tested smoke scope after failing expansion.

This supersedes the earlier suggestion to expand standalone testing. No K=37 N=297 expansion is planned. The closeout used zero API/network calls, and all 17 Frozen V4 hashes and the Golden v1 byte hash matched.

## E4.2a — BGE reranker v2-m3 FP32, fixed N=100 stratified-20

Replayed all 20 finite-logit receipts in `tmp/track5_e42_bge_reranker/n100/cpu-b16-l512-t3/` on the fixed 10 healthy / 10 rescue development IDs. The input and runner digests matched, and the complete rollup matched `tmp/track5_e42_part4.log`. The pointwise scorer scored each unique query–chunk union once. It ran on CPU with three intra-op threads, batch size 16 and max length 512. The mean union was 117.85 pairs/query, latency was 186.752049 s median / 216.235008 s p95 / 184.768664 s mean, and peak process RSS was 2,807.613 MiB. N=297 remained untouched.

Gemini uses the E3.4 threshold-free RR-100 + V4-Top7 rule on the E3.3 N=100 scores, with no E3.4 holdout data used. All 20 query receipts are present and each matches the reused E3.2g pilot receipt. The comparator retains the same top-seven prefix and V4 backfill policy. This is a paired development comparison.

| Arm on the exact same 20 IDs | Recall@10 | MRR@10 | Binary nDCG@10 | Healthy preserved |
|---|---:|---:|---:|---:|
| Frozen V4 | 64.500000% | 60.916667% | 52.975486% | 10/10 |
| Gemini RR-100 + Top7, E3.3 N=100 cache | 69.500000% | 62.097222% | 54.785977% | 9/10 |
| `raw_bge_bm25_k60` | 75.333333% | 72.916667% | 66.550273% | 9/10 |
| `rrf_v4_reranker_1_1`, K=100 | 72.000000% | 69.269841% | 62.590395% | 10/10 |
| `rrf_bge_bm25_reranker_1_1_no_e5_minilm`, K=100 | 72.000000% | 77.666667% | 66.255482% | 9/10 |

Paired win / tie / loss for raw BGE+BM25 K=60:

| Reference | Recall@10 | MRR@10 | nDCG@10 |
|---|---|---|---|
| Frozen V4 | 5 / 13 / 2 | 8 / 11 / 1 | 13 / 5 / 2 |
| Gemini Top7 | 3 / 17 / 0 | 8 / 12 / 0 | 13 / 7 / 0 |

Full depth replay. Cells contain Recall@10 / MRR@10 / nDCG@10 in percent, then healthy preserved.

| K | Raw RR | Raw BGE+BM25 | V4-Top5 + RR fill | V4-Top7 + RR fill |
|---:|---|---|---|---|
| 40 | 72.000000 / 72.083333 / 64.974266 / 9/10 | 72.000000 / 72.083333 / 64.974266 / 9/10 | 72.000000 / 61.964286 / 56.106930 / 9/10 | 70.333333 / 61.597222 / 55.040980 / 9/10 |
| 60 | 75.333333 / 72.797619 / 66.462732 / 9/10 | 75.333333 / 72.916667 / 66.550273 / 9/10 | 75.333333 / 62.678571 / 57.595396 / 9/10 | 72.000000 / 62.152778 / 55.747315 / 9/10 |
| 80 | 75.333333 / 72.797619 / 66.462732 / 9/10 | 75.333333 / 72.500000 / 66.203656 / 9/10 | 75.333333 / 62.678571 / 57.595396 / 9/10 | 72.000000 / 62.152778 / 55.747315 / 9/10 |
| 100 | 75.333333 / 72.380952 / 66.116115 / 9/10 | 75.333333 / 72.130952 / 65.896996 / 9/10 | 75.333333 / 62.589286 / 57.506054 / 9/10 | 72.000000 / 62.097222 / 55.687489 / 9/10 |

Full K=100 V4:reranker RRF 1:2 gave 69.500000% Recall@10, 69.125000% MRR@10, 62.629756% nDCG@10 and 10/10 healthy. RRF uses constant 60.

**Healthy drop:** `00bb65ab` has two gold chunks. The displaced one was Frozen V4 rank 8, BGE-M3+BM25 rank 14, and raw K=60 rank 13 with logit −0.9633985 versus the rank-10 cutoff of −0.4210827. The other gold stayed at raw rank 1. V4 + RR-100 reranker RRF 1:1 combined ranks 8 and 13 to place the displaced gold at rank 9, preserving both gold chunks and 10/10 healthy overall.

Zero-E5/MiniLM RRF on the BGE+BM25 K=60 prefix reached 72.000000% Recall@10 and 9/10 healthy for every weight tested. At 1:1, MRR/nDCG were 77.666667% / 66.255482%. At 1:2 they were 74.583333% / 64.186369%, and at 1:3 they were 74.583333% / 64.433028%. Neither heavier weight restored the lost gold or retained raw K=60's 75.333333% recall.

ONNX INT8 readiness (local imports only): `onnxruntime` 1.16.3 imports. `onnx` is absent, so `onnxruntime.quantization`, `quantize_dynamic`, `QuantType.QInt8` and `QuantType.QUInt8` could not be imported. Repo and tmp share 77.396 GB free, above the approximately 2.2 GB FP32 plus 0.6 GB INT8 planning sizes. No download, export, quantization or network/API call was made. All 17 Frozen V4 hashes and the Golden v1 byte hash matched.

## E4.2b — ONNX INT8, fixed N=100 stratified-20 parity PASS

All 20 INT8 receipts and 20 FP32 references match the exact E4.2a development IDs (10 healthy, 10 rescue). The cached rollup matches `tmp/track5_e42b_part2.log`. ONNX opset 17, ONNX Runtime 1.16.3 CPUExecutionProvider, three intra-op threads, one inter-op thread, batch size 16, context cap 512, and PyTorch-free inference. Dynamic QUInt8 quantized 146 MatMuls. The 1,362.954 MB INT8 artifact includes its external weights. The independently stored FP32 graph is 2,271.580 MB with sidecars.

| Arm on the exact same 20 development queries | Recall@10 | MRR@10 | Binary nDCG@10 | Healthy preserved |
|---|---:|---:|---:|---:|
| Frozen V4 | 64.500000% | 60.916667% | 52.975486% | 10/10 |
| Gemini E3.4 Top7 rule, E3.3 N=100 scores | 69.500000% | 62.097222% | 54.785977% | 9/10 |
| FP32 BGE+BM25 K=40 | 72.000000% | 72.083333% | 64.974266% | 9/10 |
| FP32 BGE+BM25 K=60 | 75.333333% | 72.916667% | 66.550273% | 9/10 |
| INT8 BGE+BM25 K=40 | 73.666667% | 78.333333% | 70.210404% | 9/10 |
| INT8 BGE+BM25 K=60 | 77.000000% | 79.333333% | 71.830243% | 9/10 |

K=40 is a prefix replay of logits from the same BGE+BM25 1:1 K=60 pool. No additional inference was needed. INT8 K=60 recall win/tie/loss was 5/13/2 vs V4, 4/16/0 vs Gemini, and 1/19/0 vs FP32. At K=40, these counts were 4/14/2, 3/16/1, and 1/19/0, respectively, with same-depth FP32 for the last comparison. The only K=60 recall change was `00d44427`: INT8 moved one gold chunk from FP32 rank 13 to rank 10, raising the query from 2/3 to 3/3 and the cohort mean by 1.666667 points.

Across 1,200 paired K=60 scores, Pearson was 0.99815395, Spearman 0.99796031, max absolute logit difference 1.12263012 and mean absolute difference 0.20607906. Mean Top-10 set overlap was 9.10/10, with identical order on 1/20. Measured INT8 query latency was 77.393302 s median / 90.742875 s p95 / 76.988232 s mean. The cached FP32 timings scaled from the full union to 60 pairs give 94.540246 / 107.126215 / 94.011753 s and an estimated 1.2211× mean speedup. Peak process RSS was 1,603.801 MiB against 2,807.613 MiB for the prior FP32 run. This is a fixed development-cohort parity check.

Full N=100 mode now keeps standalone Recall@10, MRR@10, nDCG@10, healthy preservation and paired wins/ties/losses versus Frozen V4 and cached Gemini at both depths for all completed IDs. FP32 parity is restricted to intersecting receipts. The compatible-plan check preserves the original 20 INT8 results byte for byte. Offline full-scope dry run verified 20 reused / 80 remaining / zero model loads and zero inference. The new-query limit skips cached IDs even when they are interleaved in the cohort. All six tests passed. No N=297 outputs or network/API calls.

The FP32 ONNX directory can be removed for INT8-only scoring and parity replay. The quantized graph references only its own external weights, and parity uses the cached PyTorch FP32 JSON receipts. Re-export FP32 before re-quantization or the exporter's smoke workflow. The directory was retained during this check. All 17 Frozen V4 hashes and the Golden v1 byte hash matched.

## E4.2b — ONNX INT8, full N=100 development replay and V5 candidate lock

All 100 INT8 K=60 receipts matched the pinned N=100 job plan and the standalone rollup in `tmp/track5_e42b_n100_p5.log`. Results use strict Golden v1. Gemini coverage is 100/100 using the E3.4 Top7 rule on E3.3 N=100 cached scores. FP32 logit parity remains scoped to the 20 paired development IDs above. The original PyTorch-free ONNX Runtime CPU run used three intra-op threads, batch size 16 and max length 512. Scoring latency was 69.47 s median / 84.02 s p95 / 70.58 s mean per query and peak process RSS was 1,615.9 MiB. The replay used zero model inference and zero API/network calls. N=297 remained untouched.

| Arm | Recall@10 | MRR@10 | Binary nDCG@10 | Healthy preserved | Recall W/T/L vs V4 | Recall W/T/L vs Gemini |
|---|---:|---:|---:|---:|---:|---:|
| Frozen V4 | 72.900000% | 63.298413% | 58.851751% | 59/59 | 0/100/0 | 3/88/9 |
| Gemini RR-100 + V4-Top7 | 76.233333% | 63.634524% | 60.030471% | 57/59 | 9/88/3 | 0/100/0 |
| Raw INT8 K=60 | 76.233333% | 74.083333% | 67.165182% | 56/59 | 9/87/4 | 6/90/4 |
| Raw INT8 K=40 | 75.566667% | 73.800000% | 66.858187% | 56/59 | 9/86/5 | 6/88/6 |
| BGE+BM25 : INT8 RRF 1:2, K=60 | 76.066667% | 71.387302% | 65.367254% | 58/59 | 10/86/4 | 7/87/6 |
| BGE+BM25 : INT8 RRF 1:3, K=60 | 77.066667% | 71.770635% | 65.921161% | 58/59 | 9/89/2 | 7/89/4 |
| **BGE+BM25 : INT8 RRF 1:4, K=60** | **77.400000%** | **73.028968%** | **66.991869%** | **58/59** | **10/88/2** | **7/90/3** |
| Frozen V4 : INT8 RRF 1:2, K=60 (reference) | 75.566667% | 71.977381% | 65.552270% | 57/59 | 8/89/3 | 5/90/5 |

All pool and reranking ranks below are one-based. Each raw K=60 loss displaced one gold chunk that V4 had in its top 10. All four were available in K=60 and scored below the INT8 rank-10 cutoff. In the rescue row, the second gold was already outside V4's top 10 and was also available in K=60.

| Query ID prefix | V4 stratum | V4 → INT8 Recall@10 | Dropped gold V4 → BGE+BM25 → INT8 rank | Gold logit vs INT8 rank-10 logit |
|---|---|---|---|---|
| `005d9dad` | Healthy | 100% → 50% | 7 → 6 → 12 | 0.405736 vs 0.965283 |
| `00bb65ab` | Healthy | 100% → 50% | 8 → 14 → 16 | −1.275166 vs −0.542532 |
| `074f4a68` | Rescue | 50% → 0% | 10 → 44 → 23 | 4.160748 vs 4.326087 |
| `086b108f` | Healthy | 100% → 50% | 9 → 5 → 11 | −5.430033 vs −5.044760 |

**Lock for unseen evaluation.** Build BGE-M3 + BM25 with 1:1 RRF at constant 60, keep the first 60 candidates and score all 60 with ONNX INT8. Rank logits descending with hybrid pool order breaking ties, then fuse the hybrid and INT8 ranks with `1/(60 + hybrid_rank) + 4/(60 + INT8_rank)`. Use chunk ID for final fusion ties and return the top 10. The V4 reference fuses the available Frozen V4 order with the same K=60 INT8 list. The locked V5 candidate uses zero E5-small and zero MiniLM. It gained 1.17 pp Recall@10 over raw K=60 and restored two of the three healthy drops. `00bb65ab` remains the healthy drop. The V4-assisted reference scored 1.83 pp lower Recall@10 and preserved one fewer healthy query than the V5 lock on this development set. Measure actual end-to-end p95 and RSS on the cloud AVX2 P7-A target and validate the locked recipe on unseen N=297 before any production decision. All 17 Frozen V4 file hashes and the Golden v1 byte hash matched.
