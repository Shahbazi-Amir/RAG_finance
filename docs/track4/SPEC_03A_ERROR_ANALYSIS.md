# SPEC-03A — Retrieval Error & Corpus Typo Audit (`واریس` vs `واریز`)

- **Branch:** `feat/track4-recall-daneshbonyan` (branched from `bench/baseline-latency-recall` @ `e452bdb`)
- **Status:** `COMPLETED_READ_ONLY_AUDIT` (no source/corpus mutation)

## 1. Recall@10 Breakdown (`N=100` vs `N=399`)

| Split | Stage | Recall@10 Mean | Perfect (`=1.0`) | Partial (`0..1`) | Zero (`=0.0`) | Missed (`<1.0`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| N=100 | pre_rerank | 0.660333 | 54 | 26 | 20 | 46 |
| N=100 | post_rerank | 0.689000 | 52 | 35 | 13 | 48 |
| N=100 | final | 0.729000 | 59 | 29 | 12 | 41 |
| N=399 | pre_rerank | 0.631525 | 195 | 117 | 87 | 204 |
| N=399 | post_rerank | 0.671661 | 200 | 140 | 59 | 199 |
| N=399 | final | 0.687916 | 212 | 129 | 58 | 187 |

## 2. Failure Mode Categories

| Category | N=100 | N=399 |
| :--- | ---: | ---: |
| `pre_rerank_complete_miss_0` | 12 | 53 |
| `pre_rerank_partial_miss_0_to_1` | 28 | 124 |
| `pre_to_post_rerank_drop` | 10 | 24 |
| `recovered_before_final` | 6 | 27 |

## 3. Orthography / Typo Audit (`واریس` vs `واریز`)

- Total `واریس` occurrences: **126** across **115** scanned text files.
- Action for `SPEC-03B`: evaluate query/corpus normalization or synonym/typo handling (`واریس` <-> `واریز`) and inspect pre-rerank candidate misses (`Recall@10 < 1.0`).
