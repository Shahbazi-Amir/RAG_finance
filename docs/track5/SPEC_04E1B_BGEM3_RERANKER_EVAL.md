# SPEC-04E-1B — Copied BGE-M3 and Checkpointed Local Reranker (Early Stop)

**Verdict: HOLD_BASELINE** (`status: EARLY_STOPPED_HEALTH_GATE_FAILED_AND_CPU_BUDGET`, `paid_api_calls = 0`, `N=299/399` not run). Local execution ran on clean `SPEC-04B` `Frozen V4` control without `04C`, `04D`, or `C056`.

Frozen `N=100` control `Hybrid100 / Final Recall@10 / MRR@10`: `0.845000 / 0.729000 / 0.632984`, healthy drops `0/59`, steady live latency `23507.050 / 23089.573 / 30005.874 ms`, `Peak RSS 2015.887 MB`.

## Part A — BGE-M3 (1024d) from Authorized Read-Only Copy
- Source: `../_track5_c055_readonly_copy` (504 files, 3488 passage vectors, 533 query vectors, 1024d). Original `0600` `NB22E.C055` files untouched.
- Locked coverage: `26/100`, `63/299`, `89/399`. Full `N=100` metrics and `0/59` gate are unavailable.
- Collection `track5_04e1b_bgem3_2c1b22d2db7c` (deleted after run; scratch removed). On covered `N=26`:
  - Control: `0.935897 / 0.733333 / 0.582265`, healthy drops `0/16`, latency `23533.247 / 23381.060 / 29648.373 ms`, `Peak RSS 2015.887 MB`.
  - Candidate: `0.903846 / 0.733333 / 0.594017`, healthy drops `1/16` (`golden_v2_candidate_048470562f145391e7623eef`), latency `59115.711 / 54018.881 / 97100.027 ms`, `Peak RSS 1793.925 MB`.
  - Pair effects: `1/3` to Hybrid100, `1/3` to Final Top-10; audited outside-channel `1/3` Hybrid100 and `1/3` Final; initial in-Hybrid misses recovered `5/18` vs `5/18` control.
- Paired Part B on Part A was not triggered because coverage was incomplete (`26/100`), `Hybrid100` dropped, and a healthy query regressed.

## Part B — Checkpointed `BAAI/bge-reranker-v2-m3` (PyTorch CPU FP32)
- Checkpointed queries at owner-approved early stop: `27/100` (`2` complete 10-query batches, atomic per-query persistence). Background process cleanly terminated via `SIGTERM`.
- On checkpoint prefix `N=27`:
  - Matching control: `Hybrid100 / Final Recall@10 / MRR@10` = `0.864198 / 0.703704 / 0.595679`, healthy drops `0/15`.
  - Candidate: `Hybrid100 / Final Recall@10 / MRR@10` = `0.864198 / 0.746914 / 0.613580`, `Recall@1/3/5` = `0.290123 / 0.524691 / 0.641975`, healthy drops `1/15` (`golden_v2_candidate_005d9dadfce4b780f29b37cf`).
  - Replay latency (tokenization to Context hash): warmup `480042.554 ms`, steady `278598.461 / 256821.431 / 410920.272 ms`, `Peak RSS 2203.742 MB`.
  - Pair effects: `0/7` outside Hybrid100, initial in-Hybrid misses recovered `5/13` vs `3/13` control.
- Full `N=100` Part B metrics were intentionally stopped early because the mandatory `0/59` gate was already violated (`1/15`) and CPU FP32 runtime averaged `~4.64 min/query`.

## Integrity
All `17/17` SHA-256 reference hashes matched. Original `0600` `NB22E.C055`, forbidden paths, and the two pre-existing untracked files in `notebooks/phase2/` remained untouched.
