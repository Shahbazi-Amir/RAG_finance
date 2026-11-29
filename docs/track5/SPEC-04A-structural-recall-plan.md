# SPEC-04A — Structural Recall plan

**Status** · Ready for supervisor review. This commit authorizes no index build, model run, or production change.

**Isolation** · `feat/track5-structural-recall-85` starts at the closed Track 4 commit `b41811c751431894f879c36be5a51dc25d2ae532`. This preserves the full benchmark history and NB24/C017 evidence. Future work uses Track 5 artifacts and scratch resources.

## Frozen reference and success criteria

| Development cohort | Frozen V4 Final Recall@10 | SPEC-03E Final Recall@10 | SPEC-03E + G1 | Track 5 gate |
|---|---:|---:|---:|---:|
| N=100 selection prefix | 0.729000 | 0.735667 | 0.742333, diagnostic replay | **≥ 0.850000** |
| N=299 disjoint remainder | 0.674176 | 0.675569 | — | No regression against SPEC-03E and meet the weighted rollup gate |
| N=399 rollup | 0.687916 | 0.690631 | — | **≥ 0.750000** |

The gaps from SPEC-03E are **+0.114333** on N=100 and **+0.059369** on N=399. If N=100 lands exactly at 0.850000, the disjoint N=299 must reach at least **0.716555184** to yield 0.750000 on the rollup. Compute the rollup from unrounded query-level metrics. G1 failed the full-cohort MRR gate and did not advance.

Recorded V4 **Hybrid100 macro Recall** is **0.845000 / 0.825888 / 0.830678** on N=100 / N=299 / N=399. These values were recomputed from captured Hybrid100 lists and the pinned qrels. A final ranker confined to the existing N=100 Hybrid100 cannot exceed its 0.845000 coverage. SPEC-03D's conditional oracle for the 30 outside-channel pairs was 0.862333, preserving existing gold hits and the ten-slot cap. That number describes headroom under the frozen labels. It depends on perfect recovery and is not a projected experimental result.

Use the exact golden byte SHA-256 and logical qrels SHA-256 from the [baseline manifest](../../benchmarks/baseline_v1/baseline_manifest.json). The ordered N=100 lock is the prefix of N=399. Select parameters using N=100; freeze all settings and artifact digests before opening N=299 experiment outcomes. Only the best eligible configuration advances to the disjoint remainder. N=399 is a query-weighted report that includes the selection cohort. The historical C056 Test split stays outside Track 5 selection and validation. [Locked baseline](../benchmarks/BASELINE_RAG_PHASE2.md) · [Track 4 closure](../track4/TRACK4_FINAL_DANESHBONYAN_SUMMARY.md) · [SPEC-03E validation](../track4/SPEC_03E_N299_VALIDATION.md)

### Error slices driving the hypotheses

The reviewed groups below partition the **30 out of 75 pre-rerank missed gold pairs** absent from both Dense and Sparse Top100 on N=100. They span 21 questions. Another 40 of the 75 were inside Hybrid100 at ranks 11–100, and five were in a channel Top100 but fell outside Hybrid100.

| Primary observation | Pairs | Share | Experimental response |
|---|---:|---:|---|
| Same-Locator chunk with weak standalone answer support | 12 | 40.0% | Separate evidence support from gold membership. Test grouped retrieval and child-level evidence with context. |
| Chunk boundary or adjacent context | 5 | 16.7% | Test a bounded same-region neighbor window and locator-preserving child mapping. |
| Ambiguous or context-dependent question | 6 | 20.0% | Measure a tagged slice separately. Test only deterministic source-independent query formulation and record unresolved scope. |
| Answer-bearing text diluted by surroundings | 4 | 13.3% | Compare short retrieval children with wider render-only Context. |
| Terminology or paraphrase gap | 2 | 6.7% | Test weighted lexical expansion and a separate Dense recall arm. |
| Named-entity spelling variation | 1 | 3.3% | Test reviewed aliases such as جیم‌پاستارت / جامپ‌استارت and audit false matches. |

These are observed failure mechanisms rather than assigned causal effects. NB24/C017 contains 500 paired-review rows with 17 conflicts and 101 unresolved rows. It overlaps none of these 30 pairs. Use its blind sufficiency protocol to review the 12 weak-support and five boundary cases separately. Preserve exact-Locator qrels and original question texts. Report disagreement, final evidence sufficiency, and retrieval metrics independently. [SPEC-03D audit](../track4/SPEC_03D_COVERAGE_AND_RANK_AUDIT.md) · [NB24/C017 overlap](../track4/NB24_C017_OVERLAP_CHECK.md)

## Phased experiments

Numbers below are **proposed advancement targets** on N=100, relative to the frozen measurement or preceding accepted phase. They are planning thresholds for approval. Record exact measured effects even when a hypothesis fails.

| Phase | Hypothesis and target slice | Experimental namespace and artifacts | Target Hybrid100 / Final Recall@10 | Stop or advance |
|---|---|---|---|---|
| **SPEC-04B · Chunking and parent-child** | Short lexical and semantic retrieval children preserve answer-bearing phrases. Render a parent or one adjacent same-region child for the 12 weak same-Locator, five boundary and four dilution pairs. Compare frozen chunks, parent-child, and bounded-window arms with retrieval and model settings fixed. | Reserve `track5_04b_chunkmap_v1`. Write corpus-only plans and provenance in `benchmarks/track5_recall/04b/<run-id>/` after approval. Structural arms use a 04C-style isolated builder. | **≥0.855 / ≥0.760**. Show per-slice viable-child recovery and separately measure render-only windows. | Stop if parent-to-child projection loses or ambiguously assigns an original ID, or if the unchanged control fails parity. Advance a structural arm only when it improves the target slice and passes global quality and budget gates. |
| **SPEC-04C · Isolated Qdrant rebuild** | An isolated clone-control rebuild independently reproduces point identity and output before structural variants can be attributed to chunking. | Reserve `track5_04c_control_<digest12>` and `track5_04c_structure_<digest12>`, each in a dedicated Track 5 scratch root and collection, with receipts under `benchmarks/track5_recall/04c/<run-id>/`. | Control **0.845000 / 0.729000** with frozen V4 settings and exact output parity. Structural arm must retain the **≥0.855 / ≥0.760** target. | Stop on storage overlap, collection identity or digest conflict, or any ordered control mismatch. Advance after control parity, reproducible rebuild, cleanup and rollback rehearsal. |
| **SPEC-04D · BM25, Dense and query coverage** | A bounded expanded channel union recovers part of the 30 pairs outside both Top100s without crowding out strong evidence. Try BM25 analyzer/alias, Dense and union arms independently. | Use read-only 04C control/structure collections. Reserve `track5_04d_lexical_<digest12>` for new lexical artifacts and `benchmarks/track5_recall/04d/<run-id>/` for rank traces. | **≥0.890 / ≥0.800**. Compare channel Recall@100, union coverage, Hybrid100 coverage and Final Recall@10 over identical qrels. | Stop if gains disappear after fusion, the healthy guard fails, or wider retrieval exceeds the paired latency/RSS envelope. Freeze one channel configuration before any model changes. |
| **SPEC-04E · Embedding and reranker** | A controlled embedding or reranker change improves conversion of covered gold to Final Top10, especially the 40 pairs already inside Hybrid100. | New embedding collections use `track5_04e_dense_<model-digest12>` with separate storage. Reranker-only runs reuse the accepted index. Receipts go in `benchmarks/track5_recall/04e/<run-id>/`. | **≥0.920 / ≥0.850** on N=100. Then validate frozen settings on N=299 and require **≥0.750 Final Recall@10** on N=399. | Stop if a model changes qrels, fails health/security checks, or misses the quality/budget gates. Advance only after disjoint validation, verified provenance and paired live timings. |

**Execution dependency.** SPEC-04B first freezes chunking variants and deterministic mappings. Any 04B retrieval measurement needing new storage depends on the SPEC-04C isolation and control checks. The phase IDs describe work packages. They do not authorize reusing a baseline namespace or running an unverified index.

### Measurement and stop rules

- **Identity and projection.** Treat each frozen child chunk ID as an atomic evaluation unit. Experimental points carry a mapping to canonical frozen children and source Locators. An original ID earns credit only when the ranked result explicitly selects that child through a predeclared, label-independent projection. Parent text and render-only neighbors earn no extra hits. Deduplicate IDs before applying cutoffs. Preserve the original macro-Recall denominator and score definitions.
- **Coverage and healthy control.** Report stage-wise Recall@1/3/5/10, MRR@10 and HitRate@10, plus Dense100, Sparse100, channel union and fused Hybrid100 coverage. Track exact target-pair recovery, added and lost gold, unresolved sufficiency labels, and ranks for each miss. Protect all **59 N=100** and **212 N=399** V4-perfect questions individually. Require no drop in full-cohort Recall@1/3/5 or MRR@10 versus frozen V4. For an experimental arm, report signed deltas versus SPEC-03E as well. A descriptive lift with a guardrail failure cannot advance.
- **Latency and model control.** Keep worker-owned Qdrant reuse, four ONNX intra-op threads, batch four, 512-token truncation and 100 ONNX pairs until an explicitly isolated model ablation. Compare live arms in alternating AB/BA order using a locked subset and excluded warmups. Report startup, mean/p50/p95 to Context, indexed/rendered token budget, throughput and peak RSS. Proposed planning caps for supervisor review are **≤10% paired steady p50**, **≤15% paired steady p95** and **≤10% peak RSS** increases versus the live incumbent. Mean deltas and outliers remain visible even if the medians pass. No adoption decision can rely on replay latency alone.
- **Isolation and rollback.** Bind every run to independent storage and collection names with a new run ID. Record corpus, mapping, configuration, model, package and ordered logical point digests. A preflight must resolve paths, compare against the frozen index path, reject symlinks or aliases to it, and refuse an existing namespace except for explicit readback of its own matching receipt. Validate a clone-control rebuild on ordered stage ranks, Context hashes and qrels before candidate runs. Rollback closes the experiment client and switches the experimental harness to the frozen reference. It never deletes or rewrites the frozen index.
- **Freeze and final gate.** Preserve per-query results and failure records under the phase/run directory. Lock selected parameters, qrels, ordered IDs and approved budgets before scoring N=299. Keep the full disjoint result, even if it fails. If no phase can meet both Recall targets without guardrail loss, record the limiting slice, retain the previous candidate and return to the supervisor.

## Supervisor handoff

Approve SPEC-04B only after reviewing the proposed thresholds and the identity-preserving child mapping. SPEC-04A created the isolated branch and this plan. No experimental collection, model change, index rebuild, or production work was performed.
