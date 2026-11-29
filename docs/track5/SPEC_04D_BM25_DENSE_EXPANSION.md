# SPEC-04D — First-stage BM25, Dense and query expansion

**HOLD_BASELINE**

The isolated collection was `track5_04d_lexical_6d7e46321395`. The experiment branched from clean Frozen V4. It reused the pinned point vectors and BM25 postings, widened both channel cutoffs from 100 to 150, and used the original 0.40 Dense / 0.60 Sparse min-max fusion to choose 100 candidates. The frozen Persian analyzer handled letter forms, digits and ZWNJ. The isolated policy added at most one missing alias per reviewed finance/legal/entity group at half the matched term's weight. The query text sent to E5, ONNX and Context assembly stayed fixed. No 04C structural grouping, model change or qrels change was used.

Rule lock SHA-256 is `7c40af52a81266a9d5232454782648264295cb7fe28b129e4cb2d93c7de87949`. Alias expansion activated on 2/100 questions. The combined arm measures widening and aliasing together. It does not isolate the causal contribution of either change.

| N=100 metric | Clean V4 | 04D | Target |
|---|---:|---:|---:|
| Hybrid100 | 0.845000 | 0.850000 | ≥0.890 |
| Recall@1 | 0.328333 | 0.328333 | report |
| Recall@3 | 0.533333 | 0.535333 | report |
| Recall@5 | 0.645333 | 0.652333 | report |
| Recall@10 | 0.729000 | 0.734000 | ≥0.800 |
| MRR@10 | 0.632984 | 0.635984 | report |
| Healthy regressions | 0/59 | 1/59 | 0/59 |
| Total mean ms | 28566.772 | 23631.853 | observed |
| Total p50 ms | 27876.218 | 23617.501 | observed |
| Total p95 ms | 39039.420 | 31694.657 | observed |
| Peak RSS MB | 1890.374 | 2041.827 | observed |

Controls are live clean-V4 timings archived by SPEC-04C. The 04D timings are a separate live run from retrieval through Context. Both exclude one warmup. Latency differences may include host variability.

| Target pairs | Clean Hybrid/Final | Dense150 | Sparse150 | Union | 04D Hybrid/Final |
|---|---:|---:|---:|---:|---:|
| All 30 | 0 / 0 | 2 | 4 | 6 | 1 / 1 |
| boundary | 0 / 0 | 1 | 0 | 1 | 0 / 0 |
| dilution | 0 / 0 | 0 | 0 | 0 | 0 / 0 |
| lexical_gap | 0 / 0 | 0 | 1 | 1 | 0 / 0 |
| locator_scope | 0 / 0 | 1 | 0 | 1 | 0 / 0 |
| orthography | 0 / 0 | 0 | 1 | 1 | 1 / 1 |
| underspecified | 0 / 0 | 0 | 2 | 2 | 0 / 0 |

Collection teardown and scratch removal passed. All 17/17 reference hashes matched. The baseline and prior 04C evidence remained read-only.

N=100 did not pass. Hybrid100 shortfall was 0.040000 and Final Recall@10 shortfall was 0.066000. N=299 and N=399 were skipped. No post-hoc tuning was performed.

Recompute the report from saved rows with `python3 -B benchmarks/track5_structural/run_spec04d.py --check`. SPEC-04E awaits review.
