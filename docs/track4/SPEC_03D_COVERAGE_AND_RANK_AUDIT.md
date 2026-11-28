# SPEC-03D — Full rank and candidate coverage audit

Live Qdrant-reuse capture preserved ordered Top-10s and Context hashes on 100/100 locked Development queries. Final Recall@10 was 0.729000 and MRR@10 was 0.632984. The trace contains Dense100, positive Sparse up to 100, Hybrid100, ONNX100, quota100, up to 800 character-ranked candidates, and Final Top10. The wrapper left batch size four, ONNX scoring depth, candidate order and ranking code intact.

Trace SHA-256 is `e11e82992db9787f6e797f01f0f9e9f53b25140f04e2d7bd3c93aa1c71cc01a9`.

## A. ONNX recovery ceiling

| ONNX rank | Gold missing from pre-rerank Top10 | Gold missing from Final Top10 |
|---|---:|---:|
| 1–5 | 9 | 0 |
| 6–20 | 20 | 17 |
| 21–50 | 7 | 7 |
| 51–100 | 4 | 4 |

Keeping all existing final gold hits, and allowing an oracle to fill remaining slots with gold from ONNX ranks 6–100, gives **0.845000** macro Recall@10. Allowing all ONNX100 ranks gives **0.845000**. Both ceilings cap each query at ten gold slots. They use gold labels, so they measure headroom rather than achievable ranking performance.

The analysis exactly replayed incumbent final RRF (quota weight 0.75) and screened five weights and three promotion depths. Promotion replaces only rank 10 when the omitted ONNX candidate beats the current tail in both ONNX and quota order. No ranker was rerun for these replay policies.

| Quota weight | Promotion depth | Changed lists | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.65 | 0 | 99 | 0.336667 | 0.558667 | 0.637000 | 0.719000 | 0.652401 | 0.870000 |
| 0.65 | 10 | 99 | 0.336667 | 0.558667 | 0.637000 | 0.717333 | 0.653401 | 0.880000 |
| 0.65 | 20 | 99 | 0.336667 | 0.558667 | 0.637000 | 0.717333 | 0.653401 | 0.880000 |
| 0.70 | 0 | 95 | 0.340000 | 0.566667 | 0.645333 | 0.729000 | 0.656635 | 0.880000 |
| 0.70 | 10 | 95 | 0.340000 | 0.566667 | 0.645333 | 0.722333 | 0.656635 | 0.880000 |
| 0.70 | 20 | 95 | 0.340000 | 0.566667 | 0.645333 | 0.722333 | 0.656635 | 0.880000 |
| 0.75 | 0 | 0 | 0.328333 | 0.533333 | 0.645333 | 0.729000 | 0.632984 | 0.880000 |
| 0.75 | 10 | 47 | 0.328333 | 0.533333 | 0.645333 | 0.727333 | 0.633984 | 0.890000 |
| 0.75 | 20 | 47 | 0.328333 | 0.533333 | 0.645333 | 0.727333 | 0.633984 | 0.890000 |
| 0.80 | 0 | 92 | 0.328333 | 0.548333 | 0.648667 | 0.727333 | 0.632123 | 0.880000 |
| 0.80 | 10 | 93 | 0.328333 | 0.548333 | 0.648667 | 0.735667 | 0.633123 | 0.890000 |
| 0.80 | 20 | 93 | 0.328333 | 0.548333 | 0.648667 | 0.735667 | 0.633123 | 0.890000 |
| 0.85 | 0 | 96 | 0.338333 | 0.528333 | 0.652000 | 0.730667 | 0.637190 | 0.890000 |
| 0.85 | 10 | 96 | 0.338333 | 0.528333 | 0.652000 | 0.735667 | 0.637190 | 0.890000 |
| 0.85 | 20 | 96 | 0.338333 | 0.528333 | 0.652000 | 0.740667 | 0.637190 | 0.890000 |

The best nontrivial rule with no N=100 Recall@10 drop used quota weight 0.85 and promotion depth 20. It reached 0.740667 Recall@10 and changed 96 lists, recovering 4 gold pairs and losing 1. Treat it as exploratory until frozen disjoint validation.

The strongest rule protecting all four cutoffs used quota weight 0.80 and ONNX promotion depth 10. It reached 0.735667 Final Recall@10 and 0.633123 MRR@10. Use this rule for disjoint validation.

## B. Gold outside both channel Top100s

The 30 of 75 pre-rerank missed chunk–query pairs span 21 questions. Character fusion already recovered 0 in Final Top10. An oracle that can additionally recover this exact outside-channel group gives **0.862333** macro Recall@10 with the same ten-slot cap.

| Primary observed mechanism | Pairs | Share |
|---|---:|---:|
| Terminology or paraphrase gap | 2 | 6.7% |
| Named entity spelling mismatch | 1 | 3.3% |
| Underspecified or context-dependent question | 6 | 20.0% |
| Span boundary or neighboring context | 5 | 16.7% |
| Locator-mapped chunk with weak standalone answer support | 12 | 40.0% |
| Answer-bearing text diluted by surrounding material | 4 | 13.3% |

Labels are a review of the exact question, expected answer and indexed chunk. A primary label summarizes each pair. Weak standalone answer support identifies a qrels review case. It does not remove the frozen gold label or prove a retrieval algorithm's causal failure. Where title metadata was absent, the JSON identifies URL slugs, book heading paths or source IDs as fallbacks. Shared terms use NFKC, Arabic/Persian letter normalization and joined ZWNJ. This descriptive overlap includes function words and does not replace BM25 features.

## SPEC-03E candidate-coverage experiment

Test a separate title- and passage-aware coverage arm. Add a bounded quota of candidates from paragraph or utterance windows with adjacent context and source headings. Deduplicate by original chunk ID before ONNX and keep the 100-pair budget. Test an entity-alias arm independently, using reviewed pairs such as جیم‌پاستارت / جامپ‌استارت. Measure channel and Hybrid100 coverage, Final Recall@10, protected early cutoffs, and latency. Freeze parameters on N=100 before running disjoint N=299. Report weak-support qrels as a separate label-adjudication analysis for the dossier.

Reproduce the capture with `python3 -B benchmarks/track4_recall/run_spec03d.py` in a checkout without the trace file. Verify the saved trace, metrics and report with `python3 -B benchmarks/track4_recall/audit_spec03d.py --check`.
