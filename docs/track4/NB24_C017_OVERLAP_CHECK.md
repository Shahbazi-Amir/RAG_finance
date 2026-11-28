# NB24/C017 overlap with the Track 4 locked cohorts

Discovery covered the engine repository, its RAG-projects workspace siblings, and the notebook’s recorded Downloads location and nearby NB24 files. The notebook shows that C017 packaged a blind review queue. Its saved output lists 2,652 Development jobs and 263,475 pairs in a 20,982,100-byte ZIP. That full ZIP and the local C015/C016 manifests were missing at their recorded paths.

| File | Size in bytes | State |
|---|---:|---|
| `notebooks/phase2/24_golden_reference_and_retrieval_metrics_audit.ipynb` | 912501 | Found |
| `artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl` | 10049406 | Found |
| `data/phase2/retrieval/reranker_v1/reranked_candidates_v1.jsonl` | 56417647 | Found |
| `/Users/macbookpro/Downloads/NB24_C011_review_handoff/NB24_C017_DEV_ALL_BLIND_ONE_FILE.zip` | — | Missing |
| `/Users/macbookpro/Downloads/NB24_C017_DEV_ALL_BLIND_ONE_FILE(1).zip` | — | Missing |
| `/Users/macbookpro/Downloads/NB24_C011_review_handoff/NB24_C016_FULL_RAW_QUEUE/NB24_C016_MANIFEST.json` | — | Missing |
| `/Users/macbookpro/Downloads/NB24_C011_review_handoff/NB24_C015_FULL_GOLDEN_COVERAGE/NB24_C015_MANIFEST.json` | — | Missing |
| `/Users/macbookpro/Downloads/NB24_Golden_A_500_QUEUE_SEMANTIC_CHECKPOINT.zip` | 304275 | Found |
| `/Users/macbookpro/Downloads/NB24_C017_DEV_00354_FIRST500_Blind_B_SEMANTIC.zip` | 276758 | Found |
| `/Users/macbookpro/Downloads/queue_ids.csv` | 34540 | Found |
| `/Users/macbookpro/Downloads/votes.csv` | — | Missing |

Both reviewer ZIPs contain `votes.csv` and receipts. Reviewer A also contains `queue_ids.csv`, identical to the loose CSV. The two receipts bind the same raw ZIP SHA-256 and the same ordered 500-row queue. Five blind cases and all 500 pairs were joined using notebook C017’s `Q- + SHA256(candidate_id)[:16]` and `EV- + SHA256(candidate_id + '|' + chunk_id)[:20]`, with an exact question hash and exact chunk text check. The receipts’ raw ZIP hash claim could not be independently rechecked without the full raw ZIP.

| Cohort | Golden query IDs | Reranker query IDs | Checkpoint query IDs | Exact checkpoint pairs | Exact checkpoint gold pairs |
|---|---:|---:|---:|---:|---:|
| 100 | 100 | 100 | 0 | 0 | 0 |
| 399 | 399 | 399 | 1 | 100 | 1 |
| spec03d | 21 | 21 | 0 | 0 | 0 |

All 30 SPEC-03D outside-channel pairs match the frozen exact-Locator qrels. 0 of those pairs occur in the legacy reranker export. None occur in the two reviewer checkpoints. The legacy export is a ranking artifact with a different route, so membership does not imply live V4 retrieval or evidence sufficiency.

Frozen gold pair coverage in the legacy reranker export is 135/181 at N=100 and 571/762 at N=399.

The matching N=399 question is `golden_v2_candidate_1e7d6bb02898221374cbdbec`. Among its 100 checkpoint pairs, 1 are exact locked qrels pairs. Exact Top-10 intersections are pre_rerank 10, post_rerank 10, final 10.

| Population | A labels | B labels | Agreements | Conflicts | Unresolved |
|---|---|---|---:|---:|---:|
| Checkpoint queue | CONTEXT_ONLY 99, SUFFICIENT 67, PARTIAL 54, NONE 179, UNRESOLVED 101 | NONE 178, CONTEXT_ONLY 108, SUFFICIENT 67, PARTIAL 46, UNRESOLVED 101 | 382 | 17 | 101 |
| N=399 question's checkpoint pairs | PARTIAL 46, SUFFICIENT 45, NONE 4, CONTEXT_ONLY 5 | PARTIAL 42, SUFFICIENT 45, NONE 4, CONTEXT_ONLY 9 | 94 | 6 | 0 |
| Exact N=399 frozen gold pairs | SUFFICIENT 1 | SUFFICIENT 1 | 1 | 0 | 0 |
| Exact N=399 Final Top-10 pairs | SUFFICIENT 10 | SUFFICIENT 10 | 10 | 0 | 0 |

Agreement here means equal nonblank sufficiency votes. Conflicts are differing nonblank sufficiency votes. Blank rows are unresolved. No final adjudication receipt was available, so even agreement is recorded as paired reviewer evidence.

| C009 form | Bytes | Rows | Filled verdicts | Uniquely linked questions | N=100 / N=399 exact question matches |
|---|---:|---:|---:|---:|---:|
| EVIDENCE | 205307 | 94 | 0 | 6 | 0 / 0 |
| SCOPE | 1062 | 6 | 0 | 6 | 0 / 2 |

Use NB24 as a parallel evidence-sufficiency audit, with separate fields for retrieval relevance, standalone support and scope ambiguity. Prioritize blind review of the 12 SPEC-03D weak same-Locator pairs and five boundary pairs. The discovered checkpoints do not label those 30 pairs. Preserve the locked N=100 and N=399 qrels and report SPEC-03E separately under its frozen metrics.

SPEC-03E completed with verdict `ADOPT_FOR_CANDIDATE_TRACK`. Its candidate-track decision uses frozen Recall metrics. NB24 votes did not enter parameter selection, qrels or the adoption gate.

Verify with `python3 -B benchmarks/track4_recall/check_nb24_overlap.py --check` while the referenced local checkpoint files are available.
