# ممیزی دارایی‌های محلی Smoke پنج‌پرسشی V4+G1

**مانع بایتی گزارش `47a4e4b` برطرف شد.** هر ۹ پین بیرونی، چهار ورودی `C011` و شش نسخهٔ ثبت‌شدهٔ Runtime با وضعیت محلی تطبیق دارند. Smoke همچنان اجرا نشده و `HOLD_BASELINE` برقرار است. نتیجه فقط از خواندن فایل‌ها، محاسبهٔ هش و Metadata بسته‌ها به‌دست آمد.

## مسیرها و هویت بایتی

مسیرهای `../` نسبت به ریشهٔ `RAG_finance` و `${HOME}` نسبت به حساب محلی‌اند. این دارایی‌ها بیرون checkout هستند. مسیر Blob واقعی فایل‌های کش پس از حل symlink در رسید JSON ثبت شده است. ستون هش، مقدار مورد انتظار و مشاهده‌شده را جدا نشان می‌دهد. E5 با الگوریتم موجودی canonical نوت‌بوک `notebooks/phase2/13_embedding_benchmark_closure_candidate.ipynb` بازحساب شد. این هش روی ده ورودی شامل مسیر نسبی، اندازه و SHA هر فایل است.

| مرجع مورد انتظار | مسیر مشاهده‌شده | SHA-256 مورد انتظار | SHA-256 مشاهده‌شده |
|---|---|---|---|
| `_RAG_finance_NB23_speed_quality_outputs/NB23_PERF_CACHE01_TRIGRAM_PRIVATE_V4/private_char_cache_engine.py` | `../_RAG_finance_NB23_speed_quality_outputs/NB23_PERF_CACHE01_TRIGRAM_PRIVATE_V4/private_char_cache_engine.py` | `91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e` | `91a1a34628f221f7f8bc892a0fb6a917328817dae1328856d84aad7f880f406e` |
| `_RAG_finance_NB22E_v4_outputs/C011.population_boundary.a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80.json` | `../_RAG_finance_NB22E_v4_outputs/C011.population_boundary.a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80.json` | `a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80` | `a3ffce372eab24e210bedae9b2b6087dc2493e45805c4c27836d223a6578fe80` |
| `intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3` | `${HOME}/.cache/huggingface/hub/models--intfloat--multilingual-e5-small/snapshots/614241f622f53c4eeff9890bdc4f31cfecc418b3` | `0a487b28bf6bee275240c12ddc31ac3639ed367138e2382c113045eba10d217c` | `0a487b28bf6bee275240c12ddc31ac3639ed367138e2382c113045eba10d217c` |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/onnx/model_quint8_avx2.onnx` | `${HOME}/.cache/huggingface/hub/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1/snapshots/1427fd652930e4ba29e8149678df786c240d8825/onnx/model_quint8_avx2.onnx` | `6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b` | `6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b` |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/config.json` | `${HOME}/.cache/huggingface/hub/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1/snapshots/1427fd652930e4ba29e8149678df786c240d8825/config.json` | `cc2cfe51aa3fd759d21d21acf5dfd6994aa67a3c9210636d22e143699d336c77` | `cc2cfe51aa3fd759d21d21acf5dfd6994aa67a3c9210636d22e143699d336c77` |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/special_tokens_map.json` | `${HOME}/.cache/huggingface/hub/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1/snapshots/1427fd652930e4ba29e8149678df786c240d8825/special_tokens_map.json` | `378eb3bf733eb16e65792d7e3fda5b8a4631387ca04d2015199c4d4f22ae554d` | `378eb3bf733eb16e65792d7e3fda5b8a4631387ca04d2015199c4d4f22ae554d` |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/tokenizer.json` | `${HOME}/.cache/huggingface/hub/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1/snapshots/1427fd652930e4ba29e8149678df786c240d8825/tokenizer.json` | `62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626` | `62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626` |
| `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1@1427fd652930e4ba29e8149678df786c240d8825/tokenizer_config.json` | `${HOME}/.cache/huggingface/hub/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1/snapshots/1427fd652930e4ba29e8149678df786c240d8825/tokenizer_config.json` | `e7fbfbfa6347b4e414c1cee50d142e2c2f9a895dad68b068ae83a8b564c3837e` | `e7fbfbfa6347b4e414c1cee50d142e2c2f9a895dad68b068ae83a8b564c3837e` |
| `_RAG_finance_C340_preflight_outputs/C340.frozen_template.f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9.json` | `../_RAG_finance_C340_preflight_outputs/C340.frozen_template.f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9.json` | `f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9` | `f72301a2309c5c66aa84b0a5ba3eda96dcee703e1d93d67c9df71e40942240d9` |


منبع پین‌ها `artifacts/phase3/checkpoints/00_phase2_handoff.json` و `benchmarks/baseline_v1/baseline_manifest.json` است. از خروجی NB22E فقط قرارداد پین‌شده و از خروجی NB23 فقط موتور خصوصی پین‌شده برای مسیر retrieval به‌کار می‌روند. C340 برای این Smoke لازم نیست. مسیرهای لود از روی متن موتور بررسی شدند. موتور `snapshot_download` را با `local_files_only=True` فراخوانی می‌کند و ONNX را با `CPUExecutionProvider` می‌سازد. هیچ import از موتور یا کتابخانهٔ مدل انجام نشد.

## محیط مستقل و موانع باقیمانده

1. در دامنهٔ آزمایشگاه مجاز یک ریشهٔ موقت مستقل بسازید. زیر آن سه پوشه با نام‌های `RAG_finance`، `_RAG_finance_NB22E_v4_outputs` و `_RAG_finance_NB23_speed_quality_outputs` نگه دارید تا قرارداد مسیرهای نسبی `benchmarks/baseline_v1/run_baseline.py` حفظ شود. فقط فایل‌های لازم برای آزمایش را کپی کنید. C011 و فایل خصوصی موتور دقیقاً در همان مسیر نسبی کپی شوند. خروجی C340 برای retrieval وارد محیط نشود.
2. چهار ورودی C011، پوشه‌های Sparse و Dense/Qdrant موجود را با همان مسیر نسبی داخل کپی آزمایشگاه قرار دهید. Qdrant را از کپی خصوصی باز کنید. هویت بایتی مانیفست، Snapshot و inventory را دوباره بررسی کنید و در مرحلهٔ اجرا Collection و digest منطقی را بسنجید. Frozen V4، Qdrant مبدأ و شاخهٔ اصلی checkout هیچ مسیر نوشتن آزمایشگاه نیستند.
3. مسیر `HF_HOME/hub` آزمایشگاه را با همان ساختار `models--…/snapshots/<revision>` و فایل‌های پین‌شده پر کنید. محتوای فایل‌های cache symlink را کپی کنید تا آزمایش به Blobهای مشترک وابسته نماند. قبل از شروع Worker، `HF_HUB_OFFLINE=1` و `TRANSFORMERS_OFFLINE=1` را فعال و خروجی شبکه را در محیط آزمایشگاه مسدود کنید. Python همین محیط نسخه‌های C011 را گزارش می‌کند. بارگذاری کتابخانه‌های Native، مقدار CPU flags، ساخت Session، سلامت Worker و Cleanup هنوز در اجرای آزمایشگاهی احراز نشده‌اند.
4. در گام اجرایی بعد یک Runner retrieval-only برای همین طرح پیاده‌سازی و بازبینی شود. پنج شناسه و ترتیب AB/BA را از `benchmarks/track5_structural/v4_g1_live_smoke_preflight.json` بخواند، از ابزارگذاری Trace موجود برای Stageها و از قاعدهٔ فریز `G1_locator` فقط برای رتبهٔ دهم استفاده کند. Worker گرم و کپی Qdrant بین دو بازو مشترک باشند و هر پرسش در هر بازو یک‌بار رتبه‌بندی شود. بعد از هر اجرا، تفاوت Stage/Top‑10/Context/Locator با مرجع همان بازو و زمان ثبت شود. اعتبار منبع در Resolver و استناد پاسخ از تغییر هش به‌تنهایی استنتاج نمی‌شود. آزمون Producer مستقل می‌ماند.

**مانع باقی‌مانده.** دارایی‌های لازم پیدا شدند. محیط کپی‌شده هنوز ساخته یا راه‌اندازی نشده است و اجرای موجود خط مبنا به‌تنهایی harness پنج‌پرسشی AB/BA برای G1 نیست. در این کامیت اجرای زنده، نصب، دانلود، API یا بازسازی Index انجام نشده است. شرط‌های پذیرش و نتیجهٔ پیشین `BLOCKED_BEFORE_EXECUTION` در رسید تاریخی تغییری نکرده‌اند.

## فرمان دقیق گام بعد

پیش از ساخت محیط و از ریشهٔ همین مخزن، این فرمان وضعیت امروز را با رسید بایتی مقایسه می‌کند و با اختلاف متوقف می‌شود:

```sh
set -o pipefail
python3 -B benchmarks/track5_structural/audit_v4_g1_local_assets.py   | cmp - benchmarks/track5_structural/v4_g1_local_asset_audit.json
```

این فرمان پیش‌بررسی قابل‌بازتولید مرحلهٔ بعد است. Runner زنده باید پیش از صدور فرمان Smoke ساخته و بازبینی شود. رسید JSON شامل مسیرهای واقعی قابل‌حل، پین‌های هر ورودی C011 و نسخه‌های مورد انتظار و مشاهده‌شده است.
