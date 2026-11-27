# بنچمارک پایهٔ موتور RAG Finance در فاز ۲

## ۱. خلاصهٔ ممیزی NB22 و NB23

**معماری.** مسیر C018 منطق C013 برای بازیابی و C016 برای تولید پاسخ مستند را بسته‌بندی می‌کند. مسیر خصوصی V4 همان خانوادهٔ بازیابی را با چرخهٔ عمر پایدار E5، Tokenizer و ONNX و کش شمارش trigram اسناد اجرا می‌کند. مسیر Streamlit در [app.py](../../app.py) به `RAGPipeline.ask`، embedding آروان و Qdrant محلی فاز یک وصل است. مسیر معیار این گزارش موتور خصوصی NB23 V4 است.

- ورودی برداری با `intfloat/multilingual-e5-small`، پیشوند `query: `، بردار ۳۸۴بعدی نرمال و SentenceTransformer روی CPU ساخته می‌شود. شاخص Qdrant فاز ۲ دارای ۳٬۴۸۸ چانک `baseline_phase1_char_safe` با هدف ۱۲۰۰ کاراکتر، هم‌پوشانی ۲۰۰ کاراکتر و مرزهای ساختاری و Locator اعضا است.
- Dense100 و BM25 فارسی Sparse100 با min-max و وزن‌های ۰٫۴/۰٫۶ به Hybrid100 می‌رسند. Cross-Encoder `mmarco-mMiniLMv2-L12-H384-v1` از ONNX INT8 AVX2، CPU، batch چهارتایی، سقف ۵۱۲ توکن و threadهای ۴ درون‌عملگر و ۱ بین‌عملگر استفاده می‌کند. هر ۱۰۰ جفت تازه امتیاز می‌گیرند.
- RRF داخلی با ثابت ۱۰ و وزن ۰٫۷۵ رتبهٔ ONNX و ۰٫۲۵ رتبهٔ Hybrid اجرا می‌شود. ده رتبهٔ ابتدایی سهمیهٔ حداکثر یک عضو خارج از Pool50 دارند. RRF نهایی با وزن ۰٫۷۵ ترتیب سهمیه و ۰٫۲۵ رتبهٔ BM25 کاراکتری، Top10 را به Context و Locatorهای اعضا تبدیل می‌کند.
- Gateway مجاز آروان روی کد تولید C018 یک overlay برای generation و contextualizer می‌سازد. کد آن مدل `DeepSeek-V4-Flash` و دمای صفر را برای contextualizer نشان می‌دهد. آزمون حاضر اجرای لوکال مسیر private V4 است. مسیر زندهٔ Docker، شبکه، بازنویسی سابقهٔ گفتگو و فراخوانی مولد در اجرای محلی اندازه‌گیری نشدند. تنظیم deploy زنده از خواندن این فایل به‌تنهایی احراز نمی‌شود. [Embedding release](../../artifacts/phase2/embedding/embedding_release_v1.json) · [Reranker configuration](../../artifacts/phase2/reranking/reranker_configuration_v1.json) · [NB23](../../notebooks/phase2/23_phase3_handoff.ipynb)

**موارد رفع‌شده و باز.** NB22/C056 هم‌خوانی محاسبهٔ مستقل با اعداد رتبه‌بندی آرشیوی را تأیید کرد. NB22/C057 افت نسبت به گیت‌های تاریخی را ثبت کرد و مرجع C056 نیز اعتبار معنایی برچسب یا صحت کلی جواب را تأیید نکرد. در NB23، DEMO08 بارگذاری مکرر E5، Tokenizer و ONNX را برای Worker خصوصی رفع کرد. V4 کش شمارش trigram را با ورودی SHA‌دار و انتشار پس از ساخت کامل اضافه کرد. تست تاریخی با `NameError: PART` در بخش پایانی متوقف شد. رسید بازسازی ۱۴/۱۴ پرچم تطابق را ثبت کرد و پذیرش مستقل cleanup باز ماند. فایل `25_nb23_engine_repair_lab.ipynb` در این checkout صفر بایت است و شواهد اجرایی ندارد. اصلاح «واریس ← واریز» طبق SPEC برای Track 4 باقی می‌ماند. [NB22](../../notebooks/phase2/22_release_and_reproducibility.ipynb) · [NB23](../../notebooks/phase2/23_phase3_handoff.ipynb) · [ممیزی مالک](../../notebooks/phase2/NB23_Deep_Audit_FA_2026-11-24.md)

**اعداد تاریخی و مجموعهٔ مرجع.** این جدول بازخوانی C056 از رتبه‌بندی آرشیوی ۵۰ نامزدی است. MRR تاریخی بر تمام فهرست محاسبه شده و با MRR@10 اجرای جدید تفاوت دامنه دارد.

| C056 | پرسش | Recall@5 | Precision@5 | Recall@10 | Precision@10 | MRR@50 | nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development | ۲۶۶۴ | ۰٫۵۹۷۷۸۷ | ۰٫۲۰۱۵۷۷ | ۰٫۶۶۷۶۷۴ | ۰٫۱۱۵۰۱۵ | ۰٫۶۹۱۳۲۷ | ۰٫۵۹۸۸۳۴ |
| Test (تاریخی) | ۱۱۴۹ | ۰٫۵۷۰۱۷۳ | ۰٫۱۸۹۲۰۸ | ۰٫۶۳۴۳۱۸ | ۰٫۱۰۸۰۹۴ | ۰٫۶۶۰۲۳۸ | ۰٫۵۷۳۵۳۶ |

Test تاریخی در برابر گیت‌های NB22 یعنی Recall@10 برابر ۰٫۸۵ و nDCG@10 برابر ۰٫۷۵ مردود بود. این گیت‌های آرشیوی با گیت عدم افت Track 2 فرق دارند. ممیزی NB23 برای شش اجرای گرم V4 روی دو سؤال، میانگین ۱۸٫۹۷۶، میانهٔ ۱۹٫۰۸۴ و بیشینهٔ ۲۲٫۴۲۱ ثانیه برای Retrieval+Context گزارش کرده است. C014/C016 شواهد تولید پاسخ DeepSeek و HTTP 200 را ثبت کردند. امتیاز مستقل پاسخ یا استناد برای اجرای حاضر وجود ندارد. [رسید C056](../../reports/phase2/release/NB22.C056.retrieval_verification/C056.independent_retrieval_metric_verification.ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22.json) · [ممیزی NB23](../../notebooks/phase2/NB23_Deep_Audit_FA_2026-11-24.md)

**آزمایش‌های ردشده.** DEMO05 با کاهش ۱۰۰ جفت به ۲۰ جفت در ۳ مورد از ۱۲ سؤال آخرین شاهد را از دست داد. DEMO07 برای انتقال مدیریت Qdrant به Worker به سیگنال جداگانهٔ روشن برای هر دو سؤال نرسید. DEMO09 با مرتب‌سازی طول توکن به `CONTEXT_CHANGED` رسید. C197 مدل سبک‌تر واجد شرایط پیدا نکرد. C203 با سقف ۳۲۰، padding را ۸٫۲۲۵٪ کاهش داد که پایین‌تر از شرط ۱۰٪ بود و به آزمون CPU نرسید. [NB23](../../notebooks/phase2/23_phase3_handoff.ipynb) · [ممیزی NB23](../../notebooks/phase2/NB23_Deep_Audit_FA_2026-11-24.md)

## ۲. هویت نسخه، مجموعهٔ قفل‌شده و مسیر آروان

- پایهٔ `rag-phase2` روی `1e43edcab922f143e2314f171f641f6235330e6a` و شاخهٔ کاری `bench/baseline-latency-recall`.
- Golden Set با ۳۸۱۳ رکورد و SHA-256 برابر `b9ca18e710686ddca48a25c637840b716adb306717cafd8ec7c96ce9e182e6f2`. فیلد پرسش `evaluation_content.question` است. JSONL فیلد split ندارد. عضویت Development/Test از رسید C056 می‌آید. اتصال برچسب‌ها به چانک از برابری دقیق Locator canonical و هش C056 بازمحاسبه می‌شود. فقط Development در صف اجرا قرار می‌گیرد. [Golden v2](../../artifacts/phase2/golden_dataset_v2/golden_dataset_v2.jsonl)
- C018 با SHA-256 برابر `93233bfdf25e40684fd9120b82ec19c217695fdb632ed4a1f7d2bb2a3abcb17d` و private V4 با SHA-256 برابر `91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e`. V4 مستقیماً `retrieve_context` را از نسخهٔ تأییدشده اجرا می‌کند. Qdrant برای هر پرسش از یک کپی موقت با کنترل هش منطقی باز می‌شود. مسیر منبع شاخص و bundle فقط خوانده می‌شوند. نام مدل‌ها، نسخه‌ها و رسیدها در manifest ثبت می‌شوند.
- زمان محلی مسیر سریالی شامل امبدینگ تازه، اعتبارسنجی شاخص، بازیابی، ONNX، char_rrf و ساخت Context است. یک Worker به‌ازای هر اجرا ساخته می‌شود. کش پاسخ، امبدینگ پرسش و نتایج بازیابی خاموش است. مدل‌های بارشده و trigram ثابت اسناد در طول اجرا بازاستفاده می‌شوند. تنظیمات تاریخی NB18 برای cap و بودجهٔ Context با ساخت مستقیم Top10 در V4 تفاوت دارد. [NB18 config](../../artifacts/phase2/context_builder/context_builder_configuration_v1.json)

<!-- BEGIN MEASUREMENTS -->
هویت خلاصهٔ بارگذاری‌شده (SHA-256) برابر `fb6446c7ef1698d492b5ae9cd894e50f38887898162a58f7b45b594a66e79423`.
**وضعیت `SMOKE_ONLY`**. 2 از 2664 پرسش Development در Steady-state ثبت شد.
محیط `macOS-12.7.6-x86_64-i386-64bit` با 8 CPU منطقی، Python `3.11.3` و prefix `/Library/Frameworks/Python.framework/Versions/3.11`. ONNX `1.16.3` و Qdrant Client `1.18.0`.
مدل CPU و RAM طبق manifest به‌ترتیب `None` و `None` بایت هستند. مقدار None یعنی در sandbox قابل خواندن نبود.

## ۳. Latency تفکیک‌شده

| مرحله | میانگین ms | p50 ms | p90 ms | p95 ms | min ms | max ms | سهم ٪ |
|---|---:|---:|---:|---:|---:|---:|---:|
| `t_embedding_ms` | 48.131 | 48.131 | 59.080 | 60.448 | 34.444 | 61.817 | 0.190 |
| `t_dense_ms` | 6664.412 | 6664.412 | 6736.252 | 6745.232 | 6574.613 | 6754.212 | 26.296 |
| `t_preprocess_ms` | 0.178 | 0.178 | 0.199 | 0.202 | 0.152 | 0.204 | 0.001 |
| `t_sparse_ms` | 440.299 | 440.299 | 484.696 | 490.245 | 384.804 | 495.795 | 1.737 |
| `t_hybrid_fusion_ms` | 0.702 | 0.702 | 0.715 | 0.716 | 0.687 | 0.718 | 0.003 |
| `t_rerank_ms` | 16214.200 | 16214.200 | 16869.507 | 16951.420 | 15395.066 | 17033.334 | 63.978 |
| `t_char_ms` | 673.943 | 673.943 | 732.184 | 739.465 | 601.142 | 746.745 | 2.659 |
| `t_char_fusion_ms` | 1.474 | 1.474 | 1.660 | 1.683 | 1.243 | 1.706 | 0.006 |
| `t_context_build_ms` | 0.128 | 0.128 | 0.154 | 0.157 | 0.095 | 0.160 | 0.001 |
| `t_retrieval_ms` | 7780.832 | 7780.832 | 7838.629 | 7845.854 | 7708.585 | 7853.079 | 30.702 |
| `t_llm_total_ms` | — | — | — | — | — | — | — |
| `t_llm_ttft_ms` | — | — | — | — | — | — | — |
| `t_total_ms` | 25343.470 | 25343.470 | 25888.066 | 25956.140 | 24662.726 | 26024.215 | 100.000 |
| `t_unaccounted_ms` | 1300.002 | 1300.002 | 1341.972 | 1347.218 | 1247.540 | 1352.464 | 5.130 |

راه‌اندازی Worker برابر 27250.489 ms. Warmup جدا به ms برابر 29864.865.
Retrieval زیرجمع Dense، Sparse، char و دو Fusion است. Dense شامل کپی و کنترل منطقی Qdrant است. باقیمانده شامل اعتبارسنجی ورودی‌های ابتدای درخواست، ساخت رسید و سربار است. تولید و TTFT در اجرای آفلاین غایب‌اند.

## ۴. کیفیت پیش و پس از Rerank

| رتبه‌بندی | K | Recall | Precision | MRR@K | HitRate |
|---|---:|---:|---:|---:|---:|
| pre_rerank | 1 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| pre_rerank | 3 | 0.500000 | 0.166667 | 0.250000 | 0.500000 |
| pre_rerank | 5 | 0.500000 | 0.100000 | 0.250000 | 0.500000 |
| pre_rerank | 10 | 1.000000 | 0.100000 | 0.333333 | 1.000000 |
| post_rerank | 1 | 0.500000 | 0.500000 | 0.500000 | 0.500000 |
| post_rerank | 3 | 1.000000 | 0.333333 | 0.750000 | 1.000000 |
| post_rerank | 5 | 1.000000 | 0.200000 | 0.750000 | 1.000000 |
| post_rerank | 10 | 1.000000 | 0.100000 | 0.750000 | 1.000000 |
| final | 1 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| final | 3 | 1.000000 | 0.333333 | 0.500000 | 1.000000 |
| final | 5 | 1.000000 | 0.200000 | 0.500000 | 1.000000 |
| final | 10 | 1.000000 | 0.100000 | 0.500000 | 1.000000 |

Pre = Hybrid100. Post = ترتیب خام امتیاز ONNX روی ۱۰۰ نامزد. Final = Top10 پس از سهمیه و char_rrf. مخرج Recall تعداد چانک‌های مرتبط و مخرج Precision برابر K است. تجمیع به‌صورت macro روی نمونه‌ها انجام می‌شود. ارزیابی پاسخ و استناد در حالت retrieval-only اجرا نمی‌شود.

## ۵. گلوگاه‌ها و پرسش‌های کند

- `t_rerank_ms` با سهم 63.978٪.
- `t_dense_ms` با سهم 26.296٪.
- `t_char_ms` با سهم 2.659٪.
- p95_nearest_rank با `golden_v2_candidate_001c270319a5eb8ada793abe` و 26024.215 ms.
- max با `golden_v2_candidate_001c270319a5eb8ada793abe` و 26024.215 ms.

## ۶. گیت عدم افت Recall و بازتولید

| قلمرو | شرط | وضعیت |
|---|---|---|
| همان split، qrels و نقاط برش هر سه رتبه‌بندی | `Recall_new >= Recall_baseline` در هر برش | در انتظار اجرای کامل |

آستانهٔ عددی سرعت و دانش‌بنیان از آزمون محدود تعیین نمی‌شود.

دستور بازتولید اجرای ثبت‌شده

```sh
python3 -B benchmarks/baseline_v1/run_baseline.py --mode retrieval-only --warmup 1 --repeats 1 --limit 2 --out-dir /tmp/rag-baseline
```

دستور اجرای همهٔ پرسش‌های Development

```sh
python3 -B benchmarks/baseline_v1/run_baseline.py --mode retrieval-only --warmup 1 --repeats 1 --out-dir /tmp/rag-baseline-full
```

<!-- END MEASUREMENTS -->

## ۷. فایل‌ها و کار باقی‌مانده

- `benchmarks/baseline_v1/run_baseline.py` و `render_measurements.py` برای اجرا و بازتولید جداول.
- `benchmarks/baseline_v1/baseline_manifest.json`، `baseline_summary.json` و `results_per_query.jsonl` برای هویت اجرا، آمار و شواهد هر پرسش.
- `docs/benchmarks/BASELINE_RAG_PHASE2.md` برای ممیزی و گزارش. کد تولیدی موتور، فایل‌های شخصی و مخزن App تغییر نکرده‌اند.
- بعد از تکمیل Development، برابری نتیجه و استناد را روی مسیر آروان در آزمون جداگانه بررسی کنید. تعیین SLA و هدف دانش‌بنیان به دادهٔ کامل Development و پوشش ارزیابی پاسخ نیاز دارد.
