# گزارش جامع ممیزی و تحویل موتور RAG_finance
**تاریخ ممیزی** ۲۰۲۶-۱۲-۰۵. **دامنه** checkout محلی و تاریخچهٔ قابل دسترس از HEAD. وضعیت محیط‌های بیرونی از شواهد تاریخی نقل می‌شود. هیچ نوت‌بوک، موتور، Gateway یا آزمون سرور در این ممیزی اجرا نشد. نتایج Trackها از خروجی‌های ذخیره‌شده‌اند. کاربرد گزارش، انتقال وضعیت فنی به چت جدید است.

## ۱. وضعیت گیت، نقشهٔ شاخه‌ها و تاریخچهٔ کلیدی
- شاخهٔ فعال `feat/track5-structural-recall-85`، HEAD کامل `287a257b1caf401adb1b25a33a6cdaf81a99ab60`. پیش از ساخت گزارش، `git --no-optional-locks status --short --untracked-files=all` خالی بود.
- `main` مرجع اصلی، `rag-phase2` مبنای فاز دو، `bench/baseline-latency-recall` مسیر خط مبنا و Track 2، `feat/track4-recall-daneshbonyan` مسیر بسته‌شدن Track 4 و `backup/nb21-before-sync-c110245` نقطهٔ پشتیبان پیش از همگام‌سازی NB21 است. شاخهٔ فعال Track 5 و بستهٔ محلی P3M00 را در خود دارد. تگ‌ها از روی نام و SHA ثبت شده‌اند. `phase1-final` نشانگر فاز اول و `v1-demo-final` نشانگر دمو است. `nb20b-c28-review-bundle-v1` و `nb21c-c007-evidence-v1` نشانگر شواهد NB20B/NB21C هستند. هدف دقیق سایر تگ‌های تاریخی از نامشان احراز نشد. فهرست زیر تمام refs محلی این دو دسته است. ستون سوم در تگ annotate‌شده SHA مقصد است.
```text
refs/heads/backup/nb21-before-sync-c110245 c11024589cdbf479bb1951a25ab1a3366373e13d 
refs/heads/bench/baseline-latency-recall e452bdb12e4d3301836d6acb2c2e27c402b0b9b3 
refs/heads/feat/track4-recall-daneshbonyan b41811c751431894f879c36be5a51dc25d2ae532 
refs/heads/feat/track5-structural-recall-85 287a257b1caf401adb1b25a33a6cdaf81a99ab60 
refs/heads/main 9847b350d58a63954e4476686329568084b7726e 
refs/heads/rag-phase2 1e43edcab922f143e2314f171f641f6235330e6a 
refs/tags/dar_again dc8c56c1a690224df3336852ac0135128952389e 
refs/tags/input-test-1 878465ebcfd2849bcb778804ec610cf606d68d24 
refs/tags/nb20b-c28-review-bundle-v1 9847b350d58a63954e4476686329568084b7726e 
refs/tags/nb21c-c007-evidence-v1 974cbbe13c8e8035e7c38617ea043f8c55018212 
refs/tags/phase1-final f397a9af62c38417814e8ff7cfb7079810667b42 9847b350d58a63954e4476686329568084b7726e
refs/tags/sevencollection 878465ebcfd2849bcb778804ec610cf606d68d24 
refs/tags/uni-tehran 36319f7d6aaf690fe67a21249ab34b72fc6452ad 
refs/tags/v1-demo-final 9d58a77f1c2e10a9c15f8dcc9f8df8ffd359ac0a
```
- زنجیرهٔ زیر فقط از `HEAD` خوانده شد. `287a257` چهار فایل P3M00 را ثبت می‌کند. `3162588` ثبت خط مبنا، `9d0c447` شاهد AB/BA و `b41811c` بسته‌شدن Track 4 است.
```text
287a257 feat(p3m00): add reproducible handoff builder and M00 release lock artifacts
79b5668 adding this files for engine
3033dec feat(track5): finalize SPEC-04E-1B HOLD_BASELINE early-stop report
db8d528 feat(track5): finalize SPEC-04E-1B HOLD_BASELINE early-stop report
6e5a82f feat(track5): record SPEC-04E-1 cache permission block and reranker stall
7f00432 feat(track5): evaluate SPEC-04E reranker and embedding models on clean V4
f4a7e66 docs(track5): add SPEC-04D supervisor report
05a123c feat(track5): evaluate SPEC-04D BM25, dense and query expansion on clean V4
9f069d9 feat(track5): evaluate SPEC-04C structural chunking and same-locator retrieval
cc5c6ff feat(track5): add SPEC-04B isolated index builder, gate verifier, and control sanity run
b903010 feat(track5): create feat/track5-structural-recall-85 and SPEC-04A structural recall plan
b41811c docs(track4): close Track 4 with final Danesh-Bonyan summary and Codex-1 checklist
c143cf6 feat(track4): add SPEC-03G diagnostic coverage and same-locator expansion evaluation
a6275c8 bench(track4): add SPEC-03F live E2E timing verification for SPEC-03E rule
d8bbcd4 docs(track4): check NB24/C017 overlap with N=100/N=399 and SPEC-03D misses
c4be0bc feat(track4): validate frozen SPEC-03D rule on disjoint N=299 and N=399
e05df8e feat(track4): add SPEC-03D full rank trace and out-of-top100 coverage audit
66fe668 feat(track4): add SPEC-03C final fusion experiment and N=299/N=399 validation
eb84caf feat(track4): audit NB22 V4 lineage and NB12 golden dataset sources
773446b feat(track4): add SPEC-03B root-cause breakdown and N=100 recall lift experiment
ace146f feat(track4): commit SPEC-03A retrieval error and corpus typo audit
e452bdb docs(benchmarks): add final Track 2 speed summary
9d0c447 bench(speed): add interleaved AB/BA verification for Qdrant snapshot reuse
2df2071 bench(speed): evaluate worker-owned Qdrant snapshot reuse on locked N=100 gate
3162588 bench(baseline): lock N=100 fast-gate and completed baseline snapshot off rag-phase2
22c2b24 bench(baseline): add NB22/NB23 audit digest and locked latency-recall baseline v1
1e43edc just
d911085 just
026bb20 speed in engine
40ea325 countiing in nb23 for better motor
e98c84b last
7f1fb98 just
```

## ۲. معماری و خط مبنای Frozen V4 / HOLD_BASELINE
| مرحله | پیاده‌سازی و مرجع |
|---|---|
| Embedding | `intfloat/multilingual-e5-small`، ۳۸۴ بعد، پیشوندهای `query:` و `passage:` و L2، مستند در `artifacts/phase2/embedding/embedding_release_v1.json`. |
| Dense | Qdrant محلی، Collection `rag_finance_phase2_dense_v1`، Cosine و ۳۴۸۸ Point مطابق `artifacts/phase2/dense_index/dense_index_release_v1.json`. Clone و تأیید هویت در V4 وارد زمان Dense می‌شود. Track 2 بازاستفادهٔ کپی خصوصی Worker را سنجید. |
| Sparse | BM25 فارسی با `fa_join_zwnj_stopwords_v1`، `k1=1.20` و `b=0.30` طبق `data/phase2/index/sparse_index_v1/sparse_index_manifest.json`. |
| Hybrid | Dense100 و Sparse100، min-max و وزن ۰٫۴/۰٫۶، انتخاب ۱۰۰ نامزد، طبق `docs/benchmarks/BASELINE_RAG_PHASE2.md`. |
| Reranker | MiniLM ONNX INT8، `CPUExecutionProvider`، ۱۰۰ جفت، Batch=4، سقف ۵۱۲، ترد intra/inter برابر ۴/۱، ترتیب و padding فریز‌شده. |
| Char-RRF و Context | تلفیق quota/char با `k=10`، V4 با وزن quota برابر ۰٫۷۵ و وزن char برابر ۰٫۲۵ بر اساس `docs/track4/SPEC_03D_COVERAGE_AND_RANK_AUDIT.md`. کش Trigram اسناد در Worker گرم و ساخت Context از ده نتیجه. `artifacts/phase2/context_builder/context_builder_release_v1.json` شاهد مرحله‌ای NB18/NB19 است. |
| Producer و Policy | `src/generation/arvan_generator.py` و `src/generation/policies/answer_action_policy_v2.json` نمونه‌های کد و Policy مخزن‌اند. اجرای تاریخی NB23/C016 با DeepSeek‑V4‑Flash و قالب C340 انجام شد. بنچمارک خط مبنا retrieval-only تا Context است. |
| مسیرهای قابل تمایز | `src/pipeline/rag_pipeline.py` مسیر عمومی، `src/pipeline/nb22e_product_route_v1.py` مسیر پژوهشی محصول و `src/pipeline/char_rrf_development_local_startup.py` راه‌اندازی محلی با پین مدل‌اند. C018 Runner نسخه‌دار جداست و موتور خصوصی V4 فایل مستقل دیگری است. مرجع `docs/track4/NB22_V4_AND_NB12_GOLDEN_AUDIT.md` و ممیزی عمیق NB23. |

**موجودی محل دارایی‌ها.** Golden، خروجی‌های قفل‌شدهٔ بنچمارک، Schema و Fixture در گیت ثبت شده‌اند. Chunk فریز‌شده، Snapshot Qdrant، دادهٔ Sparse در مسیر اصلی و رسیدهای اجرایی NB23 روی دیسک این checkout وجود دارند، ولی در گیت ثبت نشده‌اند. نسخه‌های Sparse documents/postings زیر `notebooks/phase2/data/phase2/index/sparse_index_v1/` ثبت شده‌اند. فهرست جاری پین‌های بیرونی از Checkpoint استخراج شده است.

| دارایی | SHA-256 ثبت‌شده | دامنهٔ هش | وضعیت |
|---|---|---|---|
| `_RAG_finance_NB23_speed_quality_outputs/NB23_PERF_CACHE01_TRIGRAM_PRIVATE_V4/private_char_cache_engine.py` | `91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e` | `file_bytes` | external / not in checkout |
| `_RAG_finance_NB22E_v4_outputs/C011.population_boundary.a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80.json` | `a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80` | `file_bytes` | external / not in checkout |
| `intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3` | `0a487b28bf6bee275240c12ddc31ac3639ed367138e2382c113045eba10d217c` | `snapshot_content_identity` | external / not in checkout |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/onnx/model_quint8_avx2.onnx` | `6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b` | `file_bytes` | external / not in checkout |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/config.json` | `cc2cfe51aa3fd759d21d21acf5dfd6994aa67a3c9210636d22e143699d336c77` | `file_bytes` | external / not in checkout |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/special_tokens_map.json` | `378eb3bf733eb16e65792d7e3fda5b8a4631387ca04d2015199c4d4f22ae554d` | `file_bytes` | external / not in checkout |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/tokenizer.json` | `62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626` | `file_bytes` | external / not in checkout |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/tokenizer_config.json` | `e7fbfbfa6347b4e414c1cee50d142e2c2f9a895dad68b068ae83a8b564c3837e` | `file_bytes` | external / not in checkout |
| `_RAG_finance_C340_preflight_outputs/C340.frozen_template.f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9.json` | `f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9` | `file_bytes` | external / not in checkout |

**تمام پین‌ها و تنظیمات مانیفست مبنا.** دادهٔ زیر عیناً از ساختار JSON `benchmarks/baseline_v1/baseline_manifest.json` بازنمایی شده است. SHA بایتی خود مانیفست `9859abe5213e6956f7f5bd5e5519ab49c06b516d5e813bf3abe203cea73a2d33` است.
```json
{
  "base_branch": "rag-phase2",
  "base_git_sha": "1e43edcab922f143e2314f171f641f6235330e6a",
  "working_branch": "bench/baseline-latency-recall",
  "run_git_sha": "1e43edcab922f143e2314f171f641f6235330e6a",
  "timestamp_utc": "2026-11-27T17:13:10.145883+00:00",
  "engine": {
    "path": "_RAG_finance_NB23_speed_quality_outputs/NB23_PERF_CACHE01_TRIGRAM_PRIVATE_V4/private_char_cache_engine.py",
    "sha256": "91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e",
    "entry_point": "retrieve_context",
    "c011": {
      "filename": "C011.population_boundary.a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80.json",
      "sha256": "a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80"
    }
  },
  "dataset": {
    "golden": {
      "bytes": 10049406,
      "file_bytes_sha256": "b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2",
      "matches_prior_binding": true,
      "path": "artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl",
      "records": 3813
    },
    "split_receipt": {
      "path": "reports/phase2/release/NB22.C056.retrieval_verification/C056.independent_retrieval_metric_verification.ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22.json",
      "sha256": "ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22"
    },
    "split_counts": {
      "development": 2664,
      "test": 1149
    },
    "split": "development",
    "development_ids_sha256": "589f440d93f1cfd7ca75b552642bc496a1fbb5e428524697bb86c85ad9a9822d",
    "gold_mapping_sha256": "42216f67665cfc50697789dffe4eb550839ee22bcbfc0489accc407519dad4d1",
    "question_field": "evaluation_content.question",
    "source_has_split_field": false
  },
  "environment": {
    "os": "macOS-12.7.6-x86_64-i386-64bit",
    "machine": "x86_64",
    "cpu_count": 8,
    "ram_bytes": null,
    "cpu_model": null,
    "python": "3.11.3 (v3.11.3:f3909b8bc8, Apr  4 2023, 20:12:10) [Clang 13.0.0 (clang-1300.0.29.30)]",
    "venv": "/Library/Frameworks/Python.framework/Versions/3.11",
    "packages": {
      "onnxruntime": "1.16.3",
      "qdrant-client": "1.18.0",
      "numpy": "1.24.3",
      "transformers": "4.53.2",
      "tokenizers": "0.21.2",
      "sentence-transformers": "5.0.0"
    }
  },
  "settings": {
    "embedding": "intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3",
    "onnx": {
      "model_alias_relative_inside_snapshot": "onnx/model_quint8_avx2.onnx",
      "model_id": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
      "model_sha256": "6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b",
      "model_size_bytes": 118620016,
      "revision": "1427fd652930e4ba29e8149678df786c240d8825",
      "tokenizer": {
        "files": {
          "config.json": {
            "sha256": "cc2cfe51aa3fd759d21d21acf5dfd6994aa67a3c9210636d22e143699d336c77",
            "size_bytes": 891
          },
          "special_tokens_map.json": {
            "sha256": "378eb3bf733eb16e65792d7e3fda5b8a4631387ca04d2015199c4d4f22ae554d",
            "size_bytes": 239
          },
          "tokenizer.json": {
            "sha256": "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626",
            "size_bytes": 17082660
          },
          "tokenizer_config.json": {
            "sha256": "e7fbfbfa6347b4e414c1cee50d142e2c2f9a895dad68b068ae83a8b564c3837e",
            "size_bytes": 435
          }
        },
        "is_fast": true,
        "local_files_only": true,
        "model_snapshot_revision": "1427fd652930e4ba29e8149678df786c240d8825",
        "tokenizer_class": "XLMRobertaTokenizerFast",
        "trust_remote_code": false
      },
      "tokenizer_identity_sha256": "34ab0082bf9db105fafe2b0e581339e820c2a3748d4d826a2f8de6b17def9325"
    },
    "backend": "Qdrant local snapshot clone",
    "depths": {
      "hybrid": 100,
      "onnx_pairs": 100,
      "context": 10
    },
    "batch_size": 4,
    "max_length": 512,
    "onnx_threads": [
      4,
      1
    ],
    "cache": {
      "response": false,
      "query_embedding": false,
      "ranked_results": false,
      "document_trigrams": true
    },
    "mode": "retrieval-only",
    "warmup": 1,
    "repeats": 1,
    "limit": null
  },
  "notes": [
    "Dense includes Qdrant snapshot copy and logical digest verification.",
    "Preprocess covers the Persian sparse analyzer; char query normalization is in char.",
    "Retrieval is a subtotal. Unaccounted excludes non-overlapping measured stages only.",
    "Local line tracing is scoped to the frozen retrieval function.",
    "Local timing excludes gateway rewrite, generation, network and queueing."
  ],
  "reproduction": "python3 -B benchmarks/baseline_v1/run_baseline.py --mode retrieval-only --warmup 1 --repeats 1 --query-ids-file benchmarks/baseline_v1/locked_gate_100_ids.json --out-dir /tmp/rag-baseline-gate-repro",
  "status": "LOCKED_GATE_100_AND_COMPLETED_SNAPSHOT",
  "n_completed": 399,
  "n_gate": 100,
  "frozen_sha256": {
    "locked_gate_100_ids.json": "7da40406fc08d94b1a20b6e446340ab5dc4f585effb34cabe1dfa82a34550503",
    "results_per_query.jsonl": "d5ad0b49ae47d36b8bccf29c68bfd34130b2ae90a14d1a4fa1326764af453ae6",
    "results_per_query_completed.jsonl": "a0793db34ed1bdcd51e1fbbc8a6f57190dcd1c3f62148d4eddc437bac268a3fc",
    "baseline_summary.json": "5d67ccff11527f70a0f063093e36e213db6b7f4aee00a1580d8d2089030faf04",
    "baseline_summary_completed.json": "c832adb5cec69f2174ca209f70f6b35d500976364278a652d723f80ac4c03484"
  },
  "capture": {
    "pid": 88729,
    "termination": "SIGTERM",
    "incomplete_final_line_discarded": false,
    "source_jsonl_sha256": "71b1d78a80e9bc04d5da51dbfa727ae1d29e715cd6626a9be9af7672bb121262",
    "warmup_ms": 26458.074182999553
  }
}
```

## ۳. Golden Dataset و مجموعه‌های ارزیابی
- طبق `docs/track4/NB22_V4_AND_NB12_GOLDEN_AUDIT.md`، Golden v1 برابر ۵۷۳ ردیف و v2 برابر ۳۸۱۳ پرسش و ۳۹۲۴ Locator است. سؤال در `evaluation_content.question` است. Manifest تولید ۳۷۷۶ تولید اصلی، ۳۶ ترمیم هدف‌دار و یک ترمیم نهایی را ثبت کرده است. PASS ساختاری و معنایی تولیدکننده برای ۳۸۱۳ رکورد، شاهد مستقلی برای درستی پاسخ موتور نیست.
- ورودی‌ها `artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl` و `artifacts/phase2/golden_dataset_v2/golden_dataset_v2_manifest.json` هستند. رسید C056 در `dataset.split_receipt.path` مانیفست بخش ۲، ۲۶۶۴ Development و ۱۱۴۹ Test را می‌بندد. Golden ستون Split مستقل ندارد.
- `benchmarks/baseline_v1/locked_gate_100_ids.json` پیشوند مرتب N=399 است. N=299 باقیماندهٔ جدا و هر سه گروه از Development هستند. N=399 شامل انتخاب N=100 است. Traceها در `benchmarks/track4_recall/n100_full_rank_trace.jsonl` و `benchmarks/track4_recall/spec03e_n299_rank_trace.jsonl` قرار دارند.
- Frozen V4 در N=100/299/399 به‌ترتیب Recall نهایی `0.729000 / 0.674176 / 0.687916` و MRR `0.632984 / 0.697193 / 0.681101` دارد. شمار پرسش‌های کامل V4 در N=100 و N=399 برابر ۵۹ و ۲۱۲ است. پس از Stage انتخاب، ارزیابی گیت روی هر پرسش سالم مستقل است. مرجع `docs/track4/SPEC_03E_N299_VALIDATION.md` و `docs/track5/SPEC_04B_ISOLATED_INFRA_AND_CONTROL.md`.
- `docs/track4/NB24_C017_OVERLAP_CHECK.md` پنج کیس و ۵۰۰ جفت را گزارش می‌کند. ۳۸۲ توافق غیرخالی، ۱۷ اختلاف و ۱۰۱ حل‌نشده. همپوشانی N=100 و مجموعهٔ ۲۱ کیس/۳۰ جفت 03D صفر است. N=399 یک کیس/۱۰۰ جفت و فقط یک جفت دقیق qrels با رأی SUFFICIENT هر دو نفر دارد. بستهٔ کامل Blind و رسید داوری نهایی external / not in checkout گزارش شده‌اند.
- ضعف شواهد: ۱۲ جفت same-Locator با حمایت مستقل ضعیف و پنج جفت مرزی در ۳۰ مورد خارج کانال، نشانهٔ نیاز به داوری‌اند. معیار qrels فریز با معیار کفایت معنایی متفاوت است. غلط «واریس» در پیکرهٔ نمایه‌شده یک بار و «واریز» ۷۵ بار در ۵۵ Chunk دیده شد. هیچ‌کدام در پرسش‌های N=100 نبودند. اصلاح این مورد افزایش علّی نداد. `docs/track4/SPEC_03{A_ERROR_ANALYSIS,B_RECALL_IMPROVEMENT,D_COVERAGE_AND_RANK_AUDIT}.md`.

## ۴. نوت‌بوک‌های فاز ۲ و حکم شواهد
**دفتر هدف و خروجی نسخه‌های کلیدی.** برای NB00–NB21 حکم مشترک نقشه «پیاده‌سازی گزارش‌شده، پذیرش مستقل بررسی‌نشده» است. وظایف NB00 آماده‌سازی، NB01–06 سه مسیر ورود وب/کتاب/رونوشت و کنترل کیفیت، NB07–11 Schema/Lineage، نرمال‌سازی، حذف تکرار، Taxonomy و Chunking، NB12 Golden، NB13–18 مدل/نمایه‌های Dense و Sparse/Hybrid/Reranking/Context، NB19–20 تولید استنادی و ایمنی، و NB21 ارزیابی و Ablation هستند. سری آرشیوی NB12 به‌ترتیب پایلوت، بازبینی انسانی، تولید v1، بازخورد، بازسازی، رجیستری و تولید v2 را پوشش می‌دهد. شواهد Stageها در `data/Road_Maps/RAG_finance_Phase2_AsBuilt_FA.md` و `artifacts/phase2/` است.

| نسخه | خروجی و حکم مستند |
|---|---|
| NB22 / C055–C057 | کنترل پین‌ها، بازحساب مستقل رتبه و تحلیل Test. As-Built نتیجهٔ تاریخی Test Recall/nDCG برابر ۰٫۶۳۴۳/۰٫۵۷۳۵ در برابر هدف ۰٫۸۵/۰٫۷۵ و Gate با ۲ PASS، ۲ FAIL، ۱۲ BLOCKED ثبت می‌کند. |
| NB22B/C/D | B با RRF پین‌شده، Test Recall/nDCG برابر ۰٫۶۴۱۸/۰٫۵۸۰۳، زیر هدف. C تشخیص Dev با Recall=۰٫۶۷۷۹. D توسعهٔ واژگانی روی کل Dev با Recall/nDCG=۰٫۶۸۳۵/۰٫۶۱۱۶. |
| NB22E v1/v2 | v1 آزمایش‌های نخست Cross-Encoder و model400. v2 آزمون ۶۰ پرسش ONNX400 با افت، BGE Top40 با بهبود تکرارنشده روی گروه دوم و حفظ مبنا. |
| NB22E v3/v4 | v3 تشخیص پس از C069 و مسیر Scoped با شواهد پاسخ و Citation. C042–C044 از تعریف دیگری برای relevance استفاده کردند. v4 در H17R اتصال Locator را برای ۱۸۸۴ Dev ثبت کرد. H21 سقف Hybrid را از ۰٫۸۰۸۸۶۱۹۸۷ به ۰٫۸۰۷۱۱۱۵۷۶ کاهش داد. H22F آزمون ۰۹ و H23/H24 منشأ افت را بررسی کردند. |
| NB22F | Fit/Validation/Check برابر ۱۵۰۷/۵۳۳/۶۲۴ همگی Development. Baseline برنده. Check Recall/nDCG برابر ۰٫۶۹۵۹۷۰۶۹۶/۰٫۶۰۳۸۴۴۰۹۹. |
| NB23 C009/C010/C011/C012 | ۴۱ Contract fixture با ۱۵ مثبت و ۲۶ منفی. C010 دارای ۱۹ آزمون فرضی و صفر آزمون واقعی بین نسخه‌ها. C011 دارای ۱۲ گفت‌وگو، ۱۳ Turn و ۲۳ آزمون ساختاری. C012 با ۵۴ PASS مستقل Draft و حکم رسمی BLOCKED. |
| NB23 C013/C016 | C013 بازیابی تازه در ۸۴٫۹۸۵ ثانیه و ۱۰/۱۰ Member Locator. C016 پاسخ تاریخی HTTP 200 با حکم `CITATION_STRUCTURE_PASS_SEMANTIC_REVIEW_PENDING`. C017 بازبینی ۵/۵ ادعا را ثبت کرد و `PENDING_ON_STAGING` ماند. |
| NB23 C018/C031 | C018 بستهٔ Runner از C013 و C016 ساخت. مسیر بیرونی `_RAG_finance_NB22E_v4_outputs/MVP_engine_bundles/93233bfdf25e40684fd9120b82ec19c217695fdb632ed4a1f7d2bb2a3abcb17d/rag_engine.py` با SHA درج‌شده در مسیر external / not in checkout است. C031 مقایسهٔ سخت‌افزار تا `TRIAL_SSH_MISSING` پیش رفت. |
| NB24 | ممیزی مرجع و کفایت شاهد، اتصال محدود C017 به cohortها. اعداد در بخش ۳ و `docs/track4/NB24_C017_OVERLAP_CHECK.md`. |
| NB25 | دفتر اجرایی discovery، بنچمارک و ممیزی Track 2/4 و تحویل‌ها. خروجی BENCH.C003 حکم `ADOPT_FOR_PRODUCTION_TRACK` از SPEC‑02C را بازخوانی می‌کند. probe موفق تاریخی CPU در بخش ۶. از شمار اجرای سلول‌ها حکم کلی پذیرش نتیجه نمی‌شود. |
| ممیزی عمیق NB23 | `notebooks/phase2/NB23_Deep_Audit_FA_2026-11-24.md`، ۶ جفت V4 با میانه ۱۹٫۰۸۴ ثانیه تا Context، ۱۴/۱۴ پرچم ذخیره‌شده، خطای پایانی `NameError: name 'PART' is not defined`، نبود results.json اصلی و `NATIVE_CLOSE_RECEIPT=NOT_INDEPENDENTLY_ATTESTED`. حکم تاریخی `FORMAL_ACCEPTANCE=PENDING_SUPERVISOR`. |

مرجع نسخه‌های NB22 و هم‌ترازی نسخه‌ها `docs/track4/NB22_V4_AND_NB12_GOLDEN_AUDIT.md` است. مرجع C009 تا C012 `notebooks/phase2/checklist/NB23_phase3_handoff_checklist_fa_UPDATED.md` و خود NB23 است. فهرست زیر همهٔ مسیرهای ثبت‌شده و فایل‌های موجود محلی با پسوند ipynb را شامل می‌شود. شمارش اجرا و خطا فقط از JSON ذخیره‌شده است.

| مسیر | سلول / اجرای ذخیره‌شده / سلول خطادار |
|---|---|
| `notebooks/phase2/00_environment_and_baseline.ipynb` | 30 / 11 / 0 |
| `notebooks/phase2/01_website_ingestion.ipynb` | 175 / 82 / 0 |
| `notebooks/phase2/02_website_acceptance.ipynb` | 88 / 36 / 0 |
| `notebooks/phase2/03_book_inventory.ipynb` | 40 / 20 / 0 |
| `notebooks/phase2/04_book_ingestion.ipynb` | 40 / 20 / 0 |
| `notebooks/phase2/05_transcript_inventory.ipynb` | 41 / 20 / 0 |
| `notebooks/phase2/06_transcript_ingestion.ipynb` | 99 / 49 / 0 |
| `notebooks/phase2/07_unified_schema_and_lineage.ipynb` | 61 / 30 / 0 |
| `notebooks/phase2/08_persian_normalization.ipynb` | 47 / 23 / 0 |
| `notebooks/phase2/09_deduplication_and_quality.ipynb` | 89 / 43 / 0 |
| `notebooks/phase2/10_taxonomy_and_knowledge_engineering.ipynb` | 90 / 44 / 0 |
| `notebooks/phase2/11_chunking_benchmark.ipynb` | 55 / 26 / 0 |
| `notebooks/phase2/12_golden_dataset.ipynb` | 20 / 12 / 0 |
| `notebooks/phase2/13_embedding_benchmark.ipynb` | 140 / 69 / 0 |
| `notebooks/phase2/13_embedding_benchmark_closure_candidate.ipynb` | 147 / 73 / 0 |
| `notebooks/phase2/14_dense_index.ipynb` | 34 / 17 / 0 |
| `notebooks/phase2/15_sparse_index.ipynb` | 51 / 25 / 0 |
| `notebooks/phase2/16_hybrid_retrieval.ipynb` | 45 / 22 / 0 |
| `notebooks/phase2/17_reranking.ipynb` | 45 / 22 / 0 |
| `notebooks/phase2/18_context_builder.ipynb` | 188 / 93 / 0 |
| `notebooks/phase2/19_generation_and_citation.ipynb` | 480 / 239 / 0 |
| `notebooks/phase2/20_answerability_safety_confidence.ipynb` | 700 / 350 / 3 |
| `notebooks/phase2/20b_answerability_safety_confidence_scoped_review.ipynb` | 766 / 388 / 10 |
| `notebooks/phase2/20c_answerability_safety_confidence_audit_and_acceptance.ipynb` | 906 / 454 / 2 |
| `notebooks/phase2/21_evaluation_and_ablation.ipynb` | 694 / 56 / 1 |
| `notebooks/phase2/21b_evaluation_and_ablation_continued.ipynb` | 483 / 239 / 8 |
| `notebooks/phase2/21c_evaluation_and_ablation_continued.ipynb` | 172 / 87 / 0 |
| `notebooks/phase2/22_release_and_reproducibility.ipynb` | 117 / 58 / 0 |
| `notebooks/phase2/22b_quality_improvement_and_acceptance.ipynb` | 39 / 18 / 0 |
| `notebooks/phase2/22c_retrieval_diagnosis_and_improvement.ipynb` | 20 / 9 / 0 |
| `notebooks/phase2/22d_full_corpus_retrieval_expansion.ipynb` | 18 / 8 / 0 |
| `notebooks/phase2/22e_retrieval_experiment_lab_v1.ipynb` | 18 / 8 / 0 |
| `notebooks/phase2/22e_retrieval_experiment_lab_v2.ipynb` | 227 / 116 / 4 |
| `notebooks/phase2/22e_retrieval_experiment_lab_v3.ipynb` | 702 / 354 / 3 |
| `notebooks/phase2/22e_retrieval_experiment_lab_v4.ipynb` | 162 / 79 / 2 |
| `notebooks/phase2/22f_consolidated_retrieval_benchmark_v1.ipynb` | 18 / 8 / 0 |
| `notebooks/phase2/23_phase3_handoff.ipynb` | 220 / 125 / 8 |
| `notebooks/phase2/24_golden_reference_and_retrieval_metrics_audit.ipynb` | 37 / 17 / 0 |
| `notebooks/phase2/25_nb23_engine_repair_lab.ipynb` | 108 / 78 / 17 |
| `notebooks/phase2/API_connection_diagnostics_v1.ipynb` | 11 / 9 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12a_golden_dataset_initial.ipynb` | 282 / 141 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12b_golden_dataset_continuation_compact.ipynb` | 209 / 9 / 1 |
| `notebooks/phase2/archive/series12_notebooks/12c_human_review_for_author.ipynb` | 13 / 6 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12d_second_human_review.ipynb` | 28 / 10 / 1 |
| `notebooks/phase2/archive/series12_notebooks/12e_golden_dataset_full_generation.ipynb` | 154 / 78 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12f_author_feedback_integration.ipynb` | 29 / 4 / 1 |
| `notebooks/phase2/archive/series12_notebooks/12g_golden_dataset_quality_rebuild_lab.ipynb` | 32 / 18 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12g_golden_dataset_rebuild_clean.ipynb` | 50 / 40 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12h_pilot_and_expansion_audit.ipynb` | 84 / 41 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12i_claim_registry_and_knowledge_graph.ipynb` | 63 / 31 / 0 |
| `notebooks/phase2/archive/series12_notebooks/12j_golden_dataset_v2_registry_driven_rebuild.ipynb` | 126 / 59 / 1 |
| `notebooks/phase2/audit/phase2_roadmap_execution_audit.ipynb` | 48 / 25 / 0 |
| `notebooks/phase2/backup_versions/22b_quality_improvement_and_acceptance.ipynb` | 39 / 12 / 0 |
| `notebooks/phase2/backup_versions/23_phase3_handoff.ipynb` | 24 / 12 / 0 |

## ۵. ریشه‌یابی Track 4 و Track 5
مقادیر جدول Recall@10 نهایی هستند مگر خلاف آن ذکر شود. «—» یعنی سنجه در همان دامنه اندازه‌گیری نشده یا جدول شامل تحلیل توصیفی است. زمان زندهٔ retrieval تا Context با زمان Replay مدل قابل تجمیع نیست.

| آزمایش و مرجع زیر `docs/track4/` یا `docs/track5/` | پوشش و نتیجه | علت توقف یا حکم |
|---|---|---|
| 03A `SPEC_03A_ERROR_ANALYSIS.md` | N=100/399، ۴۰/۴۱ و ۱۷۷/۱۸۷ پرسش با نقص هم‌زمان pre-rerank | تحلیل خطا. هم‌وقوعی به معنی علت قطعی نیست. |
| 03B `SPEC_03B_RECALL_IMPROVEMENT.md` | orthography همان ۰٫۷۲۹۰۰۰ و MRR=۰٫۶۳۲۹۸۴. depth150: Recall=۰٫۷۲۷۳۳۳، MRR=۰٫۶۴۲۱۳۵، میانگین ۱۸۲۰۲٫۴۶۳ ms در ۱۰۰ اجرای زنده | Recall پیش/پس بهتر شد ولی Final افت کرد. اثر اصلاح رسم‌الخط صفر بود. |
| 03C `SPEC_03C_FINAL_FUSION_VALIDATION.md` | ۱۲ بازوی depth=۱/۳/۵، جایگاه ۸/۱۰، قید Hybrid Top10. Recall از ۰٫۷۲۴ تا ۰٫۷۲۹ و MRR=۰٫۶۳۲۹۸۴. بازوی منتخب چهار تغییر، Δ Replay=۰٫۰۰۰۸۱۹ ms | `HOLD_BASELINE`. هیچ افزایش Recall ثبت نشد. |
| 03D `SPEC_03D_COVERAGE_AND_RANK_AUDIT.md` | Trace صدتایی با parity صددرصد. از ۷۵ جفت pre-miss، ۴۰ داخل Hybrid رتبه ۱۱–۱۰۰، پنج حذف Fusion و ۳۰ بیرون دو کانال. ۲۸ Final miss داخل ONNX100، شامل ۱۷ مورد رتبهٔ ۶–۲۰ | گلوگاه هم پوشش و هم تبدیل به Top‑10 است. sweep وزن quota=۰٫۶۵ تا ۰٫۸۵ و promotion=۰/۱۰/۲۰؛ بهترین Recall اکتشافی ۰٫۷۴۰۶۶۷ در ۰٫۸۵/۲۰، نامزد فریز شده ۰٫۸۰/۱۰. |
| 03E `SPEC_03E_N299_VALIDATION.md` | N=100/299/399 Recall=۰٫۷۳۵۶۶۷/۰٫۶۷۵۵۶۹/۰٫۶۹۰۶۳۱ و MRR=۰٫۶۳۳۱۲۳/۰٫۶۹۶۲۱۸/۰٫۶۸۰۴۰۴ | Candidate track. N=100 یک افت از ۵۹ طبق ممیزی 03G، N=299 افت MRR به میزان ۰٫۰۰۰۹۷۵. |
| 03F `SPEC_03F_LIVE_E2E_TIMING.md` | N=15 درون مجموعهٔ انتخاب. Recall=۰٫۸۰۰۰۰۰→۰٫۸۷۷۷۷۸ و MRR=۰٫۷۰۵۵۵۶→۰٫۷۳۱۱۱۱. parity هر بازو ۱۵/۱۵. mean کل ۱۶۹۷۲٫۴۳۱→۱۸۸۶۶٫۹۶۴ ms، p95=۱۹۳۱۶٫۰۳۷→۲۶۱۱۵٫۶۸۹ ms | تأیید parity اجرایی نامزد با Replay. ۷/۱۵ زمان بهتر و Δ میانهٔ جفتی +۱۲٫۶۲۵ ms. |
| 03G `SPEC_03G_COVERAGE_AND_SAME_LOCATOR_EVAL.md` | G1 هم‌Locator/همسایه روی 03E، ۰٫۷۴۲۳۳۳، MRR=۰٫۶۳۲۱۲۳، یک افت ارثی از ۵۹ و بازیابی ۱/۳۰ هدف. روی V4 پاک، ۰٫۷۳۲۳۳۳ با MRR=۰٫۶۳۲۹۸۴، افت صفر و صفر جفت هدف. G2 کاراکتری ۴۰/۸۰ روی 03E، ۰٫۷۳۲۳۳۳ و روی V4، ۰٫۷۲۹۰۰۰ | گیت 03G پیشی‌گرفتن از 03E، MRR و سلامت فردی را هم‌زمان می‌خواست. هیچ بازو به N=299 یا اجرای زنده نرسید. |
| 04A `SPEC-04A-structural-recall-plan.md` | طرح، بدون اجرای بازو. سقف Hybrid موجود ۰٫۸۴۵ و Oracle پوشش ۳۰ جفت، مشروط به بازیابی کامل، ۰٫۸۶۲۳۳۳ | هدف N=100 برابر ۰٫۸۵ و N=399 برابر ۰٫۷۵ با سلامت فردی. |
| 04B `SPEC_04B_ISOLATED_INFRA_AND_CONTROL.md` | N=100، Hybrid=۰٫۸۴۵، Recall/MRR=۰٫۷۲۹۰۰۰/۰٫۶۳۲۹۸۴، ۰/۵۹ افت، parity صددرصد. کل mean/p50/p95=۲۳۵۰۷٫۰۵۰/۲۳۰۸۹٫۵۷۳/۳۰۰۰۵٫۸۷۴ ms | کنترل ایزوله PASS. تطابق ۱۷ فایل مرجع و پاک‌سازی ثبت شد. ۲۱۲ فقط roster کنترل شد. |
| 04C `SPEC_04C_STRUCTURAL_CHUNKING_EVAL.md` | N=100، sidecar هم‌Locator و همسایه، تا چهار تعویض و ±۲۲۰ کاراکتر ONNX. Hybrid=۰٫۸۴۸۳۳۳، Recall/MRR=۰٫۷۲۹۰۰۰/۰٫۶۳۳۵۴۰، ۰/۵۹ افت. زمان کل ۱۹۹۶۶٫۳۵۸/۱۷۲۵۷٫۱۷۲/۲۸۰۳۸٫۶۲۵ ms | ۱۰۳ تزریق، یک هدف در Hybrid و صفر در Final. هدف ۰٫۷۶ برآورده نشد. زمان‌ها serial و RSS از ۱۸۹۰٫۳۷۴ به ۲۲۶۱٫۳۶۱ MB رسید. |
| 04D `SPEC_04D_BM25_DENSE_EXPANSION.md` | N=100، Dense/Sparse150 + alias وزن‌دار. Hybrid=۰٫۸۵۰۰۰۰، Recall/MRR=۰٫۷۳۴۰۰۰/۰٫۶۳۵۹۸۴، ۱/۵۹ افت. کل ۲۳۶۳۱٫۸۵۳/۲۳۶۱۷٫۵۰۱/۳۱۶۹۴٫۶۵۷ ms | Dense دو، Sparse چهار، اجتماع شش و پس از Fusion فقط یک هدف. alias در ۲/۱۰۰ فعال شد. بازوی ترکیبی اثر مستقل alias را احراز نمی‌کند. |
| 04E `SPEC_04E_RERANKER_EMBEDDING_EVAL.md` | کنترل صدتایی منطبق. BGE v2-m3 دارای وزن و بدون ONNX حاضر، E5 فقط revision دیگر همان مدل، MiniLM-L6 انگلیسی | نامزد مناسب محلی برای دو Stage نبود و سنجهٔ نامزد ثبت نشد. |
| 04E‑1 `SPEC_04E1_BGEM3_CACHE_EVAL.md` | کش C055 دسترسی نداشت. reranker تا ۲۷/۱۰۰ پیش رفت. warmup=۲۸۷۰۴۱٫۸ ms و پرسش‌های ۲۵–۲۷ حدود ۲۹۹۵۸۴ تا ۳۳۴۷۰۹ ms | صفر ردیف ذخیره، کیفیت نهایی و گیت سلامت نامعلوم. |
| 04E‑1B A `SPEC_04E1B_SUPERVISOR_REPORT.md` | BGE-M3 1024d روی کپی مجاز، ۳۴۸۸ بردار قطعه و ۵۳۳ بردار پرسش. پوشش ۲۶/۱۰۰، ۶۳/۲۹۹، ۸۹/۳۹۹. کنترل/نامزد Recall=۰٫۷۳۳۳۳۳ ثابت، MRR=۰٫۵۸۲۲۶۵→۰٫۵۹۴۰۱۷، Hybrid=۰٫۹۳۵۸۹۷→۰٫۹۰۳۸۴۶، ۱/۱۶ افت. میانگین ۵۹۱۱۵٫۷۱۱ ms | پوشش ناقص، افت Hybrid و شکست سلامت. Pairing با reranker اجرا نشد. |
| 04E‑1B B `SPEC_04E1B_BGEM3_RERANKER_EVAL.md` | BGE reranker v2-m3، CPU FP32، ۲۷/۱۰۰ ذخیره. Recall=۰٫۷۰۳۷۰۴→۰٫۷۴۶۹۱۴ و MRR=۰٫۵۹۵۶۷۹→۰٫۶۱۳۵۸۰، ۱/۱۵ افت. mean/p50/p95=۲۷۸۵۹۸٫۴۶۱/۲۵۶۸۲۱٫۴۳۱/۴۱۰۹۲۰٫۲۷۲ ms. از ۱۳ جفت درون Hybrid، ۵ در برابر ۳ بازیافت | شکست قطعی سلامت و هزینهٔ ۴٫۶۴ دقیقه/پرسش. نامزد هیچ جفت بیرون Hybrid را بازیابی نکرد. N=299/399 اجرا نشد. |

منبع ماشین‌خوان جدول `benchmarks/track4_recall/spec03{b,c,d,e,f,g}*` و `benchmarks/track5_structural/spec04{b,c,d,e,e1,e1b}*` است. فهرست دقیق فایل‌ها در بخش ۹ آمده است.

## ۶. سرعت، کوانتایز، ONNX/AVX2 و باگ‌های معوق
- **SPEC‑01/01B.** N=100 mean/p50/p95 برابر ۲۰۱۳۱٫۴۹۵/۱۸۸۳۶٫۵۱۵/۲۸۵۸۴٫۸۷۰ ms. ONNX حدود ۶۴٪ و Dense حدود ۲۶٪. N=399 snapshot کامل از همان ترتیب. `benchmarks/baseline_v1/run_baseline.py` زمان مرحله‌ای، رتبه، Context hash، Recall/MRR و مشخصات CPU/Runtime را می‌نویسد.
- **SPEC‑02A.** Sweep ترد ۲/۴/۸ و parity ۵/۵ Top‑10/Context، Δ Recall صفر. ۴ ترد حفظ شد. **02B/02C** بازاستفادهٔ Worker-owned Qdrant و آزمون AB/BA با N=15، ۱۵/۱۵ برد و parity، کاهش میانگین ۲۴٫۳۹۵٪ و میانه ۲۶٫۹۶۲٪، Dense کمتر به‌اندازهٔ ۹۵۱۷٫۶۰۳ ms و افزایش RSS برابر ۸۴٫۳۰۴ MB. اسکریپت‌های `benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py` و `benchmarks/speed_exp_v1/run_interleaved_ab.py`.
- **SPEC‑02D/E/F.** Batch 2 در N=5، parity نهایی صفر و سود میانهٔ rerank منفی ۱٫۰۰۶٪. Batch 4 حفظ شد. ONNX برابر ۹۸٫۳۱۶٪ rerank و Tokenizer/Pad برابر ۱٫۴۵۶٪. دو اپراتور DynamicQuantizeMatMul و MatMulIntegerToFloat برابر ۷۲٫۰۴۶٪ زمان inference تحت پروفایل، parity ۵/۵. مرجع `docs/benchmarks/TRACK2_SPEED_SUMMARY.md` و `docs/benchmarks/SPEED_EXP_01_QDRANT_REUSE.md`.
- **NB23 مستقل از Track 2.** DEMO08 با E5/Tokenizer/Session پایدار از میانگین ۲۹٫۸۵۴ به ۲۴٫۱۶۵ ثانیه در شش جفت رسید. V4 Trigram از ۲۲٫۸۶۳ به ۱۸٫۹۷۶ ثانیه رسید، ولی نقص PART و Cleanup بخش ۴ باقی بود. DEMO05 با کاهش ۱۰۰→۲۰ جفت آخرین شاهد را در ۳/۱۲ پرسش از دست داد. DEMO09 با `CONTEXT_CHANGED` متوقف شد. C197 نامزد سبک واجد شرایط نداشت. C203 با ۸٫۲۲۵٪ کاهش Padding به شرط ۱۰٪ نرسید و CPU اجرا نشد. مرجع ممیزی عمیق NB23.
- **AVX2/VNNI.** خروجی ذخیره‌شده در `notebooks/phase2/25_nb23_engine_repair_lab.ipynb:635` چهار CPU، x86_64 و Xeon Ivy Bridge را با `SIMD flags:` خالی ثبت کرده است. فرمان همان سلول فقط `avx2|avx512` را استخراج کرده است. بنابراین AVX2 در آن محیط تاریخی مشاهده نشد. مقدار مستقل `VNNI=0` از این probe احراز نمی‌شود. داشتن فایل با نام avx2، شاهد استفاده از دستور AVX2 نیست. وضعیت سرور فعلی بررسی نشده است.
- **C031.** پیش‌شرط آزمون سرور آزمایشی مجاز، تطبیق SHA مدل و Tensorهای Q2/Q3، ۱۰۰ جفت، ۲۵ Batch چهارتایی، ترد ۴/۱ و تفکیک Session startup از run است. گیت مرحلهٔ بعد کاهش حداقل ۲۰٪ مجموع ONNX و حداکثر ۱۰٪ کندی هر سؤال است. Worker کامل باید Top‑10/Context/Locator، انحراف امتیاز، زمان و RSS را ثبت کند. پیش‌بررسی با `TRIAL_SSH_MISSING` ایستاد. C032B تغییر ORT 1.16.3→1.24.2 با ۱٫۹۹۲۸۷۷٪ بهبود و اختلاف امتیاز صفر، گیت سود تکرارپذیر را رد کرد و Worker کامل اجرا نشد. `notebooks/phase2/23_phase3_handoff.ipynb` سلول‌های C031 و C032B.
- **BUG-11/13/31 و GPU.** تعریف رسمی یا رسید بسته‌شدن این شناسه‌ها در منابع بررسی‌شده، از جمله NB25 و ممیزی عمیق، پیدا نشد. تطبیق شناسهٔ باگ با نقص PART، تغییر Batch یا C031 بدون سند معتبر نیست. فرمول یا عدد سربه‌سر GPU ثبت نشده است. محاسبه نیازمند بار و گیت کیفیت یکسان، توان عملیاتی، p95 و هزینهٔ هر میزبان در محیط مقصد است. شواهد CPU FP32 در 04E‑1B دربارهٔ مدل BGE است و نتیجهٔ عددی مقایسهٔ همان مدل روی GPU محسوب نمی‌شود.

## ۷. اتصال اپ، P3M00، M00/M07 و Issue #78
- کامیت `287a257` اسکریپت `scripts/phase3/build_p3m00_handoff.py` و سه خروجی را ثبت کرد. اجرای تاریخی ثبت‌شده ۴۱ PASS و صفر FAIL (۱۵ مثبت، ۲۶ منفی)، ۶۸ فایل منطبق با پین، ۱۷ فایل با هش مشاهده‌شده و ۹ پین بیرونی داشت. اجرای دوم همان سه خروجی را بایت‌به‌بایت تولید کرد. در این ممیزی فقط readback انجام شد. `source_git_head` در Lock به HEAD پیش از تولید اشاره می‌کند.
- `config/phase3/knowledge_release.lock` شامل هفت هش گروه شواهد، Schema، Collection و ۳۴۸۸ Point طبق رسید و مرجع Rollback به Frozen V4 است. `artifacts/phase3/checkpoints/00_phase2_handoff.json` نتیجهٔ ۴۱ آزمون و چهار شمارنده را ثبت می‌کند. `reports/phase3/phase2_compatibility_report.md` خلاصهٔ سازگاری و SHA Checkpoint را دارد.
- وضعیت `BLOCKED`، `release_id=null` و `accepted_for_phase3=false`. `hash_mismatch=0` و `broken_contract=0` در دامنهٔ آزموده‌شده. `broken_locator=null` و `invalid_attribution=null` و Smoke `NOT_EXECUTED`.
- C012/B01: `release_acceptance_gate=BLOCKED_NOT_ACCEPTED` و `ACTION26_GATE_RECORDED_RELEASE_NOT_ACCEPTED`. B02: `component_version_gate=BLOCKED_UNRESOLVED_COMPONENTS` برای `code`، `dataset_chunk`، `embedding_index`، `retrieval_reranker_context`، `model_prompt`، `policy`، `evaluation`. B03–B07 به Producer، Chunk/Evidence و Citation معنایی، Safety/Confidence/Provider، سازگاری و Smoke مربوط‌اند. مسیر دقیق رسید از `upstream_gate.path` در Checkpoint خوانده می‌شود.
- **M00** به مانیفست پذیرفته‌شده، `release_id` واقعی، تطبیق فایل‌ها و پین‌های بیرونی، آزمون قرارداد Producer، Locator سه نوع منبع، Attribution، Smoke زنده و ثبت ماتریس سازگاری وابسته است. چهار شمارنده باید صفر اندازه‌گیری‌شده باشند. C010 با صفر آزمون واقعی بین نسخه‌ها و بدون Schema قبلی تأییدشده، سازگاری را اثبات نکرده است.
- **M07** راه‌اندازی از Lock، هش و Schema، Collection نسخه‌دار، Point count و Payload، Locator/Attribution، رد Index بدون Release ID، Health/Warm-up، Fail-closed و Rollback بدون rebuild را می‌خواهد. Builder محلی همیشه پذیرش را false می‌نویسد. تصمیم رسمی به شواهد محیط اجرا نیاز دارد. مرجع `data/Road_Maps/RAG_finance_phase3_modular_execution_plan.md` بخش ۰۰/۰۷.
- متن Issue #78 و رسید نصب اپ در checkout احراز نشد. مخزن اپ و سرور خوانده نشدند. برچسب «DEPLOYED_IN_V0.2» در دفتر Track 4 از handoff نقل شده و رسید نصب مستقل در همان سند موجود نیست.

## ۸. پروندهٔ دانش‌بنیان و الزامات باز
| شاهد آماده | الزام باز و اثر |
|---|---|
| خط مبنای قفل‌شده با خروجی ردیفی، هش و گیت فردی | بهبود مستقل تا ۰٫۸۵ N=100 و ۰٫۷۵ rollup، ۰ افت در ۵۹/۲۱۲ و حفظ MRR و Recall@1/3/5. خروجی‌های C056 Test برای انتخاب نامزد استفاده نشوند. |
| Qdrant reuse با parity و زمان‌سنجی AB/BA، Replay و مقایسهٔ جداگانهٔ 03E/F | تأیید هدف سخت‌افزاری، p50/p95 و peak RSS، Startup، دسترسی و امنیت، رسید استقرار و Rollback واقعی. |
| Schema، Fixture و C006 با ۱۹۴۵۶ سند و ۱۷ تست ساختاری | resolve واقعی `Claim → Citation → Evidence/Chunk → Document/Locator`، مجوز انتشار منبع، نویسنده/سردبیر/گوینده، و صفر انتساب و Locator خراب در Suite بحرانی. |
| Golden و NB24 checkpoint محدود | داوری مستقل کفایت شاهد، تکمیل موارد اختلاف و حل‌نشده و گزارش کیفیت پاسخ و Citation در سطح Claim. نتایج تا Context به‌تنهایی این سنجه‌ها را تعیین نمی‌کنند. |
| P3M00 ثبت‌شده و قابل بازتولید در checkout دارای رسیدها | انتشار پذیرفته‌شده، حفظ provenance هفت گروه و تکمیل M00/M07. صدور نمرهٔ رسمی دانش‌بنیان از شواهد موجود احراز نشد. |

منابع پرونده `docs/track4/TRACK4_FINAL_DANESHBONYAN_SUMMARY.md`، `docs/track5/SPEC-04A-structural-recall-plan.md`، `docs/track4/NB24_C017_OVERLAP_CHECK.md` و `data/Road_Maps/RAG_finance_vs_ChatGPT_comparison_and_test_framework_fa.md` هستند.

## ۹. نمایهٔ مسیرها و اولویت گام‌های بعدی
۱. بازپخش قاعدهٔ فریز V4+G1 روی N=299 جدا و سپس AB/BA زنده. شاهد N=100 برابر ۰٫۷۳۲۳۳۳ با ۰/۵۹ و MRR ثابت است. پذیرش با حفظ گیت سلامت و بودجه. نامزد 03E و G1 روی 03E افت سالم دارند.
۲. اگر هدف افزایش معنی‌دار پوشش است، بازوی مستقل title/passage-aware با سهمیهٔ محدود، نگاشت child به شناسهٔ اصلی، حفظ سقف ۱۰۰ جفت و تفکیک alias از widening. نمونهٔ 04C به anchorهای موجود وابسته بود. در 04D پنج جفت از شش جفت هدف در Fusion حذف شدند. ابتدا توان حل این محدودیت را روی Trace و سپس در نمایهٔ ایزوله بسنجید.
۳. پین‌های بیرونی و Release بالادست را احراز کنید و Runtime Citation/Attribution، Smoke و Rollback را با رسید نسخه‌دار ببندید. داوری NB24 را مستقل از qrels فریز پیش ببرید.
۴. پس از تثبیت کیفیت، C031 را در میزبان آزمایشی با ثبت صریح CPU flags اجرا کنید. ابتدا اثر واقعی CPU دارای AVX2 را اندازه بگیرید. GPU یا کوانتایز تازه پس از گیت کیفیت و اندازه‌گیری جفت‌شدهٔ هزینه ارزش ارزیابی دارد. CPU FP32 04E‑1B هم افت سالم و هم بودجهٔ نامناسب داشت.

**مسیرهای دقیق کلیدی.** فهرست شامل اسناد Trackها، اجراکننده‌ها، نتایج و قفل‌ها، Schema/Fixture، کد موتور، آثار تحویل و مانیفست‌های Stage است. آرشیو نوت‌بوک‌ها در بخش ۴ آمده است.

- `artifacts/phase2/answerability_safety_confidence/work/outputs/manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20_existing_evidence_package_244f9e9de588e8cb/package_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20_full_context_review_batches_C300_v1/3dc436c3e71c8410/manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20_isolated_review_inputs_manifest_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20_targeted_followup_handoff_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20_test_manifest_chatgpt_recovery_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_adoption_manifest_C179_6df344dbc58cf6d8.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_continuation_manifest_C212_1767aa1de995983b.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_existing_output_batch_manifest_C151_72b67aec555cf57d.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_focused_resolution_v1/C301G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_pilot_resolution_v1/C299G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_scoped_review_v1/C283G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_scoped_review_v1/C285G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_scoped_review_v1/C287G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_scoped_review_v3/C290G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_gateway_scoped_review_v4/C292G.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20b_round2_private_manifest_C75_df158290c71b23e9.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20c_action15_reference_review_C243_v1/C243.manifest.a10301b46d8b3a30ec4e5d2a03988da08080444e4b1fa863620d4d3c6f1e5733.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/nb20c_action23_adjudication_packet_C316_v1/C316.manifest.402f7d7909406c3e6cd9978979e54a3c283e0a153f2f3d9d7942427f40d845b4.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/reference_review_request_v1/nb20_blinded_reference_request_manifest_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/answerability_safety_confidence/work/outputs/semantic_comparison_request_v1/nb20_semantic_comparison_manifest_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/context_builder/context_builder_release_v1.json`
- `artifacts/phase2/context_builder/nb19_context_builder_handoff_v1.json`
- `artifacts/phase2/dense_index/dense_index_release_v1.json`
- `artifacts/phase2/dense_index/nb16_dense_index_handoff_v1.json`
- `artifacts/phase2/embedding/embedding_release_v1.json`
- `artifacts/phase2/embedding/nb14_dense_index_handoff_v1.json`
- `artifacts/phase2/embedding_benchmark/b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2/arvan_query_rewrite_pilot_embeddings_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/embedding_benchmark/b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2/benchmark_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/embedding_benchmark/b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2/multilingual_e5_small_instructional_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/embedding_benchmark/df18bd384261400986e2c3bcdeda0cffa084243fb99f073c51396dbe2d9f2729/arvan_query_rewrite_pilot_embeddings_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/embedding_benchmark/df18bd384261400986e2c3bcdeda0cffa084243fb99f073c51396dbe2d9f2729/benchmark_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/embedding_benchmark/df18bd384261400986e2c3bcdeda0cffa084243fb99f073c51396dbe2d9f2729/multilingual_e5_small_instructional_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/evaluation_and_ablation/work/outputs/NB21B.C148.population_completeness_v1/C149.hundred_case_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/evaluation_and_ablation/work/outputs/NB21B.C202.two_stage_method_comparison/a866db34348d402009c837503599d7c1ecb182cc004e935ec1bf9ad3484fc1c1/C203.resume_manifest.f5db7a92d0303c6d93c92579e806e5e4bf7ef7d298e7ce47e082188708a4b47c.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/evaluation_and_ablation/work/outputs/NB21B.C202.two_stage_method_comparison/a866db34348d402009c837503599d7c1ecb182cc004e935ec1bf9ad3484fc1c1/C204.manifest.2cd439246acdbb00c1701298dadfa68c37b0d0cf82f4505152e2199ef4b7ab18.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/evaluation_and_ablation/work/outputs/NB21C.C006.test1149_offline_evidence_inventory/C007.extract.8d6059d0ec834177/C007.manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/evaluation_and_ablation/work/outputs/nb21_cache_only_engine_C303_v1/C303.manifest.b2d8f6adcee80a25cf17d4c0f9e5cf47d1681b66d3ea2775bc4ab99bb07182f5.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_handoff_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_manifest_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_manifest_v2.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_manifest_v3.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_manifest_v4.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_development_release_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/generation_and_citation/work/outputs/nb19_test_manifest_chatgpt_recovery_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl`
- `artifacts/phase2/golden_dataset_v2/golden_dataset_v2_manifest.json`
- `artifacts/phase2/golden_dataset_v2/twelve_series_consolidated_manifest_v1.json`
- `artifacts/phase2/hybrid_retrieval/hybrid_retrieval_release_v1.json`
- `artifacts/phase2/hybrid_retrieval/nb17_hybrid_retrieval_handoff_v1.json`
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C006.normalized_citation_resolver_test.5f58b92706266a0e4057d0167f3b9f3fe791aa0907348652aa413dff7cd05b23.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C008.normalized_source_version_lock.e3a3253958c0943bf62e74f87f5eea3a2f465c0b5d5445aae78dc994261b6f3c.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C008.normalized_version_trace_test.55ad7f023805e84e240e8114318461ab58b8871c370e3ac6a13446d2e7b19278.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C009.normalized_contract_test_report.6b09435a3fe659643bacab60f7631c75f781d1363abc4d22a370129799db4bd3.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C010.normalized_backward_compatibility_matrix.983b1b05cbcbc0f85d4c6017830e7f92d227846a0ecb681d50e11b44e02ae595.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C010.normalized_compatibility_drift_test.cd999a248b3aae85b6da50c88fffaf39115188db0d149757c24ffe43a547e782.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C012.normalized_evidence_index.2852c4b0fb747bd255efbab337ad5a27b4120861ce966dd8594ca2e52eb639d6.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/phase3_handoff/work/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C012.normalized_readiness_gate.b3a048271c1e20a9c8a156087ce8da132a5ea9dd293281df6c3646c5ddf81a27.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `artifacts/phase2/reranking/nb18_reranker_handoff_v1.json`
- `artifacts/phase2/reranking/reranker_release_v1.json`
- `artifacts/phase2/sparse_index/nb16_sparse_index_handoff_v1.json`
- `artifacts/phase2/sparse_index/sparse_index_release_v1.json`
- `artifacts/phase3/checkpoints/00_phase2_handoff.json`
- `benchmarks/baseline_v1/baseline_manifest.json`
- `benchmarks/baseline_v1/baseline_summary.json`
- `benchmarks/baseline_v1/baseline_summary_completed.json`
- `benchmarks/baseline_v1/locked_gate_100_ids.json`
- `benchmarks/baseline_v1/render_measurements.py`
- `benchmarks/baseline_v1/results_per_query.jsonl`
- `benchmarks/baseline_v1/results_per_query_completed.jsonl`
- `benchmarks/baseline_v1/run_baseline.py`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/exp_manifest.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/exp_summary.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/n5_gate/exp_manifest.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/n5_gate/exp_summary.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/n5_gate/results_per_query.jsonl`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse/results_per_query.jsonl`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse_interleaved/interleaved_manifest.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse_interleaved/interleaved_summary.json`
- `benchmarks/speed_exp_v1/qdrant_snapshot_reuse_interleaved/paired_results.jsonl`
- `benchmarks/speed_exp_v1/render_qdrant_report.py`
- `benchmarks/speed_exp_v1/run_interleaved_ab.py`
- `benchmarks/speed_exp_v1/run_qdrant_reuse_exp.py`
- `benchmarks/track4_recall/audit_notebook_lineage.py`
- `benchmarks/track4_recall/audit_spec03d.py`
- `benchmarks/track4_recall/check_nb24_overlap.py`
- `benchmarks/track4_recall/error_analysis_summary.json`
- `benchmarks/track4_recall/n100_full_rank_trace.jsonl`
- `benchmarks/track4_recall/nb22_nb12_audit.json`
- `benchmarks/track4_recall/nb24_c017_overlap.json`
- `benchmarks/track4_recall/render_spec03b.py`
- `benchmarks/track4_recall/run_spec03c.py`
- `benchmarks/track4_recall/run_spec03d.py`
- `benchmarks/track4_recall/run_spec03e.py`
- `benchmarks/track4_recall/run_spec03f_live_timing.py`
- `benchmarks/track4_recall/run_spec03g_coverage.py`
- `benchmarks/track4_recall/run_track4_exp.py`
- `benchmarks/track4_recall/spec03b_diagnostics.json`
- `benchmarks/track4_recall/spec03b_orthography_rows.jsonl`
- `benchmarks/track4_recall/spec03b_results.json`
- `benchmarks/track4_recall/spec03b_tuning_rows.jsonl`
- `benchmarks/track4_recall/spec03c_query_results.json`
- `benchmarks/track4_recall/spec03c_results.json`
- `benchmarks/track4_recall/spec03c_selection_lock.json`
- `benchmarks/track4_recall/spec03d_coverage_audit.json`
- `benchmarks/track4_recall/spec03e_n299_rank_trace.jsonl`
- `benchmarks/track4_recall/spec03e_results.json`
- `benchmarks/track4_recall/spec03e_rule_lock.json`
- `benchmarks/track4_recall/spec03f_live_timing.json`
- `benchmarks/track4_recall/spec03f_live_timing_rows.jsonl`
- `benchmarks/track4_recall/spec03g_coverage_results.json`
- `benchmarks/track4_recall/spec03g_coverage_rows.jsonl`
- `benchmarks/track4_recall/spec03g_selection_lock.json`
- `benchmarks/track4_recall/track4_final_summary.json`
- `benchmarks/track5_structural/build_isolated_index.py`
- `benchmarks/track5_structural/run_control.py`
- `benchmarks/track5_structural/run_spec04c.py`
- `benchmarks/track5_structural/run_spec04d.py`
- `benchmarks/track5_structural/run_spec04e1.py`
- `benchmarks/track5_structural/run_spec04e1b_cache.py`
- `benchmarks/track5_structural/run_spec04e1b_embedding.py`
- `benchmarks/track5_structural/run_spec04e1b_reranker.py`
- `benchmarks/track5_structural/run_spec04e_preflight.py`
- `benchmarks/track5_structural/spec04b_control_rows.jsonl`
- `benchmarks/track5_structural/spec04b_control_sanity.json`
- `benchmarks/track5_structural/spec04b_rollback_receipt.json`
- `benchmarks/track5_structural/spec04c_control_100_rollback.json`
- `benchmarks/track5_structural/spec04c_control_100_rows.jsonl`
- `benchmarks/track5_structural/spec04c_results.json`
- `benchmarks/track5_structural/spec04c_rule_lock.json`
- `benchmarks/track5_structural/spec04c_structure_100_rollback.json`
- `benchmarks/track5_structural/spec04c_structure_100_rows.jsonl`
- `benchmarks/track5_structural/spec04d_100_rollback.json`
- `benchmarks/track5_structural/spec04d_100_rows.jsonl`
- `benchmarks/track5_structural/spec04d_results.json`
- `benchmarks/track5_structural/spec04d_rule_lock.json`
- `benchmarks/track5_structural/spec04e1_results.json`
- `benchmarks/track5_structural/spec04e1b_cache_receipt.json`
- `benchmarks/track5_structural/spec04e1b_embedding_receipt.json`
- `benchmarks/track5_structural/spec04e1b_reranker_checkpoint.json`
- `benchmarks/track5_structural/spec04e1b_results.json`
- `benchmarks/track5_structural/spec04e_results.json`
- `benchmarks/track5_structural/summarize_spec04e1b.py`
- `benchmarks/track5_structural/verify_gates.py`
- `config/phase3/knowledge_release.lock`
- `data/Road_Maps/RAG_finance_Phase2_AsBuilt_FA.md`
- `data/Road_Maps/RAG_finance_phase3_modular_execution_plan.md`
- `data/Road_Maps/RAG_finance_vs_ChatGPT_comparison_and_test_framework_fa.md`
- `data/phase2/chatgpt_recovery_20261003/initial_1149/batch_manifests.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/chunks/nb11_benchmark_v1/baseline_phase1_char_safe_v1.jsonl` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/context/context_builder_v1/context_builder_manifest.json`
- `data/phase2/index/dense_index_v1/dense_index_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/index/dense_index_v1/snapshots/dense_index_v1_qdrant_snapshot.tar.gz` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/index/sparse_index_v1/sparse_documents_v1.jsonl` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/index/sparse_index_v1/sparse_index_manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/index/sparse_index_v1/sparse_postings_v1.jsonl` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/manifests/book_manifest_v1.json`
- `data/phase2/manifests/transcript_manifest_v1.json`
- `data/phase2/manifests/website_manifest_v1.json`
- `data/phase2/processed/documents_unified_v1.jsonl` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `data/phase2/retrieval/hybrid_retrieval_v1/hybrid_retrieval_manifest.json`
- `data/phase2/retrieval/reranker_v1/reranker_manifest.json`
- `docs/benchmarks/BASELINE_RAG_PHASE2.md`
- `docs/benchmarks/SPEED_EXP_01_QDRANT_REUSE.md`
- `docs/benchmarks/TRACK2_SPEED_SUMMARY.md`
- `docs/phase2/phase3_handoff/nb23/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C011.consumer_guide_fa.626e63801e472d81f7531c3be2f72a4d0c93bfe364278153ff47b4825c43f723.md`
- `docs/phase2/phase3_handoff/nb23/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C011.consumer_guide_fa.6ec85fa74ad81655cc576d1a8cfc53a20f87267c325074d6d248c4a724525df8.md`
- `docs/track4/NB22_V4_AND_NB12_GOLDEN_AUDIT.md`
- `docs/track4/NB24_C017_OVERLAP_CHECK.md`
- `docs/track4/SPEC_03A_ERROR_ANALYSIS.md`
- `docs/track4/SPEC_03B_RECALL_IMPROVEMENT.md`
- `docs/track4/SPEC_03C_FINAL_FUSION_VALIDATION.md`
- `docs/track4/SPEC_03D_COVERAGE_AND_RANK_AUDIT.md`
- `docs/track4/SPEC_03E_N299_VALIDATION.md`
- `docs/track4/SPEC_03F_LIVE_E2E_TIMING.md`
- `docs/track4/SPEC_03G_COVERAGE_AND_SAME_LOCATOR_EVAL.md`
- `docs/track4/TRACK4_FINAL_DANESHBONYAN_SUMMARY.md`
- `docs/track5/SPEC-04A-structural-recall-plan.md`
- `docs/track5/SPEC_04B_ISOLATED_INFRA_AND_CONTROL.md`
- `docs/track5/SPEC_04C_STRUCTURAL_CHUNKING_EVAL.md`
- `docs/track5/SPEC_04D_BM25_DENSE_EXPANSION.md`
- `docs/track5/SPEC_04D_SUPERVISOR_REPORT.md`
- `docs/track5/SPEC_04E1B_BGEM3_RERANKER_EVAL.md`
- `docs/track5/SPEC_04E1B_SUPERVISOR_REPORT.md`
- `docs/track5/SPEC_04E1_BGEM3_CACHE_EVAL.md`
- `docs/track5/SPEC_04E1_SUPERVISOR_REPORT.md`
- `docs/track5/SPEC_04E_RERANKER_EMBEDDING_EVAL.md`
- `docs/track5/SPEC_04E_SUPERVISOR_REPORT.md`
- `notebooks/phase2/NB23_Deep_Audit_FA_2026-11-24.md`
- `notebooks/phase2/checklist/NB23_phase3_handoff_checklist_fa_UPDATED.md`
- `notebooks/reports/NB23_DEMO02_03_04_Consolidated_RTL.md`
- `reports/phase2/chunking/evaluation_freeze_manifest_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/chunking/nb12_golden_dataset_handoff_v1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/evaluation/NB21C.C063.action38_freeze/C063.manifest.55df4fee657e897d950f97f1aa02d74f4ff672929af126f9f2aa5ed54912350e.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/evaluation/NB21C.C082.action46_handoff/9186bb5a30456486b29d521db1660b944c72bf8c4fcb9d816cf578b1937ea1d9/C082.manifest.212f8f411a5c39b693e108c5ba3100a291e40355625e60ab14bae343af88e174.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/evaluation/NB21C_C011_existing_review_sources_4388cbff8cda586f/manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/evaluation/NB21_actions01_49_reports/action_reports_manifest.json`
- `reports/phase2/evaluation/NB21_actions01_49_reports/source_manifest.json`
- `reports/phase2/quality_improvement/NB22B.v1/A13.derivative_technical_manifest.60270545d0066e9a83d3027895a504044304edf0fc2f3db134d06d67f2312804.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/quality_improvement/NB22E.lab.v3/C239.planning_input_manifest.a8d3c1ab4fb3143524fcfec2e58a9a2147ec9ccc120100d51f7d6a587892498c.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/quality_improvement/NB22E.lab.v3/C265.metric_binding_input_manifest.788edcd46daffe93f6d6a146e05edc6d06f3fc5a1eb39c232ef2dc3a04338436.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/quality_improvement/NB22E.lab.v3/C269.attribution_source_manifest.0ddf10dcfde2f4cb7ce67f9502e2cc4bf80f05f6c74f9a9fbe17c79426278812.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C026.action12/C026.initial_candidate_manifest.f19635c13a18c6317ee75ff87fb79d499c69a4b944225ed6e15def0708a98b80.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C027.cards/C027.derived_manifest.ca37ce0398b2862ab97ffb93423686cc16e9089ee090af0cc10c06525a916791.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C028.action18/C028.derived_manifest.7cdbfce63956037f9645163d8c2396661ccb5627634513bfb36a6980319f8a4e.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C039.action24/C039.historical_manifest_path_handling.5ec341d0cafc8419f4eb3be7bda1e091575f7436a255497da74cac907921db5c.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C039.action24/C039.nb19_development_manifest_v3.documentation_view.cbee9b2a98da4719128f08689fd2128ad1454cf0d22baafdadcc96264adfef05.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C039.action24/C039.nb19_development_manifest_v4.documentation_view.8f1cd512a6a731b10885e634e8fb68a1c958b1e0aa9c05196e0ba3e6325cb89c.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C045.action24/documentation_export.1098832cdc45490d6611dad3b787aac510858d78b2849ddee3bad84472eaa13d/manifest.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C045.action24/documentation_export.1098832cdc45490d6611dad3b787aac510858d78b2849ddee3bad84472eaa13d/provenance/redacted_manifest_view_1.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C045.action24/documentation_export.1098832cdc45490d6611dad3b787aac510858d78b2849ddee3bad84472eaa13d/provenance/redacted_manifest_view_2.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C046.action25/C046.local_checkpoint_manifest.8c1c4ea794a7a028d80dbc4d7f9e23cfc519cfae7a85b966b5d341b9ffbd875e.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C054.quality_disposition/C054.supplemented_NB23_handoff.f41ed8f332785201ec29a7e9ca6c7f60c122730044419d5b833745fca17c059f.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase2/release/NB22.C056.retrieval_verification/C056.independent_retrieval_metric_verification.ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22.json` — محلی، خارج از فایل‌های ثبت‌شده در گیت
- `reports/phase3/phase2_compatibility_report.md`
- `schemas/phase2/document.schema.json`
- `schemas/phase2/rag_citation.schema.json`
- `schemas/phase2/rag_request.schema.json`
- `schemas/phase2/rag_response.schema.json`
- `schemas/phase2/rag_status_policy.v1.json`
- `scripts/phase3/build_p3m00_handoff.py`
- `src/cache/__init__.py`
- `src/cache/rag_cache.py`
- `src/embeddings/__init__.py`
- `src/embeddings/arvan_embedder.py`
- `src/generation/__init__.py`
- `src/generation/answer_action_policy_v2.py`
- `src/generation/answer_action_policy_v2_1_candidate.py`
- `src/generation/arvan_generator.py`
- `src/generation/policies/answer_action_policy_v1.system.txt`
- `src/generation/policies/answer_action_policy_v2.json`
- `src/generation/policies/answer_action_policy_v2.system.txt`
- `src/generation/policies/answer_action_policy_v2_1_candidate.json`
- `src/generation/policies/answer_action_policy_v2_1_candidate.system.txt`
- `src/pipeline/__init__.py`
- `src/pipeline/char_rrf_development_local_startup.py`
- `src/pipeline/char_rrf_development_startup.py`
- `src/pipeline/char_rrf_route.py`
- `src/pipeline/nb22e_product_route_v1.py`
- `src/pipeline/rag_pipeline.py`
- `src/retrieval/__init__.py`
- `src/retrieval/qdrant_retriever.py`
- `tests/phase2/contracts/nb23/5e887e429a08bd6ca30297cc293912ddbd4b1b90f25f0ee0a2d894ee24cdc3d6/NB23.C009.contract_fixtures.d0294d2c2a383ceb021855260e403b04a19d1556d816ed289a51ed2aff871756.json`
