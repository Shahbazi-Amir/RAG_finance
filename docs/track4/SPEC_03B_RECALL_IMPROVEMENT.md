# SPEC-03B — Retrieval root causes and recall lift

The analysis uses the frozen first 100 Development queries. The N=399 snapshot contains these 100. Exclude them when using its remainder for out-of-sample validation.

## Root-cause breakdown

Pre-rerank Top10 missed at least one relevant chunk on 46/100 queries. Final Top10 missed at least one on 41/100. The two sets overlap on 40/41 final-miss queries. At chunk level, 62/63 final missing chunks were already absent from pre-rerank Top10 for the same questions.

| Observable location of missed gold chunk | Queries (of 46) | Chunk–query misses |
|---|---:|---:|
| In Hybrid100 at rank 11–100 | 29 (63.04%) | 40 |
| In a channel Top100, outside fused Hybrid100 | 5 (10.87%) | 5 |
| Outside both channel Top100s | 21 (45.65%) | 30 |

Among 75 missing pre-rerank chunk–query pairs, 36 were in Dense Top100 and 31 in Sparse Top100. 38/46 queries had multiple gold chunks, and 7 missing pairs shared no terms under the diagnostic normalization.

A query can occur in multiple rows. Dense ranks are measured through rank 150 and Sparse ranks cover positive BM25 scores. The audit resolves questions and gold via frozen qrels and reports evidence locations and text hashes. Lexical overlap, ZWNJ and Arabic letter flags are correlates. This experiment does not infer a counterfactual ranking from those flags alone.

## Orthography

| Exact token | Occurrences in indexed chunks | Indexed chunks | Locked questions | Locked gold chunks containing token |
|---|---:|---:|---:|---:|
| واریس | 1 | 1 | 0 | 1 |
<!-- Locked gold IDs for واریس: `chunk:baseline_phase1_char_safe:retrieval:e9b00839eec8f94b61eefa8b` -->
| واریز | 75 | 55 | 0 | 3 |
<!-- Locked gold IDs for واریز: `chunk:baseline_phase1_char_safe:retrieval:4973cd065f709cb67e58866f`, `chunk:baseline_phase1_char_safe:retrieval:9bfa9065ec9e6ec9c060ff66`, `chunk:baseline_phase1_char_safe:retrieval:e9b00839eec8f94b61eefa8b` -->

The typo-bearing gold chunk `chunk:baseline_phase1_char_safe:retrieval:e9b00839eec8f94b61eefa8b` belongs to `golden_v2_candidate_0575e1138a01aa12628a1508`. Its Dense/Sparse/Hybrid ranks were 4/2/2. Missing Top10 stages were none.

Counts are token occurrences in the indexed corpus and locked query text. The wider SPEC-03A file scan used a different population. The orthography arm adds NFKC and bidirectional expansion of the two tokens for sparse scoring. The frozen analyzer already handles Arabic letter equivalents and ZWNJ. Original E5, reranker, Context text and qrels are preserved.

## Development ablation

Frozen V4+Snapshot is the recorded SPEC-02B 100-query arm, with identical frozen quality and Context hashes. Orthography reruns only eligible queries. Its aggregate includes archived no-op timings, so any small wall-time difference is descriptive. Each live arm excludes its warmup.

The retrieval screen reused identical Dense150 and positive Sparse scores to compare candidate depths 100, 125 and 150 and five min-max fusion weights. All configurations kept Hybrid100 and 100 ONNX pairs. The tuning arm, when selected, is a live full-pipeline measurement on the same Development IDs. This selection procedure is exploratory.

Selected Dense/Sparse depth 150 and Dense weight 0.35 with screened pre-rerank Recall@10 0.665333.

| Arm | Ranking | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |
|---|---|---:|---:|---:|---:|---:|---:|
| baseline | pre_rerank | 0.305000 | 0.441667 | 0.516667 | 0.660333 | 0.568437 | 0.800000 |
| baseline | post_rerank | 0.345000 | 0.506667 | 0.593667 | 0.689000 | 0.631071 | 0.870000 |
| baseline | final | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 |
| orthography | pre_rerank | 0.305000 | 0.441667 | 0.516667 | 0.660333 | 0.568437 | 0.800000 |
| orthography | post_rerank | 0.345000 | 0.506667 | 0.593667 | 0.689000 | 0.631071 | 0.870000 |
| orthography | final | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 |
| tuning | pre_rerank | 0.321667 | 0.458333 | 0.535000 | 0.665333 | 0.583575 | 0.810000 |
| tuning | post_rerank | 0.355000 | 0.516667 | 0.588667 | 0.694000 | 0.637849 | 0.870000 |
| tuning | final | 0.338333 | 0.548333 | 0.645333 | 0.727333 | 0.642135 | 0.880000 |

orthography matched 100/100 Context hashes. Mean changes were +0.000 ms total and +0.000 ms for rerank.

tuning matched 4/100 Context hashes. Mean changes were -8401.155 ms total and -7394.989 ms for rerank.

| Arm | Live queries | Total mean ms | Total p50 ms | Total p95 ms | Rerank mean ms |
|---|---:|---:|---:|---:|---:|
| baseline | 0 | 26603.618 | 24661.378 | 39681.714 | 22663.994 |
| orthography | 0 | 26603.618 | 24661.378 | 39681.714 | 22663.994 |
| tuning | 100 | 18202.463 | 16668.834 | 26956.776 | 15269.005 |

The latency reference was recorded in a separate run. Host load and thermal differences can affect wall-time deltas. A paired interleaved run is needed to attribute small timing changes to the candidate.

Accepted arms under the Development rule are none. Acceptance requires no Recall@10 drop at any stage, a final Recall@10 lift and no more than 10% increase in measured mean rerank latency versus the archive.

For SPEC-03C, keep the selected parameters frozen and report the N=399 rollup and its disjoint N=299 remainder separately. The gold labels measure retrieval evidence coverage. The experiment did not evaluate answer quality.

## Reproduction

```sh
mkdir -p /tmp/spec03b-repro
python3 -B benchmarks/track4_recall/run_track4_exp.py --out /tmp/spec03b-repro/spec03b_diagnostics.json
python3 -B benchmarks/track4_recall/run_track4_exp.py --experiment --out /tmp/spec03b-repro/spec03b_diagnostics.json
python3 -B benchmarks/track4_recall/render_spec03b.py --check
```
