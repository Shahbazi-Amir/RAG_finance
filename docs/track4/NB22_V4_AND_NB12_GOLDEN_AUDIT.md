# Track 4 audit of NB22 V4 lineage and NB12 golden evidence

This audit reads stored notebook cells and outputs without rerunning them. It uses committed Git blobs to verify release files and records local-only paths as inventory. The JSON includes full discovered paths, notebook headings with zero-based cell indices, recorded errors, release schemas, hashes, and split checks.

## Track 4 reconciliation

SPEC-03A is committed at `ace146f`. Frozen final Recall@10 is 0.729000 at N=100 and 0.687916 at N=399. Its broad workspace scan counted 126 occurrences of «واریس» across 115 files. SPEC-03B is committed at `773446b`. Its indexed-corpus scan found one «واریس» occurrence in one chunk and 75 «واریز» occurrences in 55 chunks. Neither token appeared in the locked questions. The typo-bearing gold chunk was retrieved at all three Top10 stages.

SPEC-03B resolved 75 pre-rerank missing chunk–query pairs. Of these, 40 were in Hybrid100 at rank 11–100, five were in a channel Top100 but fell outside Hybrid100, and 30 were outside both channel Top100 lists. No candidate qualified. Depth 150 with Dense weight 0.35 improved pre/post Recall@10 from 0.660333/0.689000 to 0.665333/0.694000, while final Recall@10 fell from 0.729000 to 0.727333. The orthography arm had zero eligible queries.

See [SPEC-03A](SPEC_03A_ERROR_ANALYSIS.md) and [SPEC-03B](SPEC_03B_RECALL_IMPROVEMENT.md).

## NB22 experiment lineage

| Path | Bytes | Stored cells | Role and evidence |
|---|---:|---:|---|
| `notebooks/phase2/22_release_and_reproducibility.ipynb` | 3272909 | 117 | C055/C056 pin evidence and independently recompute historical rank metrics. C057 analyses held-out failures. |
| `notebooks/phase2/22b_quality_improvement_and_acceptance.ipynb` | 352130 | 39 | Cached RRF k=10, w=0.75 selected on Development. Historical Test Recall@10 64.18% and nDCG@10 58.03% remained below 85% and 75%. |
| `notebooks/phase2/22c_retrieval_diagnosis_and_improvement.ipynb` | 103244 | 20 | Development diagnostic reranking and failure cohorts. Recorded Dev Recall@10 67.79%. |
| `notebooks/phase2/22d_full_corpus_retrieval_expansion.ipynb` | 67388 | 18 | Full-corpus lexical candidates and fusion. Recorded Full-Dev Recall@10 68.35% and nDCG@10 61.16%. |
| `notebooks/phase2/22e_retrieval_experiment_lab_v1.ipynb` | 54846 | 18 | Early cross-encoder and rank fusion experiments, including model400 controls. |
| `notebooks/phase2/22e_retrieval_experiment_lab_v2.ipynb` | 17647551 | 227 | ONNX400 lowered Recall on the 60-query trial. BGE Top40 rose on one 60-query cohort and failed to repeat on the second. Kept the baseline. |
| `notebooks/phase2/22e_retrieval_experiment_lab_v3.ipynb` | 7887257 | 702 | Post-C069 diagnostics, scoped product route, response and citation evidence. Historical C042–C044 gold diagnostics use a changed relevance definition. |
| `notebooks/phase2/22e_retrieval_experiment_lab_v4.ipynb` | 2405221 | 162 | H17R canonical Locator join verified 1,884 Development rows. H21 lexical challenger reduced Hybrid100 ceiling from 0.808861987 to 0.807111576. H22F corrected test 09. H23/H24 inspect original regression provenance. |
| `notebooks/phase2/22f_consolidated_retrieval_benchmark_v1.ipynb` | 54439 | 18 | Fit 1,507 / Validation 533 / Check 624, all Development. Baseline won selection. Check Recall@10 0.695970696 and nDCG@10 0.603844099. |
| `notebooks/phase2/backup_versions/22b_quality_improvement_and_acceptance.ipynb` | 516770 | 39 | Backup copy of NB22B. Cached RRF k=10, w=0.75 selected on Development. Historical Test Recall@10 64.18% and nDCG@10 58.03% remained below 85% and 75%. |

The NB22E v4 label identifies a retrieval notebook. The executable private V4 worker was assembled in NB23. In `notebooks/phase2/23_phase3_handoff.ipynb`, cells 40–41 record C018 bundle construction from C013 retrieval and C016 generation. Cells 169–174 record DEMO08 reuse of E5, tokenizer and ONNX session. Cells 189–198 record the private V4 contract, timed trial and readback. The saved receipt reports 14/14 parity flags, formal acceptance pending, and no independent native-close receipt.

The frozen V4 route uses multilingual-e5-small on CPU, Dense100 in Qdrant, Persian BM25 Sparse100 and min-max fusion at Dense/Sparse weights 0.4/0.6. The local ONNX INT8 cross-encoder scores 100 pairs in consecutive batches of four at a 512-token cap with four intra-op threads. The internal rank fusion uses k=10 and 0.75/0.25, a Pool50 quota limits newcomers in Top10, and char-trigram BM25 plus final RRF produces the Context order. The private V4 addition caches document trigram counts. Track 2 separately validated worker-owned Qdrant reuse.

NB22E-v4 H17R (cell 145) reports a 0.191138013 macro Recall ceiling gap at Hybrid100. H21 (cell 153) found that replacing half of Hybrid100 with lexical candidates slightly reduced the ceiling. H22 reports a scoped offline failure, H22F corrects test 09, and H23 reports zero saved original execution candidates in its inspected scope. No complete original R11.3 replay was proven by those cells.

NB22 supporting paths include `notebooks/phase2/NB22_full_evidence_audit_fa_20261031.md`, `notebooks/phase2/NB22B_delivery_notes_fa.md`, the A/B/E checklists, `reports/phase2/quality_improvement/NB22E.lab.v2/`, `artifacts/phase2/quality_improvement/NB22F.v1/`, and `src/pipeline/nb22e_product_route_v1.py`. The JSON inventory identifies committed and ignored evidence separately. Large cache and work directories are summarized by file count rather than enumerated shard by shard. External bundle paths mentioned by cells are provenance references. The audit made no edits to them.

## NB12 notebook rows and archive

| Checkout path | Bytes | Cells | Manifest role or relationship | Manifest hash |
|---|---:|---:|---|---|
| `notebooks/phase2/12_golden_dataset.ipynb` | 37337 | 20 | INITIAL_GOLDEN_PILOT_WORKFLOW | differs |
| `notebooks/phase2/archive/series12_notebooks/12a_golden_dataset_initial.ipynb` | 9345530 | 282 | INITIAL_GOLDEN_PILOT_WORKFLOW | match |
| `notebooks/phase2/archive/series12_notebooks/12b_golden_dataset_continuation_compact.ipynb` | 4830784 | 209 | PILOT_WORKFLOW_CONTINUATION_AND_FINAL_HEALTH | match |
| `notebooks/phase2/archive/series12_notebooks/12c_human_review_for_author.ipynb` | 251265 | 13 | AUTHOR_REVIEW_PREPARATION | match |
| `notebooks/phase2/archive/series12_notebooks/12d_second_human_review.ipynb` | 1467194 | 28 | SECOND_HUMAN_REVIEW_EXTENSION | match |
| `notebooks/phase2/archive/series12_notebooks/12e_golden_dataset_full_generation.ipynb` | 366289 | 154 | GOLDEN_V1_FULL_GENERATION | match |
| `notebooks/phase2/archive/series12_notebooks/12f_author_feedback_integration.ipynb` | 190378 | 29 | AUTHOR_FEEDBACK_INTEGRATION | match |
| `notebooks/phase2/archive/series12_notebooks/12g_golden_dataset_quality_rebuild_lab.ipynb` | 90791 | 32 | GOLDEN_QUALITY_REBUILD_LAB | match |
| `notebooks/phase2/archive/series12_notebooks/12g_golden_dataset_rebuild_clean.ipynb` | 643338 | 50 | QUOTE_GROUNDED_CORE46_REBUILD | match |
| `notebooks/phase2/archive/series12_notebooks/12h_pilot_and_expansion_audit.ipynb` | 2408818 | 84 | PILOT_EXPANSION_AUDIT_AND_REGISTRY_PREPARATION | match |
| `notebooks/phase2/archive/series12_notebooks/12i_claim_registry_and_knowledge_graph.ipynb` | 1462035 | 63 | CLAIM_REGISTRY_AND_KNOWLEDGE_GRAPH | match |
| `notebooks/phase2/archive/series12_notebooks/12j_golden_dataset_v2_registry_driven_rebuild.ipynb` | 2549344 | 126 | REGISTRY_DRIVEN_GOLDEN_V2_REBUILD_AND_12_SERIES_CONSOLIDATION | unbound |

The manifest at `artifacts/phase2/golden_dataset_v2/twelve_series_consolidated_manifest_v1.json` records ten historical rows and one current NB12j row at the time of consolidation. The nine historical rows 12b–12i and the current 12j row use former notebook-directory paths. Their corresponding files are found under the checked-out archive. The archive also contains an initial 12a snapshot and two distinct 12g notebooks. The nine archived historical rows match their recorded SHA-256 values. The archive’s 12a file matches the historical digest for the initial NB12 row, while the checkout’s 12_golden_dataset.ipynb entry differs. NB12j has no historical-row hash to compare.

12a/12b cover pilot generation and health, 12c/12d human-review preparation and second review, 12e v1 full generation, 12f the feedback integration checkpoint, 12g targeted and quote-grounded rebuilds, 12h pilot expansion and release rights, 12i claim registry and knowledge graph, and 12j registry-driven v2 creation. The consolidation manifest treats Core46 as a regression anchor and records the author-review completion gate as unproven at its checkpoint. NB12h’s internal audit does not establish public distribution rights.

## Dataset and split verification

| Dataset | Bytes | Rows | Usable questions | Byte SHA-256 |
|---|---:|---:|---:|---|
| `notebooks/phase2/golden_dataset/golden_dataset_v1.jsonl` | 999547 | 573 | 573 | `df18bd384261400986e2c3bcdeda0cffa084243fb99f073c51396dbe2d9f2729` |
| `artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl` | 10049406 | 3813 | 3813 | `b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2` |

Core46 was verified against its byte hash at `notebooks/phase2/golden_dataset/golden_dataset_quote_grounded_final_adjudicated_experiment.jsonl` (154534 bytes, 46 records, 28 seeds). The acceptance receipt labels it `ACCEPTED_EXPERIMENT_NOT_ACTIVE_DATASET`.

V2 has 0 populated top-level questions. Evaluation uses nested `evaluation_content.question` with `expected_answer, question, question_intent`. The file carries 3924 evidence locators with fields `source_locator, text_char_end, text_char_start`. The release manifest reports 3776 original generations, 36 targeted repairs and 1 final repairs. Its PASS counts are structural 3813 and semantic 3813. These are producer checks and do not prove aggregate answer accuracy.

Neither released JSONL includes a split field. The committed Hybrid and Reranker rank exports independently gave identical candidate-to-split maps covering 2664 Development and 1149 Test IDs. Those counts and Golden byte hash agree with the frozen C056 provenance. The frozen logical exact-Locator qrels digest is `42216f67665cfc50697789dffe4eb550839ee22bcbfc0489accc407519dad4d1`. The local C056 receipt is a protected working-tree file. This audit verified split membership through Git release blobs and retained the frozen receipt reference.

Both locked benchmark result files passed their frozen byte hashes. All 100 and 399 rows are unique Development IDs. The 100 locked IDs are exactly the first 100 of the 399 snapshot. The remaining 299 are disjoint from parameter selection on the 100, while still part of Development. C056’s historical Test Recall@10 0.634318 and nDCG@10 0.573536 were below thresholds and are a separate experiment.

## Next action

Keep the frozen qrels and current configuration. The largest actionable N=100 failure group has relevant chunks inside Hybrid100 and below Top10. Test final fusion or rank promotion while preserving candidate count and compare the disjoint N=299 remainder before broader validation. Preserve a separate accounting of answer and citation quality for the Danesh-Bonyan dossier.
