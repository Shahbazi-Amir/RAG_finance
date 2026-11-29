# SPEC-04E-1 — Offline BGE cache evaluation

The experiment uses the clean Frozen V4 control. SPEC-04C and SPEC-04D experiment arms and historical C056 were excluded. Model evaluation used local artifacts and no paid API calls.

## Control and frozen comparison

| N=100 metric | Clean Frozen V4 |
|---|---:|
| Hybrid100 | 0.845000 |
| Final Recall@1 | 0.328333 |
| Final Recall@3 | 0.533333 |
| Final Recall@5 | 0.645333 |
| Final Recall@10 | 0.729000 |
| MRR@10 | 0.632984 |
| Healthy-query drops | 0/59 |
| Archived live mean / p50 / p95 (ms) | 23507.050 / 23089.573 / 30005.874 |
| Archived live Peak RSS (MB) | 2015.887 |

The archived SPEC-04B timings cover retrieval through Context, with a warmup excluded. SPEC-04E-1 verified ordered Hybrid100 and final/Context parity from the registered clean traces and reused the pinned ground-truth mapping and metric definitions.

## Part A — C055 vector access blocked

The inventory of `artifacts/phase2/quality_improvement/NB22E.C055` contains 252 response files and 252 attempt files. Both sets advertise contiguous ordinal spans from 0 through the exclusive end 4021. All 504 files had mode `0600`. The experiment inspected filesystem metadata only under the explicit protected-file rule. The expected 3,488 passage vectors, 1,024 dimensions and N=100/299/399 query coverage therefore remain unverified from the cache contents. No BGE-M3 Qdrant collection or lexical scratch was built. Part A has no candidate metrics or timing.

## Part B — Cached cross-encoder method

The local snapshot is `~/.cache/huggingface/hub/models--BAAI--bge-reranker-v2-m3/snapshots/953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e`. The weights and tokenizer load directly from the pinned snapshot in PyTorch CPU FP32 with four intra-op threads, batches of four and 512-token truncation. Each frozen Hybrid100 list contains 100 question–chunk pairs. The benchmark replays the frozen fusion, top-50 quota and character ranks. Replaying the incumbent reranker order reproduced the ordered quota, final Top-10 and Context hash for all 100 queries. The experiment measures from pair tokenization through final Context rendering and hashing. Earlier live retrieval stages are outside this replay.

The target slices are 40 gold pairs outside the initial Hybrid Top-10 but inside Hybrid100, 28 gold pairs inside Hybrid100 but missing from Frozen V4's final Top-10, and the 30 audited initial misses outside both channel Top-100 lists. Frozen V4 placed 13 of the initial 40 in its final Top-10.

## Interrupted run and disposition

**HOLD_BASELINE.** Terminal progress confirmed query 27 of 100. Warmup was 287041.8 ms. Queries 25, 26 and 27 took 330911.8, 334709.1 and 299584.2 ms respectively. These are individual replay times. The runner persists observations only after the full loop. Zero experimental rows were persisted. Final N=100 Hybrid100, Recall@1/3/5/10, MRR@10, the 0/59 healthy-query gate and target-pair recovery were unfinalized. The input Hybrid100 remains the verified control pool at 0.845000. Candidate mean, p50, p95, live end-to-end latency and Peak RSS were unavailable. Disjoint N=299 and roll-up N=399 were not run, so the 0/212 check was not evaluated.

The remaining process was terminated with SIGTERM and exited with code 143. Zero matching Python workers remained. No isolated collection was created and no experiment scratch was found. All 17/17 protected SHA-256 hashes matched the registered baseline. C055 metadata SHA-256 matched the earlier checkpoint and final check. The 504 protected files were left untouched and their contents were neither read nor hashed. Both pre-existing untracked notebooks/phase2 files remained untouched and unstaged. The diagnostic finalization started zero model or index runs and retained paid_api_calls = 0.

[Machine-readable diagnostic receipt](../../benchmarks/track5_structural/spec04e1_results.json)
