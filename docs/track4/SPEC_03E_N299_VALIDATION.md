# SPEC-03E — Frozen promotion validation

**ADOPT_FOR_CANDIDATE_TRACK**

Frozen SPEC-03D rule uses quota/character weights 0.80/0.20, RRF k=10, and at most one ONNX Top-10 omission promoted into final rank 10 when it beats the tail under both ONNX and quota order. No parameter changes were made after selection.

Rule lock SHA-256 is `417010dfc3282a5aa2c0ea5d7a145218ea0c605d027497bd926383a63c914c5e`.

N=100 is the selection prefix. N=299 is the disjoint remainder of the same Development snapshot. N=399 is their query-weighted rollup. This is not the C056 Test split. Every captured baseline list, question hash and Context hash was checked against the frozen snapshot before replay.

| Cohort | Metric | Baseline | Frozen rule | Delta |
|---|---|---:|---:|---:|
| N=100 | Recall@1 | 0.328333 | 0.328333 | +0.000000 |
| N=100 | Recall@3 | 0.533333 | 0.548333 | +0.015000 |
| N=100 | Recall@5 | 0.645333 | 0.648667 | +0.003333 |
| N=100 | Recall@10 | 0.729000 | 0.735667 | +0.006667 |
| N=100 | MRR@10 | 0.632984 | 0.633123 | +0.000139 |
| N=100 | HitRate@10 | 0.880000 | 0.890000 | +0.010000 |
| N=299 | Recall@1 | 0.389982 | 0.389982 | +0.000000 |
| N=299 | Recall@3 | 0.539887 | 0.544705 | +0.004818 |
| N=299 | Recall@5 | 0.618801 | 0.619995 | +0.001194 |
| N=299 | Recall@10 | 0.674176 | 0.675569 | +0.001394 |
| N=299 | MRR@10 | 0.697193 | 0.696218 | -0.000975 |
| N=299 | HitRate@10 | 0.846154 | 0.846154 | +0.000000 |
| N=399 | Recall@1 | 0.374532 | 0.374532 | +0.000000 |
| N=399 | Recall@3 | 0.538244 | 0.545614 | +0.007370 |
| N=399 | Recall@5 | 0.625451 | 0.627181 | +0.001731 |
| N=399 | Recall@10 | 0.687916 | 0.690631 | +0.002715 |
| N=399 | MRR@10 | 0.681101 | 0.680404 | -0.000696 |
| N=399 | HitRate@10 | 0.854637 | 0.857143 | +0.002506 |

The gate requires positive Final Recall@10 delta on both N=299 and N=399 and no N=299 drop at Recall@1/3/5.

| Cohort | Changed Top10 | Exact Context hashes | Archived mean total ms | Trace capture mean total ms |
|---|---:|---:|---:|---:|
| N=100 | 93 | 7 | 20131.495 | 20075.121 |
| N=299 | 272 | 27 | 21370.483 | 20516.353 |
| N=399 | 365 | 34 | 21059.960 | 20405.769 |

Trace capture timings are measured with Qdrant reuse and unchanged ONNX100. Candidate ranking and Context are replayed from those captures. The candidate end-to-end wall time is unmeasured. Archived timing includes the frozen snapshot conditions and should not be interpreted as a matched speed comparison.

Verify with `python3 -B benchmarks/track4_recall/run_spec03e.py --check`.
