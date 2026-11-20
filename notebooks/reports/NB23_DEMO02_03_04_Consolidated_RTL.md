<div dir="rtl" align="right" style="direction:rtl;text-align:right;line-height:1.9;">
<h2>گزارش تجمیعی DEMO-02 / DEMO-03 / DEMO-04 — ارزیابی آفلاین حذف یا محدودسازی ONNX</h2>
<p><strong>پروژه:</strong> RAG_finance | <strong>نوت‌بوک:</strong> NB23 | <strong>دامنه:</strong> Development | <strong>تاریخ تجمیع:</strong> ۲۰۲۶/۱۱/۱۹</p>
<p><strong>نوع سند:</strong> ثبت نتیجهٔ محاسبات ذخیره‌شده و تصمیم فنی؛ نه اجرای آزمایش جدید و نه پذیرش رسمی کیفیت.</p>
<h3>۱. خلاصهٔ اجرایی و تصمیم</h3>
<p>برای ۲٬۶۶۴ ردیف Development، چهار ورودی Golden، Chunks، Hybrid و Reranker با رسیدهای بایتی SHA-256 منطبق‌اند. اتصال شناسه/شاهد با H17R و C056 بازبینی شده است. مسیر <code>Hybrid10</code> در ۵۷۱ پرسش (۲۱٫۴۳٪) هیچ شاهد مرجعی در ده نامزد نخست ندارد؛ <code>Hybrid20</code> این عدد را به ۴۲۹ (۱۶٫۱۰٪) کاهش می‌دهد، ولی ۲۴۲ پرسش شاهد را فقط در رتبه‌های ۲۱ تا ۱۰۰ دارند. بنابراین پوشش ۲۰ نامزد بهتر است، اما بازسازی دقیق Top10 نهایی آن هنوز <strong>BLOCKED</strong> است.</p>
<p><strong>تصمیم جاری:</strong> Hybrid10 به‌عنوان نامزد اولیهٔ دمو کنار گذاشته شود. Hybrid20 فقط «نامزد ادامهٔ ممیزی آفلاین» است و هنوز مجوز آزمون خصوصی یا پذیرش کیفیت ندارد. علت توقف: منشأ امتیازهای آرشیوی برای هم‌ارزی با C018 ثابت نشده و ورودی <code>char_rrf</code> هم‌نسخه برای Development احراز نشده است.</p>
<p><strong>ملاحظهٔ اساسی:</strong> رتبه‌بند آرشیوی NB22E با Top10 نهایی C018 یکی نیست. کیفیت آن فقط مقایسهٔ توصیفی است، نه خط پایهٔ رسمی موتور فریز‌شده.</p>
<h3>۲. دامنه، منشأ و کنترل‌های داده</h3>
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>منبع / کنترل</th><th>نتیجهٔ ثبت‌شده</th><th>محدودیت</th></tr>
<tr><td>Development</td><td>۲٬۶۶۴ پرسش؛ ۲٬۶۶۴ ردیف معتبر؛ صفر کنارگذاری در V4</td><td>با <code>candidate_id</code> و ورودی‌های نسخه‌دار</td></tr>
<tr><td>Golden</td><td>۳٬۸۱۳ ردیف؛ تأیید SHA بایت</td><td>کل فایل شامل Development و بخش‌های دیگر است؛ فقط Development استفاده شد</td></tr>
<tr><td>Chunks</td><td>۳٬۴۸۸ قطعه؛ تأیید SHA بایت</td><td>مرجع تطبیق Locatorها</td></tr>
<tr><td>Hybrid</td><td>۳٬۸۱۳ ردیف؛ تأیید SHA بایت</td><td>نامزدهای ۱۰۰تایی با ترتیب ذخیره‌شده</td></tr>
<tr><td>Reranker آرشیوی</td><td>۳٬۸۱۳ ردیف؛ تأیید SHA بایت</td><td>رتبه‌بندی ۵۰ نامزد آرشیوی؛ نه C018</td></tr>
<tr><td>H17R</td><td>۱٬۸۸۴ ردیف با تطابق رتبهٔ شاهد تأییدشده</td><td>از زیرمجموعهٔ Development</td></tr>
<tr><td>C056</td><td>انطباق سنجه‌های آرشیوی با محاسبهٔ ردیفی</td><td>سنجش C018 نیست</td></tr>
<tr><td>هش سؤال</td><td><code>evaluation_content.question</code> با هش Hybrid در ۲٬۶۶۴/۲٬۶۶۴ ردیف منطبق است</td><td><code>golden.question</code> در ۲٬۶۶۴ مورد <code>None</code> بود؛ هش مستقیم آن معیار درستی نبود</td></tr>
<tr><td>C029/C030/C019</td><td>۱٬۱۱۶ ردیف تاریخی C019؛ هیچ اشتراک شناسه‌ای با Development معتبر در بررسی انجام‌شده</td><td>Parity اجرایی C018: <code>NOT_TESTED</code>؛ مقایسهٔ جفت‌شدهٔ معتبر C018: صفر موردِ احرازشده</td></tr>
</table>
<p><strong>پین‌های مرجع:</strong> C056=<code>ff6d6e136043929e0156e43f6ea75e65bd64f40ab7bcdafef90a4ba40901de22</code>؛ H14=<code>0b29b2383698bec623bd9130338068f82b37e4a434f7d442f402b4942cf7bc7e</code>؛ H17R=<code>0366f38f38997a69f33030144680d6f590862b4745543fbbeafe45a11dab4319</code>.</p>
<h3>۳. DEMO-02 — کیفیت ده نتیجهٔ اول Hybrid بدون ONNX</h3>
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>منبع</th><th>مخرج</th><th>Hybrid10 Recall@10</th><th>Hybrid10 nDCG@10</th><th>آرشیوی Recall@10</th><th>آرشیوی nDCG@10</th><th>پرسش بدون شاهد در Hybrid10</th></tr>
<tr><td>کتاب</td><td>۲۷۷</td><td>۰٫۷۸۸۸۰۹</td><td>۰٫۶۶۸۴۴۲</td><td>۰٫۸۳۷۵۴۵</td><td>۰٫۷۲۱۶۳۲</td><td>۵۰ (۱۸٫۰۵٪)</td></tr>
<tr><td>وب</td><td>۹۲۸</td><td>۰٫۶۸۳۱۶۱</td><td>۰٫۶۵۹۵۳۱</td><td>۰٫۶۹۵۹۹۶</td><td>۰٫۶۸۵۷۰۸</td><td>۸۲ (۸٫۸۴٪)</td></tr>
<tr><td>رونوشت</td><td>۱٬۴۵۹</td><td>۰٫۵۵۰۰۴۶</td><td>۰٫۴۳۶۲۵۰</td><td>۰٫۶۱۷۴۰۹</td><td>۰٫۵۲۰۲۶۴</td><td>۴۳۹ (۳۰٫۰۹٪)</td></tr>
<tr><td><strong>کل</strong></td><td><strong>۲٬۶۶۴</strong></td><td><strong>۰٫۶۲۱۲۴۳</strong></td><td><strong>۰٫۵۳۸۱۷۳</strong></td><td><strong>۰٫۶۶۷۶۷۴</strong></td><td><strong>۰٫۵۹۸۸۳۴</strong></td><td><strong>۵۷۱ (۲۱٫۴۳٪)</strong></td></tr>
</table>
<p>در قیاس فقط با Reranker آرشیوی: میانگین Recall@10 مسیر Hybrid10 به‌اندازهٔ ۰٫۰۴۶۴۳۱ و میانگین nDCG@10 به‌اندازهٔ ۰٫۰۶۰۶۶۱ کمتر بود. برای ۳۷۱ پرسش دست‌کم یک شاهد در Hybrid10 نسبت به Top10 آرشیوی حذف و برای ۱۸۶ پرسش دست‌کم یک شاهد اضافه شده بود؛ دو مجموعه لزوماً مجزا نیستند. این اعداد نباید به‌عنوان افت نسبت به C018 گزارش شوند.</p>
<h3>۴. DEMO-03 — پوشش ۲۰ نامزد اول، مستقل از امتیاز ONNX</h3>
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>منبع</th><th>مخرج</th><th>بدون شاهد Hybrid10</th><th>بدون شاهد Hybrid20</th><th>بدون شاهد Hybrid100</th><th>شاهد فقط در ۲۱..۱۰۰</th><th>Recall@20</th><th>سقف Recall@10 فقط از ۲۰ نامزد</th><th>سقف Recall@10 فقط از ۱۰۰ نامزد</th></tr>
<tr><td>کتاب</td><td>۲۷۷</td><td>۵۰</td><td>۳۳</td><td>۱۴</td><td>۱۹</td><td>۰٫۸۵۳۷۹۱</td><td>۰٫۸۵۳۷۹۱</td><td>۰٫۹۲۹۶۰۳</td></tr>
<tr><td>وب</td><td>۹۲۸</td><td>۸۲</td><td>۶۰</td><td>۱۱</td><td>۴۹</td><td>۰٫۷۲۴۸۵۰</td><td>۰٫۷۲۴۸۵۰</td><td>۰٫۸۳۰۴۲۴</td></tr>
<tr><td>رونوشت</td><td>۱٬۴۵۹</td><td>۴۳۹</td><td>۳۳۶</td><td>۱۶۲</td><td>۱۷۴</td><td>۰٫۶۲۱۶۳۰</td><td>۰٫۶۲۱۶۳۰</td><td>۰٫۷۷۲۲۲۴</td></tr>
<tr><td><strong>کل</strong></td><td><strong>۲٬۶۶۴</strong></td><td><strong>۵۷۱</strong></td><td><strong>۴۲۹</strong></td><td><strong>۱۸۷</strong></td><td><strong>۲۴۲</strong></td><td><strong>۰٫۶۸۱۷۲۶</strong></td><td><strong>۰٫۶۸۱۷۲۶</strong></td><td><strong>۰٫۸۰۸۸۶۲</strong></td></tr>
</table>
<p><strong>تفسیر دقیق:</strong> در Hybrid20، ۴۲۹/۲۶۶۴ = ۱۶٫۱۰٪ پرسش‌ها هیچ شاهدی ندارند. از این‌ها ۱۸۷ مورد حتی در Hybrid100 شاهد ندارند و <strong>۲۴۲ مورد</strong> شاهد را فقط در رتبه‌های ۲۱ تا ۱۰۰ دارند (کتاب ۱۹؛ وب ۴۹؛ رونوشت ۱۷۴). در <strong>۵۹۵</strong> پرسش دست‌کم یک شاهد در رتبه‌های ۲۱ تا ۱۰۰ قرار دارد، حتی اگر شاهد دیگری داخل ۲۰ نامزد نیز باشد. افزایش ۱۰ به ۲۰ نامزد، ۱۴۲ پرسش را از وضعیت «بدون هیچ شاهد» خارج می‌کند.</p>
<p><strong>تفاوت سه شاخص:</strong> <code>Recall@20</code> نسبت شاهدهای واقعی در ۲۰ نامزد را می‌سنجد. «سقف Recall@10 از ۲۰ نامزد» فرض می‌کند فقط همین ۲۰ نامزد قابلیت انتخاب دارند و می‌توان آن‌ها را به بهترین ترتیب چید؛ این سقف معادل Recall@20 شده چون در دادهٔ بررسی‌شده تعداد شاهدهای موجود در ۲۰ نامزد از ۱۰ بیشتر نبوده است. <strong>این سقف، سقف نهایی موتور دارای کانال Char نیست.</strong> کیفیت Top10 واقعی و زمان پاسخ هنوز اندازه‌گیری نشده‌اند.</p>
<h3>۵. DEMO-04 — منشأ امتیازها و امکان بازسازی دقیق انتخاب نهایی</h3>
<table border="1" cellspacing="0" cellpadding="6" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>مولفهٔ اعتبار</th><th>یافته</th><th>وضعیت</th></tr>
<tr><td>مدل ONNX در C018</td><td><code>cross-encoder/mmarco-mMiniLMv2-L12-H384-v1</code>، revision <code>1427fd652930e4ba29e8149678df786c240d8825</code>، SHA <code>6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b</code></td><td>منطبق با پین C018</td></tr>
<tr><td>منشأ امتیازهای Reranker آرشیوی</td><td>۲٬۶۶۴/۲٬۶۶۴ ردیف دارای امتیاز ۲۰ نامزد از نظر ساختاری؛ هش تنظیمات یکسان <code>8924c47c96bc52080ac0306daf272185a0c7c8eeb07d15a963058530badfa738</code>؛ فایل تنظیماتِ بایت‌منطبق یافت نشد</td><td>فاقد شاهدِ هم‌ارزی با C018</td></tr>
<tr><td>شناسهٔ سؤال و قطعه در Development</td><td>هش سؤال از <code>evaluation_content.question</code> در ۲٬۶۶۴/۲٬۶۶۴ منطبق؛ مجموعهٔ ۵۰ قطعهٔ آرشیوی از Hybrid Top50 آمده و ترتیب/شناسهٔ ۲۰ نامزد قابل اتصال است</td><td>منطبق در سطح دادهٔ آرشیوی</td></tr>
<tr><td>متن واقعی ورودی جفت برای تولید امتیازهای قدیمی</td><td>رسید SHA به ازای جفتِ سؤال و متن قطعه احراز نشده</td><td>فاقد شاهد</td></tr>
<tr><td>مدل/نسخهٔ توکنایزر آرشیوی</td><td>تطابق با فایل‌های پین‌شدهٔ توکنایزر C018 اثبات نشده</td><td>فاقد شاهد</td></tr>
<tr><td>روش برش و Batch</td><td>کد امتیازدهی تازهٔ NB22E با Batch=4، <code>padding=True</code>، <code>max_length=512</code> و استخراج خروجی اول با C018 هم‌خوان است</td><td>منطبق در سطح کد تازه؛ نه سند منشأ قدیمی</td></tr>
<tr><td>انتخاب نهایی ۲۰ جفت</td><td>رفتار ۸۰ نامزد فاقد امتیاز، سهمیه، بازرتبه‌بندی ثانویه و Char در C018 برای این حالت تعریف نشده است</td><td>فاقد قرارداد اجرایی تثبیت‌شده</td></tr>
<tr><td>رتبه/رسید <code>char_rrf</code> همان Development</td><td>در دادهٔ بررسی‌شده احراز نشد؛ C019 تاریخی به جمعیت مستقل ۱٬۱۱۶تایی مربوط است</td><td>فاقد شاهد</td></tr>
<tr><td>Parity دقیق Top10 نهایی C018</td><td>تعداد پرسش‌های دارای مقایسهٔ جفت‌شدهٔ معتبر: صفرِ احرازشده</td><td>فاقد شاهد؛ نه اثبات اختلاف صفر</td></tr>
</table>
<p><strong>نکته:</strong> <code>rag_finance_phase2_reranker_v1</code> شناسهٔ انتشار یکسانِ امتیازهای آرشیوی است، ولی به‌تنهایی نسخهٔ مدل، Tokenizer یا هش ورودی‌های تولیدکنندهٔ امتیاز را ثابت نمی‌کند. هیچ برآورد کیفیت با این امتیازها به‌عنوان «امتیاز C018» انجام نشده است.</p>
<h3>۶. قرارداد پیشنهادی برای مسیر خصوصی ۲۰ جفت (تصمیم‌نشده)</h3>
<ol>
<li>ورودی ثابت <code>Hybrid100</code> با ترتیب و شناسه‌های پین‌شده دریافت شود؛ فقط <code>Hybrid100[0:20]</code> به مدل ONNX داده شود.</li>
<li>برای ۲۰ مورد امتیازدار، رتبهٔ محلی ONNX با tie-break شناسهٔ قطعه محاسبه شود؛ ترکیب RRF محلی با رتبهٔ اصلی Hybrid با وزن‌های ۰٫۷۵ و ۰٫۲۵ و ثابت ۱۰ انجام گیرد.</li>
<li>سهمیهٔ انتخاب برای ده نتیجهٔ اولیه طبق منطق بررسی‌شدهٔ C018 روی نامزدهای امتیازدار اعمال شود. چون این نامزدها از Hybrid Top20 و در نتیجه داخل Hybrid Top50 هستند، سهمیهٔ «حداکثر یک تازه‌وارد خارج از Pool50» در این مرحله مصرف نمی‌شود.</li>
<li>ده نامزد امتیازدارِ باقی‌مانده پس از انتخاب اولیه، با ترتیب Derived قرار گیرند؛ سپس ۸۰ نامزد رتبه‌های ۲۱ تا ۱۰۰ <strong>بدون امتیاز ONNX ساختگی</strong> و با ترتیب اصلی Hybrid به دنباله افزوده شوند. این ترتیب یک <em>پیشنهاد جدید</em> است، نه ادعای هم‌ارزی با C018 فعلی.</li>
<li>کانال <code>char_rrf</code> مستقل روی همان قطعه‌ها و همان متن سؤال، Top800 را تولید کند؛ ادغام نهایی با دنبالهٔ منتخب با وزن‌های ۰٫۷۵ (کانال نامزدها) و ۰٫۲۵ (Char)، ثابت ۱۰، و tie-break شناسهٔ قطعه انجام شود.</li>
<li>قطعات فاقد امتیاز ONNX می‌توانند از دنبالهٔ Hybrid یا مسیر مستقل Char به Top10 نهایی وارد شوند. برای ۲۴۲ موردِ شاهد فقط بیرون از ۲۰، باید ورود دست‌کم یک شاهد به Top10 به‌صورت جداگانه شمرده شود.</li>
</ol>
<p><strong>وضعیت:</strong> این قرارداد صرفاً برای تعریف آزمون خصوصی آینده پیشنهاد شده و روی C018 اعمال نشده است. تا پیش از تأیید امتیازهای هم‌منشأ و رتبه‌های Char، بازسازی معتبر نهایی انجام نمی‌شود.</p>
<h3>۷. نخستین شاهد مفقود و ترتیب منطقی ادامه</h3>
<p><strong>اولین مانع تعیین‌کننده:</strong> رسید تولید امتیازهای آرشیوی که برای هر جفت، مدل/Revision/SHA، توکنایزر، ورودی سؤال و قطعه یا هش معتبر آن‌ها، Batch و تنظیمات استخراج امتیاز و <code>chunk_id</code> را به C018 متصل کند. نبود این رسید باعث می‌شود استفاده از آن امتیازها برای برآورد کیفیت نسخهٔ ۲۰ جفت ممنوع بماند.</p>
<p><strong>مانع دوم:</strong> رتبه یا رسید <code>char_rrf</code> با شناسهٔ پرسش، هش سؤال و نسخهٔ قطعه‌های همان ۲٬۶۶۴ ردیف Development؛ بدون این داده بازسازی Top10 و شمار شاهدهای بازگشتی از ۲۴۲ پرسش ممکن نیست.</p>
<p><strong>وضعیت پایان مأموریت:</strong> <code>BLOCKED — NEED_EXACT_SCORE_PROVENANCE_AND_DEV_CHAR_EVIDENCE</code>؛ پوشش Hybrid10/20/100 به‌طور مستقل تکمیل شده است، اما کیفیت نهایی Top10 و زمان واقعی محاسبه نشده‌اند.</p>
<h3>۸. حدود اختیار، هدف دمو و شروط آزادسازی</h3>
<p>فقط خواندن شواهد موجود انجام شده است. اجرای ONNX، موتور، Gateway، فراخوانی API، آزمون سرعت، تغییر Git و تغییر C018 مجاز نبوده و انجام نشده است. <strong>C018 فریز</strong> است؛ Test تاریخی در انتخاب نامزد استفاده نشده و شکست‌های تاریخی کیفیت همچنان برقرارند.</p>
<p>اگر در مرحلهٔ مستقل بعدی نامزد ۲۰ جفت از نظر کیفیت و قرارداد انتخاب احراز شد، فقط با مجوز جداگانه می‌توان آزمون خصوصی روی همان CPU را پیشنهاد کرد. معیار سرعتِ آن، <strong>کمتر از ۱۰ ثانیه از ورود پرسش تا تحویل پاسخ کامل</strong> است؛ زمان آماده‌شدن زمینه، تولید پاسخ و اعتبارسنجی استناد باید جدا ثبت شوند. این گزارش نه پذیرش سرعت است و نه پذیرش کیفیت.</p>

<h3>۹. نمونه‌های ردیفی برای بازبینی مستقل</h3>
<h4>۹.۱. نمونهٔ شاهدهای حذف‌شده از Hybrid10 نسبت به آرشیوی (۱۵ مورد)</h4>
<table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>شناسهٔ پرسش</th><th>شناسهٔ شاهد / قطعه</th></tr>
<tr><td><code dir="ltr">golden_v2_candidate_005d9dadfce4b780f29b37cf</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:3206b318b34c5bee18048325</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0062eaec0ff770e1005ee1a3</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:beb14b83ee540d831246a3cd</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_009369db3209b63972ebe27b</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:d955f69edda58d31a09a1db2</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_00d4442732313fe19e85517a</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:28e4e6136912b9b182a87cbe</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_011665634c931bc8eed1661b</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:6cc6d40d8e1395a4414b96d8</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0168524c1db2d3aa10620317</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:85b091953b88f97b0d10231a</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_01e0807ac226060bb6396220</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:d3836e0129db06e5abefc1e2</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_026a73abd26794ee69301ee5</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:d7ec370eb2eb07cdb7a71f51</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0378c3aa827a744aa4d963f4</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:458cd4a26091aebef314ebe4</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_03dfcc4837c7990e730ca129</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:e0ed4915eaa95ea77f456baf</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0634a6fcfa14eb228e7c19de</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:f60fa1cb74822cb2aa2a38c1</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_066d8bacb7d5db5ddba3de24</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:59691d906070ef0ffc2a79f2</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_074f4a68d1347f8e1cf68cb3</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:253bf1c5c169d135d0cbc566, chunk:baseline_phase1_char_safe:retrieval:b8359b080f2e47db43222909</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_07b12b5e3ee4593599b14b43</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:31393b5dfc73eb7ed9c96806</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_07cdc654518b51d075e9773d</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:e1149ad9e6753f0290034608</code></td></tr>
</table>
<h4>۹.۲. نمونهٔ شاهدهای اضافه‌شده در Hybrid10 نسبت به آرشیوی (۱۵ مورد)</h4>
<table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>شناسهٔ پرسش</th><th>شناسهٔ شاهد / قطعه</th></tr>
<tr><td><code dir="ltr">golden_v2_candidate_00bb65abf424b81d2d6f83cd</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:7637cff7f68d22c5fd8c6034</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_019ff81d98e242e4c5a4120c</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:525a16d5f0433b10a2d11e35</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_01c3d17a45334dd00fd53b8d</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:dc9cae4aa9e853be632a8b1d</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_034c705ecf821cfe51f91443</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:bbec12bb7ae056023cce0113</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_086b108fcc6b2abb230b17c2</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:b4883b5edf68402cf75ea77a</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_09735f7a8d0257ddd5aa2596</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:9ff539ca459210a6944386a7, chunk:baseline_phase1_char_safe:retrieval:b6decba9d807f3765ff0ffe4</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_098286247aa07d783dd91db7</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:bdbf648746092607b7ab9102</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_09f61d2d9641eb02da44178c</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:b6497089ba8aaa1cf563b6c9</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0a6f273871fa3a5c9f0e732d</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:40e8928bccd8c85af318388e, chunk:baseline_phase1_char_safe:retrieval:fb82c5b7e806e5d30d65ddfe</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0d72f81a87c288f18a263805</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:227ac933665d57fd1568c9b1</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_14402999242051f3466cbb18</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:b7d41ba71ee4598a54c5cecb</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_144a6fdb0811f177099ff888</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:bd1198bbd644318cd1dce9ab</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_14515a8479a49c1957d1a4cb</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:c96e14f2a1602468718692a6</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_152b0500d81717c84d84ae76</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:9837193ebcbfd9d3a6c9c375</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_1680c5d303b60d5a55f6facc</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:05be2ca93ca37267c8f963c6</code></td></tr>
</table>
<h4>۹.۳. نخستین ۱۵ پرسش از ۲۴۲ مورد دارای شاهد فقط در رتبه‌های ۲۱ تا ۱۰۰</h4>
<table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse;width:100%;text-align:right;">
<tr><th>شناسهٔ پرسش</th><th>شاهدهای بیرون از ۲۰، داخل ۱۰۰</th></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0062eaec0ff770e1005ee1a3</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:beb14b83ee540d831246a3cd, chunk:baseline_phase1_char_safe:retrieval:d7c38fea2b523e1b07d45ce6</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_009369db3209b63972ebe27b</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:10a5bdef38622d7c7a3f370b, chunk:baseline_phase1_char_safe:retrieval:d955f69edda58d31a09a1db2</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_01e0807ac226060bb6396220</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:080d5a8af203205dc4bbaa60, chunk:baseline_phase1_char_safe:retrieval:d3836e0129db06e5abefc1e2</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_025cc3e7600b225ca544b7a6</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:a7c85ddb323ae23eb837f734, chunk:baseline_phase1_char_safe:retrieval:e9eb25f1747a4bc7541ec0b1</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_036f2522280f83d233f4635a</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:0e66a48bcc5a687d64a06949</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_04689c693e62efe0e131f687</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:52b938a4af2b158ce5576307</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_06069f0faa4b1188494b8c40</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:868cc630498415478db708ad</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0634a6fcfa14eb228e7c19de</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:f60fa1cb74822cb2aa2a38c1</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_07b12b5e3ee4593599b14b43</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:31393b5dfc73eb7ed9c96806</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_09b90d62c82ea477251ba551</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:e6c8c2c8460e61617be18c44</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0aeff6c970c886e9e070526b</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:962813593aee8ba0d61e582b</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0b37fd2cf73d0c6be945eced</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:6278cd9a21f3a659d1cde7e4</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0eb89c1100928cc1c3a7e26c</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:800e420f1ec9282ef0eca35a</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_0faefc843b7edebd726b3528</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:19c47d2c868cc19a4aaf7038</code></td></tr>
<tr><td><code dir="ltr">golden_v2_candidate_10bcd1e3f88c4590d33a7159</code></td><td><code dir="ltr">chunk:baseline_phase1_char_safe:retrieval:d486519a8297fff88726e95a</code></td></tr>
</table>
<h3>۱۰. پیوست کامل: تمام ۵۷۱ پرسش بدون شاهد در Hybrid10</h3>
<p>این پیوست از خروجی ذخیره‌شدهٔ DEMO-02/V4 بازنویسی شده است: ۵۰ کتاب، ۸۲ وب، ۴۳۹ رونوشت. در هر سطر، شناسهٔ پرسش، نوع منبع و شناسه(های) شاهد مرجع آمده‌اند. این فهرست به معنای بدون شاهد بودن در Hybrid20 یا Top10 نهایی C018 نیست.</p>
<details><summary><strong>نمایش ۵۷۱ شناسه و شاهد مرجع (برای جلوگیری از شلوغی سل)</strong></summary>
<pre dir="ltr" style="direction:ltr;text-align:left;white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px;">
golden_v2_candidate_0062eaec0ff770e1005ee1a3 | transcript | chunk:baseline_phase1_char_safe:retrieval:0b61220e844dc3979d099aed,chunk:baseline_phase1_char_safe:retrieval:beb14b83ee540d831246a3cd,chunk:baseline_phase1_char_safe:retrieval:d7c38fea2b523e1b07d45ce6
golden_v2_candidate_009369db3209b63972ebe27b | transcript | chunk:baseline_phase1_char_safe:retrieval:10a5bdef38622d7c7a3f370b,chunk:baseline_phase1_char_safe:retrieval:d955f69edda58d31a09a1db2
golden_v2_candidate_013c0cd2d8bb10c0b403b8e7 | transcript | chunk:baseline_phase1_char_safe:retrieval:dc8bd18acfdd3b63e19ef327
golden_v2_candidate_0168524c1db2d3aa10620317 | transcript | chunk:baseline_phase1_char_safe:retrieval:167b5a16149e4fb8139a3b91,chunk:baseline_phase1_char_safe:retrieval:32e965421719a60f537939b9,chunk:baseline_phase1_char_safe:retrieval:85b091953b88f97b0d10231a
golden_v2_candidate_01e0807ac226060bb6396220 | transcript | chunk:baseline_phase1_char_safe:retrieval:080d5a8af203205dc4bbaa60,chunk:baseline_phase1_char_safe:retrieval:d3836e0129db06e5abefc1e2
golden_v2_candidate_025cc3e7600b225ca544b7a6 | web | chunk:baseline_phase1_char_safe:retrieval:a7c85ddb323ae23eb837f734,chunk:baseline_phase1_char_safe:retrieval:e9eb25f1747a4bc7541ec0b1
golden_v2_candidate_0342e241d0deb980876b66ec | transcript | chunk:baseline_phase1_char_safe:retrieval:0189058e439087656caa220a
golden_v2_candidate_036f2522280f83d233f4635a | transcript | chunk:baseline_phase1_char_safe:retrieval:0e66a48bcc5a687d64a06949
golden_v2_candidate_0378c3aa827a744aa4d963f4 | web | chunk:baseline_phase1_char_safe:retrieval:177bbe9d278900d8f748e53f,chunk:baseline_phase1_char_safe:retrieval:458cd4a26091aebef314ebe4
golden_v2_candidate_04689c693e62efe0e131f687 | transcript | chunk:baseline_phase1_char_safe:retrieval:1f69050cb2b375fd594f2d1d,chunk:baseline_phase1_char_safe:retrieval:52b938a4af2b158ce5576307,chunk:baseline_phase1_char_safe:retrieval:cf5a2bfa2b38888772b507bb
golden_v2_candidate_04dba4a4873669eff9db853f | transcript | chunk:baseline_phase1_char_safe:retrieval:51ec9976a0d033e337c348b4,chunk:baseline_phase1_char_safe:retrieval:64cd38b4edfd7737dedb7a57,chunk:baseline_phase1_char_safe:retrieval:6a079bee030c2f820d3c6725
golden_v2_candidate_0512e3e06d94aa130c19dcdf | transcript | chunk:baseline_phase1_char_safe:retrieval:56d76003d8f50acc4d374c91,chunk:baseline_phase1_char_safe:retrieval:c0d9a220607ac9f4a31a6740
golden_v2_candidate_06069f0faa4b1188494b8c40 | web | chunk:baseline_phase1_char_safe:retrieval:868cc630498415478db708ad
golden_v2_candidate_0634a6fcfa14eb228e7c19de | web | chunk:baseline_phase1_char_safe:retrieval:f60fa1cb74822cb2aa2a38c1
golden_v2_candidate_066d8bacb7d5db5ddba3de24 | transcript | chunk:baseline_phase1_char_safe:retrieval:59691d906070ef0ffc2a79f2
golden_v2_candidate_074f4a68d1347f8e1cf68cb3 | web | chunk:baseline_phase1_char_safe:retrieval:253bf1c5c169d135d0cbc566,chunk:baseline_phase1_char_safe:retrieval:b8359b080f2e47db43222909
golden_v2_candidate_07b12b5e3ee4593599b14b43 | transcript | chunk:baseline_phase1_char_safe:retrieval:31393b5dfc73eb7ed9c96806
golden_v2_candidate_08d6edc6d1d2e79b61a21d27 | transcript | chunk:baseline_phase1_char_safe:retrieval:0e66a48bcc5a687d64a06949
golden_v2_candidate_09095f408de0aadcbe1106aa | transcript | chunk:baseline_phase1_char_safe:retrieval:1f13e961c39cacf6cf428801,chunk:baseline_phase1_char_safe:retrieval:aa37d2d5a5efbf530d3a18ee
golden_v2_candidate_093468aa9a3ecbfbce5c5199 | transcript | chunk:baseline_phase1_char_safe:retrieval:0e66a48bcc5a687d64a06949,chunk:baseline_phase1_char_safe:retrieval:5dc03fe07c2fa1f4c1425cd3
golden_v2_candidate_097ffa3ae67560594284f27a | transcript | chunk:baseline_phase1_char_safe:retrieval:6474c15a940f44cfb3fd5312
golden_v2_candidate_09b90d62c82ea477251ba551 | transcript | chunk:baseline_phase1_char_safe:retrieval:ca85f168861f516f57610499,chunk:baseline_phase1_char_safe:retrieval:e6c8c2c8460e61617be18c44
golden_v2_candidate_0a49c497c47ad406a4425fdc | transcript | chunk:baseline_phase1_char_safe:retrieval:e6c8c2c8460e61617be18c44,chunk:baseline_phase1_char_safe:retrieval:e866f982f657c8c97cbffe2f
golden_v2_candidate_0ab2039627adec25eb9a0e55 | transcript | chunk:baseline_phase1_char_safe:retrieval:9013e944b07665c64f94bca2,chunk:baseline_phase1_char_safe:retrieval:d7df0bd5d699c5e358ca109b
golden_v2_candidate_0ae8bacf155a2a02b15ddc4e | book | chunk:baseline_phase1_char_safe:retrieval:f81273e599300be72a04d596
golden_v2_candidate_0aeff6c970c886e9e070526b | web | chunk:baseline_phase1_char_safe:retrieval:962813593aee8ba0d61e582b
golden_v2_candidate_0b37fd2cf73d0c6be945eced | transcript | chunk:baseline_phase1_char_safe:retrieval:6278cd9a21f3a659d1cde7e4
golden_v2_candidate_0bdf83fb565b0f58d2e434a3 | transcript | chunk:baseline_phase1_char_safe:retrieval:a489eb20b36202fdbdf40f82,chunk:baseline_phase1_char_safe:retrieval:de9126c5b1051aa281320095
golden_v2_candidate_0c44b7a33017dafd00ae5270 | transcript | chunk:baseline_phase1_char_safe:retrieval:9f57624e468e4f8e8de0e0af,chunk:baseline_phase1_char_safe:retrieval:fb02b1942d5c57d04935975e
golden_v2_candidate_0dca71ebbf6cab200dc9fc27 | transcript | chunk:baseline_phase1_char_safe:retrieval:d4304c3d641f3a22cd2b7623
golden_v2_candidate_0e396442069a9500a92e950d | transcript | chunk:baseline_phase1_char_safe:retrieval:c0e08c579df8fad8b420cf3c,chunk:baseline_phase1_char_safe:retrieval:fa8b94598ba3547ddfad7156
golden_v2_candidate_0e3ba0ff7dc3e4606141920a | transcript | chunk:baseline_phase1_char_safe:retrieval:0662d03991b38cf7d59c3bf8,chunk:baseline_phase1_char_safe:retrieval:5fc6f9c23f6aaebe85911be8
golden_v2_candidate_0e899025156a4e543724b235 | transcript | chunk:baseline_phase1_char_safe:retrieval:b9401ac7de9e91457ca8621e
golden_v2_candidate_0eb89c1100928cc1c3a7e26c | transcript | chunk:baseline_phase1_char_safe:retrieval:800e420f1ec9282ef0eca35a
golden_v2_candidate_0f23fa261f776482fcb0524e | transcript | chunk:baseline_phase1_char_safe:retrieval:8b799819c9f82ea210ca64a2,chunk:baseline_phase1_char_safe:retrieval:d7ec370eb2eb07cdb7a71f51
golden_v2_candidate_0faefc843b7edebd726b3528 | transcript | chunk:baseline_phase1_char_safe:retrieval:19c47d2c868cc19a4aaf7038
golden_v2_candidate_0faf760073ec4d7fedc3b6eb | transcript | chunk:baseline_phase1_char_safe:retrieval:02fe4b136bc02a242f62d7c5
golden_v2_candidate_0fc16e72f762c91a6f9deed7 | transcript | chunk:baseline_phase1_char_safe:retrieval:066e72eb2ca39903d82cb308,chunk:baseline_phase1_char_safe:retrieval:7271afebb4a07898633a2ff0
golden_v2_candidate_1016b0f4ff62064f18892522 | transcript | chunk:baseline_phase1_char_safe:retrieval:5527a77ccc3150574e34531e,chunk:baseline_phase1_char_safe:retrieval:5dc29aa0efec6ab45cd28a59
golden_v2_candidate_10bcd1e3f88c4590d33a7159 | transcript | chunk:baseline_phase1_char_safe:retrieval:800e420f1ec9282ef0eca35a,chunk:baseline_phase1_char_safe:retrieval:d486519a8297fff88726e95a
golden_v2_candidate_11a229250deefe24d9fbd1b1 | web | chunk:baseline_phase1_char_safe:retrieval:76e31150a4ac0612263eb53b,chunk:baseline_phase1_char_safe:retrieval:aaee018a8b6994d8fa12adae
golden_v2_candidate_11d8f53a5c223b25c04b5bee | transcript | chunk:baseline_phase1_char_safe:retrieval:f3626fefb84389e466fae02d
golden_v2_candidate_11e4d3469f6426379dafbdaf | web | chunk:baseline_phase1_char_safe:retrieval:700d066b2e3765fd9912e309,chunk:baseline_phase1_char_safe:retrieval:ae7e5dbdefc27e1c57f51dee
golden_v2_candidate_121fae3fb58ea005c45da066 | web | chunk:baseline_phase1_char_safe:retrieval:ae08eeb37e1d68c8c8e8184b,chunk:baseline_phase1_char_safe:retrieval:cbb7d9015e4ca4fe86a4b8f6
golden_v2_candidate_124b0075ea525ddb2cd38cb4 | transcript | chunk:baseline_phase1_char_safe:retrieval:453082c69ce0edab4f5d8194,chunk:baseline_phase1_char_safe:retrieval:c50d655cf4dc12b4a6fd5198,chunk:baseline_phase1_char_safe:retrieval:f225b7de6c708bfd7ce15abc
golden_v2_candidate_1256f0208893f7e022c4e481 | web | chunk:baseline_phase1_char_safe:retrieval:68213664eb7861452b013976,chunk:baseline_phase1_char_safe:retrieval:e654ed7b92744b9b792111a0
golden_v2_candidate_12e7e6ebfa3c681b74aac5cc | transcript | chunk:baseline_phase1_char_safe:retrieval:e0c514760f8b302ef426bfbb
golden_v2_candidate_12ec1332fe4c48936151eb3f | transcript | chunk:baseline_phase1_char_safe:retrieval:ed189d075429440288350a24
golden_v2_candidate_13099cfb3dcf8949488aaf61 | web | chunk:baseline_phase1_char_safe:retrieval:7ff5096dd1fe5c36827415e9,chunk:baseline_phase1_char_safe:retrieval:9bc6e25e0eed3d04521c0f41
golden_v2_candidate_13ed281a7da812f6d3f94095 | transcript | chunk:baseline_phase1_char_safe:retrieval:4dcf5a36a8cbc120c2a00193
golden_v2_candidate_1406304f976f50c62bdb8269 | web | chunk:baseline_phase1_char_safe:retrieval:428062d9b474bcb6a19e2e41,chunk:baseline_phase1_char_safe:retrieval:b46d41f6732cdf4f747b28f5
golden_v2_candidate_14717e187958b4ab55ed7930 | transcript | chunk:baseline_phase1_char_safe:retrieval:0d4e5fda89cbe70049c1ea2e
golden_v2_candidate_15f7fa2f49d96e50a767f7ce | transcript | chunk:baseline_phase1_char_safe:retrieval:1c38d41381131754b15099d9,chunk:baseline_phase1_char_safe:retrieval:83d6ebfccb9c5186b6364755
golden_v2_candidate_178c9a66926639339a724b68 | transcript | chunk:baseline_phase1_char_safe:retrieval:04e73898c5e7fccd9725fc75,chunk:baseline_phase1_char_safe:retrieval:51881a1a150d04a46bce4ae4,chunk:baseline_phase1_char_safe:retrieval:68709a692f693b86ece7891a,chunk:baseline_phase1_char_safe:retrieval:8904304725b566091144a4be,chunk:baseline_phase1_char_safe:retrieval:b6e2e6408042fca149a14e96,chunk:baseline_phase1_char_safe:retrieval:c20ae64736710f153e407754,chunk:baseline_phase1_char_safe:retrieval:e28a57010dde1298ca9d1ffb,chunk:baseline_phase1_char_safe:retrieval:ffe635c6e68c894c44ebdef8
golden_v2_candidate_1962b27c97995956c0c496f1 | book | chunk:baseline_phase1_char_safe:retrieval:9902d335437ddc2cdbd37a1e
golden_v2_candidate_19695de1f55c21e42bf34b59 | transcript | chunk:baseline_phase1_char_safe:retrieval:156321d18f51576feee594ff,chunk:baseline_phase1_char_safe:retrieval:411b08b01aabbb03812b32eb
golden_v2_candidate_196ae76534e38456ced1c69d | web | chunk:baseline_phase1_char_safe:retrieval:4c618e3b8a9512f98344e851,chunk:baseline_phase1_char_safe:retrieval:930b76aa698da24860b691cf
golden_v2_candidate_19a00f18731930e99f98a935 | transcript | chunk:baseline_phase1_char_safe:retrieval:eaa468d708f8dcb668466f12
golden_v2_candidate_1a132665f6a23d209d364fcb | transcript | chunk:baseline_phase1_char_safe:retrieval:2bd5c851d33c6488973e6d9d,chunk:baseline_phase1_char_safe:retrieval:3f95e096e028f95fa39510c7
golden_v2_candidate_1a40c6cbc44f202ceb9f4fd2 | transcript | chunk:baseline_phase1_char_safe:retrieval:072bd2ccdc4452d3487b967c
golden_v2_candidate_1a6dcc96ee1c4668b0980778 | transcript | chunk:baseline_phase1_char_safe:retrieval:2bd5c851d33c6488973e6d9d,chunk:baseline_phase1_char_safe:retrieval:74b7b6e13d3575397e2f4d4e
golden_v2_candidate_1b501deeb45685f5e1834ad4 | transcript | chunk:baseline_phase1_char_safe:retrieval:43ff74d1d4136bcedeff8c62
golden_v2_candidate_1b81e0397a2264db798f2373 | transcript | chunk:baseline_phase1_char_safe:retrieval:468c89e1341f97b364b7555e,chunk:baseline_phase1_char_safe:retrieval:e6e79e6d9b109a1c7a23e4e3
golden_v2_candidate_1b950d6c8bd570eda2949610 | transcript | chunk:baseline_phase1_char_safe:retrieval:25fcb1f9da134091eb74750b
golden_v2_candidate_1b9886669e2680ffbf5eb68b | transcript | chunk:baseline_phase1_char_safe:retrieval:066e72eb2ca39903d82cb308,chunk:baseline_phase1_char_safe:retrieval:9460b033f42da73cdb245096,chunk:baseline_phase1_char_safe:retrieval:ada19dcaf779eb76b7d689b2
golden_v2_candidate_1baeb2c7959bdab18c77dd62 | transcript | chunk:baseline_phase1_char_safe:retrieval:08b0017a76390ad79e3eb667,chunk:baseline_phase1_char_safe:retrieval:21242273491249433fa03760,chunk:baseline_phase1_char_safe:retrieval:ba270996d1ceb8ba05a0b370
golden_v2_candidate_1c8c70d520f566121c67ebd8 | web | chunk:baseline_phase1_char_safe:retrieval:3fbe2fe20434b521cdcb4bf7
golden_v2_candidate_1c90b7fc5c39f49b085ef134 | web | chunk:baseline_phase1_char_safe:retrieval:571c13486a54557dfba752f4,chunk:baseline_phase1_char_safe:retrieval:938647259745bd662b6ff50e
golden_v2_candidate_1cfe3322b9832a39945bcd30 | transcript | chunk:baseline_phase1_char_safe:retrieval:ee34530d506ade22c059375f
golden_v2_candidate_1d4aa4f2dba47c2b5157d2bb | web | chunk:baseline_phase1_char_safe:retrieval:a8192a967809c61114f75eac,chunk:baseline_phase1_char_safe:retrieval:d3a32570a1954badd83a2d9e
golden_v2_candidate_1d8972f95f8f33cc683e2256 | transcript | chunk:baseline_phase1_char_safe:retrieval:6603cc95546c6abf715f8da8,chunk:baseline_phase1_char_safe:retrieval:e8bc214b35d12181617c763a
golden_v2_candidate_1e7d6bb02898221374cbdbec | web | chunk:baseline_phase1_char_safe:retrieval:0bf64b0b8ae75ca2e1e87cb5
golden_v2_candidate_1e8a9f1700c9d13321713a11 | transcript | chunk:baseline_phase1_char_safe:retrieval:06f8f224bcf39bf25073929e,chunk:baseline_phase1_char_safe:retrieval:df522de54acc7296aa8a041d
golden_v2_candidate_1f33a9bed8b455a68700528c | transcript | chunk:baseline_phase1_char_safe:retrieval:08424606aa9ae9e0323d67b7
golden_v2_candidate_1f74aea8b896a449c307f0f0 | transcript | chunk:baseline_phase1_char_safe:retrieval:8c6bc1ce37428a83127996c6,chunk:baseline_phase1_char_safe:retrieval:9e4275ceade9c0b0f8f70c5f,chunk:baseline_phase1_char_safe:retrieval:a0d4bda011844a24382f26d7
golden_v2_candidate_201fa5be479314c37cad7e4f | transcript | chunk:baseline_phase1_char_safe:retrieval:1e4772263218fd291a8ba819,chunk:baseline_phase1_char_safe:retrieval:9b81bc62861d8eeceb177878,chunk:baseline_phase1_char_safe:retrieval:a99e6478194f718cd21b0a0a
golden_v2_candidate_20dedd007a947359d981e76e | transcript | chunk:baseline_phase1_char_safe:retrieval:d89946a921304bc47010950d
golden_v2_candidate_213fc4b1f869e7bacdb75dac | transcript | chunk:baseline_phase1_char_safe:retrieval:7d0722912a8f838c3464e3a0
golden_v2_candidate_2194bbb4bd26697029030411 | transcript | chunk:baseline_phase1_char_safe:retrieval:dc9d7fd313edc163ead2032e,chunk:baseline_phase1_char_safe:retrieval:f7e840fd35956d9c0e34d0b7
golden_v2_candidate_21f43e5a735549318a511f0e | transcript | chunk:baseline_phase1_char_safe:retrieval:1f13e961c39cacf6cf428801,chunk:baseline_phase1_char_safe:retrieval:aa37d2d5a5efbf530d3a18ee
golden_v2_candidate_221eee413eef01e46f0b64f4 | transcript | chunk:baseline_phase1_char_safe:retrieval:17fc073f58485ac79f661773,chunk:baseline_phase1_char_safe:retrieval:703c8a5a434dd0f8ca692c6c,chunk:baseline_phase1_char_safe:retrieval:da52860b19370ac450b1087c,chunk:baseline_phase1_char_safe:retrieval:dc7b4fcf9fef00d0c20538e5
golden_v2_candidate_22312a858cb64e8c392091a5 | web | chunk:baseline_phase1_char_safe:retrieval:29a05613a149eba09b3b6f0b,chunk:baseline_phase1_char_safe:retrieval:ad2b6b0cb00c727c741dbeea
golden_v2_candidate_23cb52c447e540581e83286e | book | chunk:baseline_phase1_char_safe:retrieval:f57d7548784caee49971f6e1
golden_v2_candidate_244e4b6385fea0691e3d44de | transcript | chunk:baseline_phase1_char_safe:retrieval:21bdfd7a797f08e5e6ec3867,chunk:baseline_phase1_char_safe:retrieval:fb8e56e096a910b98443d337
golden_v2_candidate_245741fe4a3d54fee2eee4f7 | transcript | chunk:baseline_phase1_char_safe:retrieval:b8c073a039405933239569c7,chunk:baseline_phase1_char_safe:retrieval:d486519a8297fff88726e95a
golden_v2_candidate_2497372bdf4b33e77c83b5ba | book | chunk:baseline_phase1_char_safe:retrieval:f4fd9d3c166d36b7e6c3a2f6
golden_v2_candidate_25d27b18fb6a69dd37778b63 | transcript | chunk:baseline_phase1_char_safe:retrieval:142b8fae67211e1dd3ebb1cb,chunk:baseline_phase1_char_safe:retrieval:36fd4dfb856da55c026fd3a9
golden_v2_candidate_25f4c163bf361228532fa05b | transcript | chunk:baseline_phase1_char_safe:retrieval:06f8f224bcf39bf25073929e,chunk:baseline_phase1_char_safe:retrieval:df522de54acc7296aa8a041d
golden_v2_candidate_2652de2fcdef1efc4d3dc332 | transcript | chunk:baseline_phase1_char_safe:retrieval:ff4e51aeecab01d08ab789bc
golden_v2_candidate_269e6cb7ea78650317f5b2a9 | web | chunk:baseline_phase1_char_safe:retrieval:24efc74fbbbadd8821790c44,chunk:baseline_phase1_char_safe:retrieval:a14ac260759e5686cd65ce1f
golden_v2_candidate_26ddd41d488c10763c0a2a53 | transcript | chunk:baseline_phase1_char_safe:retrieval:13740205a15b8e61f551d2ff,chunk:baseline_phase1_char_safe:retrieval:202ba84c1209d77adfc40342
golden_v2_candidate_279fc22075ae636a3a18b241 | transcript | chunk:baseline_phase1_char_safe:retrieval:fb74772846d32f2a6991eadd
golden_v2_candidate_27ab7c8301ab60b8b64b0d6b | transcript | chunk:baseline_phase1_char_safe:retrieval:05c663cdce7cf39cd87c932f,chunk:baseline_phase1_char_safe:retrieval:e4ae9c9b1901a69dc1f24565
golden_v2_candidate_27c84adac796497484b19f1f | transcript | chunk:baseline_phase1_char_safe:retrieval:2e29b5af68186c85b6e7181e
golden_v2_candidate_280facacb6e166e116dba1e8 | web | chunk:baseline_phase1_char_safe:retrieval:fd25f1805d92425e4811e5db
golden_v2_candidate_28d7ea73aac425411fdb3b7c | transcript | chunk:baseline_phase1_char_safe:retrieval:14e15b21e6f14344aa0baca0,chunk:baseline_phase1_char_safe:retrieval:1e67194f3b450795e25b1180
golden_v2_candidate_28fde4a26de39085f22ddff4 | transcript | chunk:baseline_phase1_char_safe:retrieval:31e310c02573a4f2ca35a70d,chunk:baseline_phase1_char_safe:retrieval:6f22095d1fdfd5ccf4d6e776,chunk:baseline_phase1_char_safe:retrieval:707ac53b6384c00852768472
golden_v2_candidate_29203511faf8af879a6d2f9f | transcript | chunk:baseline_phase1_char_safe:retrieval:2f453c63339be5beef38a65d,chunk:baseline_phase1_char_safe:retrieval:8cc9ac58404b0b209ec5e8cb
golden_v2_candidate_296e6930a2155cc443c23f14 | transcript | chunk:baseline_phase1_char_safe:retrieval:96298345125c5a9a1ab5e645
golden_v2_candidate_297b7a20127761e7f97924bc | transcript | chunk:baseline_phase1_char_safe:retrieval:142b8fae67211e1dd3ebb1cb,chunk:baseline_phase1_char_safe:retrieval:78847f2ccd532dc9bd253735
golden_v2_candidate_2a474b96268e371c277fd5df | book | chunk:baseline_phase1_char_safe:retrieval:fd6b369260612b6cacbc2a53
golden_v2_candidate_2a75e90b6775bf9285d6dd94 | transcript | chunk:baseline_phase1_char_safe:retrieval:d4f7591fd3ea036489a01778
golden_v2_candidate_2aeecb14c6e113cb8f319e5a | book | chunk:baseline_phase1_char_safe:retrieval:8563031f33cacb5fa5dfb797
golden_v2_candidate_2cf34ade364af1459244bd7a | transcript | chunk:baseline_phase1_char_safe:retrieval:640568df54e76e49447181dc,chunk:baseline_phase1_char_safe:retrieval:a6b151e51abe3c835cb2cbe0
golden_v2_candidate_2e5fc52643b0ee09b5b66cad | transcript | chunk:baseline_phase1_char_safe:retrieval:ffbd53ef10cb3e0ed5c0c035
golden_v2_candidate_2e82abc888a0751c2fa0651e | transcript | chunk:baseline_phase1_char_safe:retrieval:9e35f0443762de741f424b41,chunk:baseline_phase1_char_safe:retrieval:e5905ba058b8f88bc418b833
golden_v2_candidate_2ecc55ea7edfac16940668c3 | transcript | chunk:baseline_phase1_char_safe:retrieval:ec4aa153ddf8e8ee552ada49
golden_v2_candidate_2f45ddcb07ba4764d2ecea2e | web | chunk:baseline_phase1_char_safe:retrieval:5265f0d129a14409da0810a0,chunk:baseline_phase1_char_safe:retrieval:f19e02f5852d6b1195d362c7
golden_v2_candidate_2f65634d79f9c251f56c5d65 | transcript | chunk:baseline_phase1_char_safe:retrieval:240513f625e852310742e755,chunk:baseline_phase1_char_safe:retrieval:afccc88099aadc0111c04154
golden_v2_candidate_2ff6151805ffe8e7c69c6f7e | transcript | chunk:baseline_phase1_char_safe:retrieval:1db6ce0fc5c56d949aaf4ecc,chunk:baseline_phase1_char_safe:retrieval:9a6590d47d1dec22e2a432b2
golden_v2_candidate_3013ed67e1f13c51f60cee26 | transcript | chunk:baseline_phase1_char_safe:retrieval:067fcd152ad3b6ce022d8dc1,chunk:baseline_phase1_char_safe:retrieval:355c2c23bcc8b70dcf4feff7
golden_v2_candidate_30625ebdfe170819f8e411cc | transcript | chunk:baseline_phase1_char_safe:retrieval:4925c0c68dea865411cdc122
golden_v2_candidate_30a55972b68584adf2a65800 | transcript | chunk:baseline_phase1_char_safe:retrieval:32e965421719a60f537939b9
golden_v2_candidate_30d5491cfc8c9ad997fba98b | transcript | chunk:baseline_phase1_char_safe:retrieval:3e3ed0339ab1b0b4f7356e22,chunk:baseline_phase1_char_safe:retrieval:6a726edd48642babc50ba714
golden_v2_candidate_316cfcfd04d5a1d504639e42 | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd,chunk:baseline_phase1_char_safe:retrieval:bd123f42cf8bc714ca160a86
golden_v2_candidate_31f29173925ab56137355c90 | transcript | chunk:baseline_phase1_char_safe:retrieval:7fc23b9f3fad611667ff249b,chunk:baseline_phase1_char_safe:retrieval:c75e38421e028656ff47e248
golden_v2_candidate_325a4b04f2a007dc43955b9d | transcript | chunk:baseline_phase1_char_safe:retrieval:5984d8c66816b8fbd7a48a32,chunk:baseline_phase1_char_safe:retrieval:dc7b4fcf9fef00d0c20538e5,chunk:baseline_phase1_char_safe:retrieval:e03ef83dbe33771a5d7b3bb5
golden_v2_candidate_32ce5d620df9c7387b11c274 | transcript | chunk:baseline_phase1_char_safe:retrieval:492053d83d39982f3d9435df,chunk:baseline_phase1_char_safe:retrieval:839147b0d44663b683d514f1
golden_v2_candidate_32d429341309b5914ec54806 | transcript | chunk:baseline_phase1_char_safe:retrieval:b2f8c0b8d181968ff612e0fd
golden_v2_candidate_331f4a5b7d4ba57b466cb1d7 | transcript | chunk:baseline_phase1_char_safe:retrieval:b2feef68119092cf9d2a8535,chunk:baseline_phase1_char_safe:retrieval:cf3d663fff091dafad11a562
golden_v2_candidate_33adb6cdde1307f5abb0bea8 | transcript | chunk:baseline_phase1_char_safe:retrieval:be94b9e8454744993c5cf628,chunk:baseline_phase1_char_safe:retrieval:e0d1249046fc3a2a65e74fb1
golden_v2_candidate_348c48681cdd62d036715552 | transcript | chunk:baseline_phase1_char_safe:retrieval:12eda2f2dc8bae6ddfa6ef9f,chunk:baseline_phase1_char_safe:retrieval:37930c98e51f96ccf23949e3,chunk:baseline_phase1_char_safe:retrieval:ec8e9f458b8b9c07c7384220
golden_v2_candidate_34b40a02f5218e28d02b338f | transcript | chunk:baseline_phase1_char_safe:retrieval:17a5b283e4a49ffdb24db1b5,chunk:baseline_phase1_char_safe:retrieval:1af10e42fec6c110d48b248b,chunk:baseline_phase1_char_safe:retrieval:46b823d1f35c766ec90699c6,chunk:baseline_phase1_char_safe:retrieval:7a6d07b8786e0cebea3c09ec
golden_v2_candidate_3503dca8dee1383319f8e9ac | transcript | chunk:baseline_phase1_char_safe:retrieval:d24220889be9be04bd9aeb24
golden_v2_candidate_355d0998a85d51b1c0a340a1 | transcript | chunk:baseline_phase1_char_safe:retrieval:e44d2444be7163119aeec229
golden_v2_candidate_36603650d077db8da7dbacfa | transcript | chunk:baseline_phase1_char_safe:retrieval:03084d4186ab37051ae0b2ea,chunk:baseline_phase1_char_safe:retrieval:3e5ca95befb66d1f7ff26e3e
golden_v2_candidate_374fe5a9544f4272c2b64d7e | transcript | chunk:baseline_phase1_char_safe:retrieval:6c2c024413f0da09b96eea3f,chunk:baseline_phase1_char_safe:retrieval:ce8104a8d2b1d0ad80b36165
golden_v2_candidate_37738a0ead9d95cc9cefaf02 | transcript | chunk:baseline_phase1_char_safe:retrieval:20c775ab2c7e88ac8136a928,chunk:baseline_phase1_char_safe:retrieval:920348031e88a1a20be83991
golden_v2_candidate_3819d2bd4e959802ec074f1d | web | chunk:baseline_phase1_char_safe:retrieval:74eec08315a0f168f4bb7ed0,chunk:baseline_phase1_char_safe:retrieval:81fd08be62e49af19a8427ba
golden_v2_candidate_3864b3deeb68d6c866f6c0d2 | web | chunk:baseline_phase1_char_safe:retrieval:c6fe63dd66ec87be0d3667f4,chunk:baseline_phase1_char_safe:retrieval:d191a094faa91ef0c157e45b
golden_v2_candidate_387c1a1364caec9014410884 | web | chunk:baseline_phase1_char_safe:retrieval:7e52b2f2d13ee4e81d4c3129,chunk:baseline_phase1_char_safe:retrieval:b5d774d82c0e1cf40c54a88e
golden_v2_candidate_389f5f8be3a2cff51eb6bcb8 | transcript | chunk:baseline_phase1_char_safe:retrieval:0feb3521591b07b00ef54ec8,chunk:baseline_phase1_char_safe:retrieval:14eda78a221a9f096261a2e7,chunk:baseline_phase1_char_safe:retrieval:1830f076c023de5e5043d597,chunk:baseline_phase1_char_safe:retrieval:6915403250b34d9322789165,chunk:baseline_phase1_char_safe:retrieval:86ae77c728ee746d3fb13643
golden_v2_candidate_3920ac2bc6e4a65e62eca90d | transcript | chunk:baseline_phase1_char_safe:retrieval:e35558309ad3be27c4192daf
golden_v2_candidate_394127cc0c896315a9a7ebf6 | transcript | chunk:baseline_phase1_char_safe:retrieval:4bec1e5683572eb23de2362d,chunk:baseline_phase1_char_safe:retrieval:519fc6609ac294ac21ce5b8d
golden_v2_candidate_394e400ee379976de93f84b2 | web | chunk:baseline_phase1_char_safe:retrieval:17139e20855c4b1d2c30c8ae,chunk:baseline_phase1_char_safe:retrieval:71e7611fd25787c4852ea463,chunk:baseline_phase1_char_safe:retrieval:f6f992d3a26693e326ce7d84
golden_v2_candidate_3a4d7eb11ab2dad5e340a871 | transcript | chunk:baseline_phase1_char_safe:retrieval:7b4f1865e0002d1a038e4313,chunk:baseline_phase1_char_safe:retrieval:f32ce26723b38dedd9bbfabc
golden_v2_candidate_3a56fbc0438a97519554284a | transcript | chunk:baseline_phase1_char_safe:retrieval:c1e46e2e1749b9b5cb5663fb,chunk:baseline_phase1_char_safe:retrieval:d60366d68372d60c88a40620
golden_v2_candidate_3aae2c6ca388877341c2c805 | transcript | chunk:baseline_phase1_char_safe:retrieval:449298038fa6e5415cb60d72,chunk:baseline_phase1_char_safe:retrieval:5d07e4a224f3143a0868ff47
golden_v2_candidate_3b94e364737a716972e3be51 | transcript | chunk:baseline_phase1_char_safe:retrieval:6278cd9a21f3a659d1cde7e4,chunk:baseline_phase1_char_safe:retrieval:9e35f0443762de741f424b41
golden_v2_candidate_3bbb3d11ac017d6996dbc009 | transcript | chunk:baseline_phase1_char_safe:retrieval:0458f7fdbd8d8c934a5d60d3,chunk:baseline_phase1_char_safe:retrieval:91da43024b999b354b46c8b3,chunk:baseline_phase1_char_safe:retrieval:f32ce26723b38dedd9bbfabc
golden_v2_candidate_3c00d1f5f6c405d65fa15491 | transcript | chunk:baseline_phase1_char_safe:retrieval:7db549c3388012567e4fdfc2,chunk:baseline_phase1_char_safe:retrieval:9afdd0fdf17ea7f4185b9d0d
golden_v2_candidate_3c40b3bfd4bd8a285836a150 | web | chunk:baseline_phase1_char_safe:retrieval:3ad1b51f0c09619dbf42f022,chunk:baseline_phase1_char_safe:retrieval:5286b0a003fad7ea200fa135,chunk:baseline_phase1_char_safe:retrieval:8116f66aa7ec3b928bfedda7
golden_v2_candidate_3c53bd7d204f4edb28a46758 | book | chunk:baseline_phase1_char_safe:retrieval:2acef1a4bf53fd5782cb51b3,chunk:baseline_phase1_char_safe:retrieval:7ddee73285cfe09bb6fe933b
golden_v2_candidate_3c7eb8c500ffc336d5cee4ee | transcript | chunk:baseline_phase1_char_safe:retrieval:10a5bdef38622d7c7a3f370b,chunk:baseline_phase1_char_safe:retrieval:41f44599cf2b7ed1c5e5eb22
golden_v2_candidate_3caa1f727bafb0791f9a3a2c | book | chunk:baseline_phase1_char_safe:retrieval:53114fb3522782ac82f682f8
golden_v2_candidate_3d1c826715dba235b765df13 | transcript | chunk:baseline_phase1_char_safe:retrieval:e989b7f3265b1808cb605479
golden_v2_candidate_3d8ae389d57ce416484c0fe6 | transcript | chunk:baseline_phase1_char_safe:retrieval:e68d0b58ec34dd469a814a57
golden_v2_candidate_3db1cb9e90a77eb2a3f34a5d | book | chunk:baseline_phase1_char_safe:retrieval:c2f4f7184b49782444cda910
golden_v2_candidate_3e07c8518174cbbaebe30277 | transcript | chunk:baseline_phase1_char_safe:retrieval:13c6124662637f4f628b7224,chunk:baseline_phase1_char_safe:retrieval:3509830a76c7b244998fc42b,chunk:baseline_phase1_char_safe:retrieval:f902c4a19af2732472b75a68
golden_v2_candidate_3e5f157359299bbc6901267e | web | chunk:baseline_phase1_char_safe:retrieval:257c93e8ecde9d037c2846ab,chunk:baseline_phase1_char_safe:retrieval:f858ef5953e18c0228295e86
golden_v2_candidate_3ea10dae7de0849624354d03 | transcript | chunk:baseline_phase1_char_safe:retrieval:87f328ee312c4c035f74f234,chunk:baseline_phase1_char_safe:retrieval:8c3376a58ac697564fdf46e6
golden_v2_candidate_3ecb0bb339f5be199afd017c | web | chunk:baseline_phase1_char_safe:retrieval:d39aee2fdec83eee4f9dee13,chunk:baseline_phase1_char_safe:retrieval:f99479c1911d6c26c4d75742
golden_v2_candidate_3f9aa87e5044499fd47f0fb5 | transcript | chunk:baseline_phase1_char_safe:retrieval:6e27ba52b1195e999e5b4118,chunk:baseline_phase1_char_safe:retrieval:abdc8a19420ea9a21fad27bf
golden_v2_candidate_40c5153b16bed8a2066f1a11 | transcript | chunk:baseline_phase1_char_safe:retrieval:d19a48d280670449f4526d66
golden_v2_candidate_410671f889901f8d7d85267f | transcript | chunk:baseline_phase1_char_safe:retrieval:f0976b492948bc529c7003c4
golden_v2_candidate_415fb6c381160d477a36657c | transcript | chunk:baseline_phase1_char_safe:retrieval:0f96b47afe4e97011a7e9378,chunk:baseline_phase1_char_safe:retrieval:47ef819e7cc4d78f78d6cfea,chunk:baseline_phase1_char_safe:retrieval:f679b0719869a9d2b028b484
golden_v2_candidate_416f02ae072d50560903d8a2 | transcript | chunk:baseline_phase1_char_safe:retrieval:2a3986774c259264ab262176,chunk:baseline_phase1_char_safe:retrieval:a12bbb2e59b28e65c1f463f0
golden_v2_candidate_41bec245e819578e7b1e1fdb | transcript | chunk:baseline_phase1_char_safe:retrieval:406ebc029066d1e9e2c55be7,chunk:baseline_phase1_char_safe:retrieval:c9a43b0ba5a5e4e62cb3a8b3
golden_v2_candidate_423f417bcc904879d1a3801b | book | chunk:baseline_phase1_char_safe:retrieval:25cd93adc17b512ce6e7a61c
golden_v2_candidate_42595ed7abf7142d0d37816d | transcript | chunk:baseline_phase1_char_safe:retrieval:21309d9729b9f1e411036d6d
golden_v2_candidate_427a1c8135fd27987e0b9ae4 | transcript | chunk:baseline_phase1_char_safe:retrieval:59872d83d0df15f1bf1cfa43,chunk:baseline_phase1_char_safe:retrieval:8161991126ad96bd31a50880
golden_v2_candidate_43c5060a878bd13eaf567c0c | transcript | chunk:baseline_phase1_char_safe:retrieval:13c6124662637f4f628b7224,chunk:baseline_phase1_char_safe:retrieval:3509830a76c7b244998fc42b,chunk:baseline_phase1_char_safe:retrieval:f902c4a19af2732472b75a68
golden_v2_candidate_43e5d85b0d62f0c8206eb890 | transcript | chunk:baseline_phase1_char_safe:retrieval:355c2c23bcc8b70dcf4feff7,chunk:baseline_phase1_char_safe:retrieval:6eeac28034bcf150e570d47b,chunk:baseline_phase1_char_safe:retrieval:b1a79b67b8826ad1612d144f
golden_v2_candidate_4430e9bfff81449011b5db44 | transcript | chunk:baseline_phase1_char_safe:retrieval:3c8c8762e293de1f78387d22,chunk:baseline_phase1_char_safe:retrieval:6ef887549526fd858b8a784e
golden_v2_candidate_4440be375bf7aa01788f018e | transcript | chunk:baseline_phase1_char_safe:retrieval:167b5a16149e4fb8139a3b91,chunk:baseline_phase1_char_safe:retrieval:85b091953b88f97b0d10231a
golden_v2_candidate_44f63b126f9587deeb150293 | transcript | chunk:baseline_phase1_char_safe:retrieval:329a26c8852e0d3f772ff36b,chunk:baseline_phase1_char_safe:retrieval:ee1ab1fd6b4a7eaf581150f6
golden_v2_candidate_450e353e66ac05a5dfdaf0c5 | transcript | chunk:baseline_phase1_char_safe:retrieval:23adef765d89e43ad44f2930
golden_v2_candidate_45cbc467ca7a625408eca2d1 | transcript | chunk:baseline_phase1_char_safe:retrieval:fa8b94598ba3547ddfad7156
golden_v2_candidate_46032e747117770eb6e5c7c7 | transcript | chunk:baseline_phase1_char_safe:retrieval:086e3b55450c88a3cc2350a5,chunk:baseline_phase1_char_safe:retrieval:1ddd9d4aecdd19b40dfa1a21
golden_v2_candidate_46fbe49e275f82de3f9cb04e | transcript | chunk:baseline_phase1_char_safe:retrieval:1f3cf6e9cc213012481c6fb1
golden_v2_candidate_474b0727d0f8ccb5570b8927 | transcript | chunk:baseline_phase1_char_safe:retrieval:46ed5fc8caf2cbcd729b9a32
golden_v2_candidate_4781677ab00f53e3a5fcf901 | transcript | chunk:baseline_phase1_char_safe:retrieval:9013e944b07665c64f94bca2,chunk:baseline_phase1_char_safe:retrieval:d7df0bd5d699c5e358ca109b
golden_v2_candidate_48f4f63859599a874c9ab711 | transcript | chunk:baseline_phase1_char_safe:retrieval:1c22d1a3aaa9cbd604c739ee,chunk:baseline_phase1_char_safe:retrieval:ffbd53ef10cb3e0ed5c0c035
golden_v2_candidate_49814a1ebe63a251f8beaf70 | transcript | chunk:baseline_phase1_char_safe:retrieval:47ef819e7cc4d78f78d6cfea
golden_v2_candidate_49b068916ed84577022fb5ad | web | chunk:baseline_phase1_char_safe:retrieval:1ec937d94bad1dbe08d9959f,chunk:baseline_phase1_char_safe:retrieval:7c0b98efea71141a3ef552fa,chunk:baseline_phase1_char_safe:retrieval:dd2b23bfb4b1e779194ee9e4,chunk:baseline_phase1_char_safe:retrieval:fafe825ff747a3731088267d
golden_v2_candidate_4ad768398fdfd23929d58469 | transcript | chunk:baseline_phase1_char_safe:retrieval:962aa73d0cea0f1ab71e6da0
golden_v2_candidate_4ad7943c3dd9cacb0d894f37 | transcript | chunk:baseline_phase1_char_safe:retrieval:449298038fa6e5415cb60d72,chunk:baseline_phase1_char_safe:retrieval:5d07e4a224f3143a0868ff47
golden_v2_candidate_4adae7ff6b685fe5b661472e | transcript | chunk:baseline_phase1_char_safe:retrieval:8d949a95dc2c176ce8a33259
golden_v2_candidate_4b3dbd833a57bbc16b7bc6e6 | book | chunk:baseline_phase1_char_safe:retrieval:276be0678a562df462faeec7
golden_v2_candidate_4bac7bc9c554c681acb95d93 | transcript | chunk:baseline_phase1_char_safe:retrieval:6b27aef4f67ee51690a81b3d
golden_v2_candidate_4cb68bd90928008177b1b7d6 | transcript | chunk:baseline_phase1_char_safe:retrieval:080d5a8af203205dc4bbaa60,chunk:baseline_phase1_char_safe:retrieval:48104fbda86321411a5f3411
golden_v2_candidate_4ce0a2ce83b08039ec40d827 | web | chunk:baseline_phase1_char_safe:retrieval:0360245620123d643a343b6e,chunk:baseline_phase1_char_safe:retrieval:4cf668d9d29c9b35f5d93aa8
golden_v2_candidate_4ce59a446b9bdff7379766ee | book | chunk:baseline_phase1_char_safe:retrieval:e553cb1034068289beb371a9
golden_v2_candidate_4d91d03929a99e1d94ed227d | transcript | chunk:baseline_phase1_char_safe:retrieval:0658dab0894f6911c3ff6569,chunk:baseline_phase1_char_safe:retrieval:60bdfde1efa9704a0bc0da86
golden_v2_candidate_4d983b659a9266bb8b9b0512 | transcript | chunk:baseline_phase1_char_safe:retrieval:a77a3e0d4c4efc8445ef6ba9
golden_v2_candidate_4db7703fad29632ca4478f0c | web | chunk:baseline_phase1_char_safe:retrieval:2313387282fc30c460fe176b,chunk:baseline_phase1_char_safe:retrieval:2d5edd029d5b31a64ea1167f,chunk:baseline_phase1_char_safe:retrieval:4973cd065f709cb67e58866f,chunk:baseline_phase1_char_safe:retrieval:5a479b007329c90db3e84bd6,chunk:baseline_phase1_char_safe:retrieval:9a94bc962e29920c7ca0f8d2,chunk:baseline_phase1_char_safe:retrieval:ced9de04025bde9fab6aba70
golden_v2_candidate_4e169ee0d44e7d626a6ea5c5 | transcript | chunk:baseline_phase1_char_safe:retrieval:393255b29e783ac5d5143674,chunk:baseline_phase1_char_safe:retrieval:ed6f835d63e5004ed242f037
golden_v2_candidate_4e81d1092d94e7de922d211c | transcript | chunk:baseline_phase1_char_safe:retrieval:17fc073f58485ac79f661773,chunk:baseline_phase1_char_safe:retrieval:703c8a5a434dd0f8ca692c6c,chunk:baseline_phase1_char_safe:retrieval:da52860b19370ac450b1087c,chunk:baseline_phase1_char_safe:retrieval:dc7b4fcf9fef00d0c20538e5
golden_v2_candidate_4eddc5709523a7a3ea6d0274 | web | chunk:baseline_phase1_char_safe:retrieval:8c9ecd4821ca45bfb0ccc4c1,chunk:baseline_phase1_char_safe:retrieval:a94295423a4b77376b450db6
golden_v2_candidate_4f0c2b6871c216d0d47feb89 | transcript | chunk:baseline_phase1_char_safe:retrieval:7bef7b7cb04e01854058f41d,chunk:baseline_phase1_char_safe:retrieval:7cfe5212f471b221f7e17fbb
golden_v2_candidate_500ad19970f19e06590479c5 | transcript | chunk:baseline_phase1_char_safe:retrieval:06f8f224bcf39bf25073929e,chunk:baseline_phase1_char_safe:retrieval:37a61c5cc7546e61c023d411
golden_v2_candidate_513165c4f4fd70ae5a6c2704 | transcript | chunk:baseline_phase1_char_safe:retrieval:879e01872022ab0d22e283be,chunk:baseline_phase1_char_safe:retrieval:d14dbec96df30915e6a6ab82
golden_v2_candidate_51e21dc106064e29acaf55c3 | transcript | chunk:baseline_phase1_char_safe:retrieval:962aa73d0cea0f1ab71e6da0
golden_v2_candidate_5245c2f260758e8720254c58 | transcript | chunk:baseline_phase1_char_safe:retrieval:639c16f5caeb988c926862c4,chunk:baseline_phase1_char_safe:retrieval:d60366d68372d60c88a40620
golden_v2_candidate_526e8ebb790aeb2713ba87dd | transcript | chunk:baseline_phase1_char_safe:retrieval:cf6cb49929f0f54c40899dcb
golden_v2_candidate_52898e008b74d296ea0acd13 | transcript | chunk:baseline_phase1_char_safe:retrieval:94e526fadb589d49a80c8dd4
golden_v2_candidate_534b95a4112c999607438e18 | transcript | chunk:baseline_phase1_char_safe:retrieval:2e29b5af68186c85b6e7181e
golden_v2_candidate_54626663d873e9b32d41144c | transcript | chunk:baseline_phase1_char_safe:retrieval:caff7e94ceecaf554be1a446
golden_v2_candidate_54bc830453c292cb9e1e08dc | web | chunk:baseline_phase1_char_safe:retrieval:0715e18769d0fe4446c84243,chunk:baseline_phase1_char_safe:retrieval:5777ead31bc6184a04753e0a,chunk:baseline_phase1_char_safe:retrieval:6e10d96521405ce45d534a27
golden_v2_candidate_54f7414d6a93248e7a48f057 | book | chunk:baseline_phase1_char_safe:retrieval:3cfd1d4a27cde9dd2b94cbc7
golden_v2_candidate_5514966bc755f2987d6ee9d6 | book | chunk:baseline_phase1_char_safe:retrieval:90fba70c3698756cf1785454
golden_v2_candidate_55521b60fff1961125be87e9 | web | chunk:baseline_phase1_char_safe:retrieval:0dd4a84d9b14389acffc4540,chunk:baseline_phase1_char_safe:retrieval:4a968ef3a36f208fb7904dab,chunk:baseline_phase1_char_safe:retrieval:4b7d333f067ca4d9104aab56,chunk:baseline_phase1_char_safe:retrieval:b6c5320a5001e006a28b4c7c
golden_v2_candidate_560108f730e8a3068b4b6d3a | transcript | chunk:baseline_phase1_char_safe:retrieval:098d61c12efd6f144a18e2c6,chunk:baseline_phase1_char_safe:retrieval:cf6cb49929f0f54c40899dcb,chunk:baseline_phase1_char_safe:retrieval:f407ebfc88b79100176a30f9
golden_v2_candidate_5696f4397e897a477cb806f1 | transcript | chunk:baseline_phase1_char_safe:retrieval:539c90caffbbcb4bb4dbd09c
golden_v2_candidate_56b5bf2584cda46a97fe08a9 | book | chunk:baseline_phase1_char_safe:retrieval:816afdf94a60bc297e4db153
golden_v2_candidate_577c94dada51c4f66a4a3f4f | transcript | chunk:baseline_phase1_char_safe:retrieval:9ceb8ab5c6b7c4a93caa74c9,chunk:baseline_phase1_char_safe:retrieval:b6d53220b8a28313ba1ef9a6
golden_v2_candidate_57a322745387a82ac91a66ff | transcript | chunk:baseline_phase1_char_safe:retrieval:6043dc24e209166381417bde
golden_v2_candidate_57b86ffb5d434a57c4023890 | transcript | chunk:baseline_phase1_char_safe:retrieval:0387b508b575e816e5a9ebdb,chunk:baseline_phase1_char_safe:retrieval:995ccfc04139d4eb44e32586
golden_v2_candidate_5843f857db6527b8b3d77ac5 | book | chunk:baseline_phase1_char_safe:retrieval:ed3deafc2d710125988b4281
golden_v2_candidate_585d30bce0acfa32a41d6f6b | transcript | chunk:baseline_phase1_char_safe:retrieval:055860f09e312ca8a592bbad
golden_v2_candidate_5888df5f37d1acd45f579578 | transcript | chunk:baseline_phase1_char_safe:retrieval:bde28315c1609834b60a79b9
golden_v2_candidate_58d2fd1f0fa9f39f68ac6f82 | transcript | chunk:baseline_phase1_char_safe:retrieval:59691d906070ef0ffc2a79f2,chunk:baseline_phase1_char_safe:retrieval:c0270a5ab0a963ce0afdbc8e
golden_v2_candidate_5ae05fb39bc73d2aa7f56e8b | transcript | chunk:baseline_phase1_char_safe:retrieval:080d5a8af203205dc4bbaa60,chunk:baseline_phase1_char_safe:retrieval:48104fbda86321411a5f3411
golden_v2_candidate_5b56e771433f8dcd560ad29f | transcript | chunk:baseline_phase1_char_safe:retrieval:5dce1c352efa4f7243b10150,chunk:baseline_phase1_char_safe:retrieval:b6497089ba8aaa1cf563b6c9
golden_v2_candidate_5b58607c46504c4b223a757c | transcript | chunk:baseline_phase1_char_safe:retrieval:42c73f6eecc322a807445e0e
golden_v2_candidate_5b90cd27f389d03f68b8b1a6 | transcript | chunk:baseline_phase1_char_safe:retrieval:61134bac6df062f90db612e1
golden_v2_candidate_5c9a19b276fbe70a7fa734ee | web | chunk:baseline_phase1_char_safe:retrieval:33ef2c4451b23025e990a15f,chunk:baseline_phase1_char_safe:retrieval:e9f370fc4943e986bbc85922
golden_v2_candidate_5cdc2dfc4838ebe325630c88 | web | chunk:baseline_phase1_char_safe:retrieval:15151601b325c54e305ae93f,chunk:baseline_phase1_char_safe:retrieval:c047df237332d531a0208419
golden_v2_candidate_5d04fe507e975c88c4a6cf04 | transcript | chunk:baseline_phase1_char_safe:retrieval:6cf91c0b0b4310320443b9b2,chunk:baseline_phase1_char_safe:retrieval:a3b1f9832e1ff3a2f1796747,chunk:baseline_phase1_char_safe:retrieval:c446746e05559d5d27d7c12f
golden_v2_candidate_5d07d5d3a301469db2c434af | transcript | chunk:baseline_phase1_char_safe:retrieval:b8f80bdb83c98aa6e32c28d5,chunk:baseline_phase1_char_safe:retrieval:e335c6079d49a8c4a771e382
golden_v2_candidate_5ee7526b6e605de3598502b6 | transcript | chunk:baseline_phase1_char_safe:retrieval:a370e4817c3eb2056dc61b99
golden_v2_candidate_5f0761fa4f4315210b7edb14 | transcript | chunk:baseline_phase1_char_safe:retrieval:8fd25e3a28746231297efcfa
golden_v2_candidate_5f5d3a1e63c74b99bee8014b | transcript | chunk:baseline_phase1_char_safe:retrieval:bf8d025c371582a2bff4aa9e
golden_v2_candidate_60fd253a686c61f92ff310b1 | transcript | chunk:baseline_phase1_char_safe:retrieval:4f0932d88063b6e845694d3b,chunk:baseline_phase1_char_safe:retrieval:a3b22ab72fef1173d37c0fdc
golden_v2_candidate_62a5dbe205d4befbbd2080f0 | transcript | chunk:baseline_phase1_char_safe:retrieval:8b06dfd1cb1256d9283a09ab,chunk:baseline_phase1_char_safe:retrieval:93827105531d91edc4051dc5
golden_v2_candidate_62f4807a7332b9e18ac69ce7 | book | chunk:baseline_phase1_char_safe:retrieval:56093eaef2c4249fc9b50427
golden_v2_candidate_63749d9293c3cea8b13f0909 | transcript | chunk:baseline_phase1_char_safe:retrieval:713e9bf503c7eb954be7d596
golden_v2_candidate_649807fb3bde59cb9fbc1cbb | web | chunk:baseline_phase1_char_safe:retrieval:cd6f876d19fa1afe3312b0ef
golden_v2_candidate_64c287d6ad852ffd0b2170ae | transcript | chunk:baseline_phase1_char_safe:retrieval:094f05e4f814625ca747b85a,chunk:baseline_phase1_char_safe:retrieval:492053d83d39982f3d9435df
golden_v2_candidate_64d4b5dde251df8439345a40 | transcript | chunk:baseline_phase1_char_safe:retrieval:74eca254a57f229d36d74506,chunk:baseline_phase1_char_safe:retrieval:7f2240966ef26cd89b2d66b3
golden_v2_candidate_65b53641e7a94128b026aa1e | transcript | chunk:baseline_phase1_char_safe:retrieval:4d360e4bb093827a56a6a177,chunk:baseline_phase1_char_safe:retrieval:a663e1e1fb8864a0b4246ca7
golden_v2_candidate_66299d8f0a5fb68e40ff1ec0 | web | chunk:baseline_phase1_char_safe:retrieval:b06fa8ba39782443d9fee9f8
golden_v2_candidate_665b6589591ae6f6820d5ed9 | web | chunk:baseline_phase1_char_safe:retrieval:4559eeb58187072a8fd0c38f,chunk:baseline_phase1_char_safe:retrieval:ad946741e5ca09e9ec2def1e,chunk:baseline_phase1_char_safe:retrieval:d8c918e70d1ddf01c369c2ec,chunk:baseline_phase1_char_safe:retrieval:da316acbff836ad1a82f2f56
golden_v2_candidate_673a94617da19b46a8adfe10 | web | chunk:baseline_phase1_char_safe:retrieval:0d696338ff3bbbe788e743f0,chunk:baseline_phase1_char_safe:retrieval:78616123f8fb60116e35bc51
golden_v2_candidate_683fe3ebc759c246907b26f6 | transcript | chunk:baseline_phase1_char_safe:retrieval:46cf25d58425685439b24f48,chunk:baseline_phase1_char_safe:retrieval:f5533815d7015e05ff56a25a
golden_v2_candidate_6863cba90e36612d4cab2432 | transcript | chunk:baseline_phase1_char_safe:retrieval:fe110f4e94fd235e363c89cd
golden_v2_candidate_687f118cca3dfef55ee017b6 | transcript | chunk:baseline_phase1_char_safe:retrieval:fa7d73bdeed0f20a4b0f1dc8
golden_v2_candidate_688923d238c1462908796bee | transcript | chunk:baseline_phase1_char_safe:retrieval:be94b9e8454744993c5cf628,chunk:baseline_phase1_char_safe:retrieval:e0d1249046fc3a2a65e74fb1
golden_v2_candidate_6972d87949f8c2e6bb2f4aac | transcript | chunk:baseline_phase1_char_safe:retrieval:be5d860a63296f459216cb23,chunk:baseline_phase1_char_safe:retrieval:d112b85986db7f549662017f
golden_v2_candidate_6abb9273bb524b277cb6be6e | transcript | chunk:baseline_phase1_char_safe:retrieval:2260d977aecf279f9ea43f1e,chunk:baseline_phase1_char_safe:retrieval:6a01e806b0789a7243924311
golden_v2_candidate_6ac81ef92c09f70fec0dba74 | web | chunk:baseline_phase1_char_safe:retrieval:7555c5f315dbed234b383f89,chunk:baseline_phase1_char_safe:retrieval:9cc4602dde34a324c6f215a7
golden_v2_candidate_6ad772f00527f0817ceadba0 | transcript | chunk:baseline_phase1_char_safe:retrieval:84760cd4a38b46d952f1d32a
golden_v2_candidate_6b4813d5da0583e73b73b5ce | transcript | chunk:baseline_phase1_char_safe:retrieval:7db549c3388012567e4fdfc2
golden_v2_candidate_6c3a6e4608e817af4751ba83 | transcript | chunk:baseline_phase1_char_safe:retrieval:9ff539ca459210a6944386a7,chunk:baseline_phase1_char_safe:retrieval:b6decba9d807f3765ff0ffe4
golden_v2_candidate_6c8ce0b55cc183bc5abd6e19 | transcript | chunk:baseline_phase1_char_safe:retrieval:743a139db1499bc3e73c2bbb
golden_v2_candidate_6cb114a275084277cb4cdcc3 | transcript | chunk:baseline_phase1_char_safe:retrieval:bdc23cfeae80bc5b1fd1b18f
golden_v2_candidate_6d262b16e41f7f15ce64e816 | transcript | chunk:baseline_phase1_char_safe:retrieval:31e310c02573a4f2ca35a70d,chunk:baseline_phase1_char_safe:retrieval:985e0ec9cbe8759fe9d3a158
golden_v2_candidate_6d3a94d4477e05d9529c6a42 | transcript | chunk:baseline_phase1_char_safe:retrieval:7ddc124119bdc73b68853be5
golden_v2_candidate_6d72808f69812229fe6927b5 | transcript | chunk:baseline_phase1_char_safe:retrieval:2260d977aecf279f9ea43f1e,chunk:baseline_phase1_char_safe:retrieval:6a01e806b0789a7243924311
golden_v2_candidate_6e108966c95aa68f045f4237 | transcript | chunk:baseline_phase1_char_safe:retrieval:56d76003d8f50acc4d374c91,chunk:baseline_phase1_char_safe:retrieval:c0d9a220607ac9f4a31a6740
golden_v2_candidate_6e584cc25571301006b28829 | transcript | chunk:baseline_phase1_char_safe:retrieval:fa3c072bfc5a18995263ddd3
golden_v2_candidate_6edc49e59aba3168d62100db | transcript | chunk:baseline_phase1_char_safe:retrieval:b07c6c41426fe9d9a6998038,chunk:baseline_phase1_char_safe:retrieval:b1687dec380d9b9cd4519b86
golden_v2_candidate_6f34eac32a3963508ac2804e | transcript | chunk:baseline_phase1_char_safe:retrieval:df294386df7ca934c1d17f0a
golden_v2_candidate_6f651e9129fdf2f2a0a3fe19 | transcript | chunk:baseline_phase1_char_safe:retrieval:81e72c188a128c41310bf039,chunk:baseline_phase1_char_safe:retrieval:d7c38fea2b523e1b07d45ce6
golden_v2_candidate_6fbdeba1a3a2c01b6142716e | book | chunk:baseline_phase1_char_safe:retrieval:3bc0b6cbed2cc46a520fbcd7
golden_v2_candidate_7075e4137fedd1c46b765f63 | transcript | chunk:baseline_phase1_char_safe:retrieval:6b40bc55b0a643a1a02f5ee7,chunk:baseline_phase1_char_safe:retrieval:e866f982f657c8c97cbffe2f
golden_v2_candidate_7089c90b8b081c927767a1bd | web | chunk:baseline_phase1_char_safe:retrieval:4b7c45a34b9b91fab9aed2a2,chunk:baseline_phase1_char_safe:retrieval:5289f3e2802a1cb7e08bdfc6,chunk:baseline_phase1_char_safe:retrieval:80cfe5a2f0113d9291f0178e,chunk:baseline_phase1_char_safe:retrieval:ee88f610adbf74a07685a18c
golden_v2_candidate_71eb1c673556ce29282d7c77 | transcript | chunk:baseline_phase1_char_safe:retrieval:2f103c08138980dc08f3d701,chunk:baseline_phase1_char_safe:retrieval:c61235de8426f89b73e6d88f
golden_v2_candidate_7268108abd3f01b6c0b93fab | transcript | chunk:baseline_phase1_char_safe:retrieval:17fc073f58485ac79f661773,chunk:baseline_phase1_char_safe:retrieval:703c8a5a434dd0f8ca692c6c,chunk:baseline_phase1_char_safe:retrieval:da52860b19370ac450b1087c,chunk:baseline_phase1_char_safe:retrieval:dc7b4fcf9fef00d0c20538e5
golden_v2_candidate_72bf7be24cb4401dc67fe88c | transcript | chunk:baseline_phase1_char_safe:retrieval:6e5e80586064a15665e73f58
golden_v2_candidate_7351b5783ccf6f70e5b7f3c3 | transcript | chunk:baseline_phase1_char_safe:retrieval:a1f36813297aa8bd44ada453
golden_v2_candidate_7475ba1d156bd539b37789da | transcript | chunk:baseline_phase1_char_safe:retrieval:643692ed3eb878e6bd8a7b17,chunk:baseline_phase1_char_safe:retrieval:ac1958a33edcdcdbbe4a20e5,chunk:baseline_phase1_char_safe:retrieval:cfda40a0220c20c3295a2dd8
golden_v2_candidate_7503ea8ed96268a33ec0e348 | transcript | chunk:baseline_phase1_char_safe:retrieval:0831007a860df03845721be5,chunk:baseline_phase1_char_safe:retrieval:4e2c9aa27765747c1eac1892,chunk:baseline_phase1_char_safe:retrieval:dbb9cb23b443a1f72d55b97a
golden_v2_candidate_759290c07e26abb47c5cd32c | book | chunk:baseline_phase1_char_safe:retrieval:78044c34a5123e018a89ac54
golden_v2_candidate_766717e3c516a31d2ce63468 | transcript | chunk:baseline_phase1_char_safe:retrieval:9a6590d47d1dec22e2a432b2,chunk:baseline_phase1_char_safe:retrieval:e65bdece07b6355426f64ce0
golden_v2_candidate_771321972a098ad0c017687b | transcript | chunk:baseline_phase1_char_safe:retrieval:b70faa8a4dff1c5949149011
golden_v2_candidate_771d4664dea6ae4f96c28772 | transcript | chunk:baseline_phase1_char_safe:retrieval:93827105531d91edc4051dc5,chunk:baseline_phase1_char_safe:retrieval:ff4c6ebce3c21d140cc408fa
golden_v2_candidate_784b5773c0fc1c36aa2e01d9 | web | chunk:baseline_phase1_char_safe:retrieval:11b59dff91db0d86e7153ad5,chunk:baseline_phase1_char_safe:retrieval:382f69715d86daefde28110e
golden_v2_candidate_7a2356fe08126acd4f7cc37a | web | chunk:baseline_phase1_char_safe:retrieval:5e4de6f834f096b753de8e2e
golden_v2_candidate_7ca9c253a2f73ecf67cd1d86 | transcript | chunk:baseline_phase1_char_safe:retrieval:93ac15990d7effd48be6ded7,chunk:baseline_phase1_char_safe:retrieval:c81850e0080eb8cf5d47363d
golden_v2_candidate_7cbe6d1c03e421d99f289de2 | web | chunk:baseline_phase1_char_safe:retrieval:018bc6cd2a5b000dcc9c916e,chunk:baseline_phase1_char_safe:retrieval:eb28e6a612a0a453e9baa7f5
golden_v2_candidate_7cff0406bd934efdfe436daf | transcript | chunk:baseline_phase1_char_safe:retrieval:381d611e899ed715410a25b5
golden_v2_candidate_7d44eed5d6fccef82b810d88 | transcript | chunk:baseline_phase1_char_safe:retrieval:10fa51d4d13d644849565d54,chunk:baseline_phase1_char_safe:retrieval:9cbec2eb373eeca39778c06d
golden_v2_candidate_7ddb5fa280f4414706f65fa2 | transcript | chunk:baseline_phase1_char_safe:retrieval:16e16da04181f4da84636762,chunk:baseline_phase1_char_safe:retrieval:a59614d4b8278c0759d2d4f7
golden_v2_candidate_7e2749aab7b6be9a99ff1906 | transcript | chunk:baseline_phase1_char_safe:retrieval:42af53045fb736ae03d2fcc1,chunk:baseline_phase1_char_safe:retrieval:a9c67f6191636fdb836fface
golden_v2_candidate_7e320f565f9ea9cead30d66a | transcript | chunk:baseline_phase1_char_safe:retrieval:2477b908b5f30a6a91e0a236,chunk:baseline_phase1_char_safe:retrieval:3239069a396cb3bcc6ee0166
golden_v2_candidate_7ed15df5b5d4c83d6b0e666f | web | chunk:baseline_phase1_char_safe:retrieval:1c3ada6dc3bd3fddd19984b7,chunk:baseline_phase1_char_safe:retrieval:9c644d9c59f1cae86efed2ea,chunk:baseline_phase1_char_safe:retrieval:ff34d0ba3250e875b5809985
golden_v2_candidate_7facc9a3d044b163cfe1862f | book | chunk:baseline_phase1_char_safe:retrieval:2c79f31414b42fb5665db3e8
golden_v2_candidate_807703f2d02e7a5f95413005 | transcript | chunk:baseline_phase1_char_safe:retrieval:ed189d075429440288350a24
golden_v2_candidate_80ab2316495ae7c092035941 | transcript | chunk:baseline_phase1_char_safe:retrieval:f471197d8b03e7aa0b4a1081
golden_v2_candidate_81ff1bad719d4520359f2f0f | web | chunk:baseline_phase1_char_safe:retrieval:7fccb3e979ac22116b9faa24,chunk:baseline_phase1_char_safe:retrieval:a6e95f3115916ee457029e9e
golden_v2_candidate_83599f2c42e347698d512bf6 | transcript | chunk:baseline_phase1_char_safe:retrieval:aa37d2d5a5efbf530d3a18ee,chunk:baseline_phase1_char_safe:retrieval:fa3f4be46018165de0797498
golden_v2_candidate_8391ccfcd84ae46b1f72b20c | book | chunk:baseline_phase1_char_safe:retrieval:41817e00961028a9958c12c5
golden_v2_candidate_839aed7c7546654a68ea6f03 | transcript | chunk:baseline_phase1_char_safe:retrieval:4f76d18635cf6ee5f501b677
golden_v2_candidate_84008aac939c8e8ea589617a | transcript | chunk:baseline_phase1_char_safe:retrieval:377fed28164a6cb4be8b41f7,chunk:baseline_phase1_char_safe:retrieval:e845b62ebfdb4a527bc34d05
golden_v2_candidate_84759f926466ccfd72b44f23 | transcript | chunk:baseline_phase1_char_safe:retrieval:ecd25df1338f04700de74a2e
golden_v2_candidate_848f174621aca8b6b8f2e7f3 | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd,chunk:baseline_phase1_char_safe:retrieval:bd123f42cf8bc714ca160a86
golden_v2_candidate_84c6f4429dfbe1855b874f1d | transcript | chunk:baseline_phase1_char_safe:retrieval:148b619834a2665ff59c7185
golden_v2_candidate_8512189b04b87a2bd73f5a75 | transcript | chunk:baseline_phase1_char_safe:retrieval:724e4b2614b5bb91cd3e7436
golden_v2_candidate_857c71a445cae2c6527aca12 | transcript | chunk:baseline_phase1_char_safe:retrieval:1e60315f1c6daa0e90d2044a,chunk:baseline_phase1_char_safe:retrieval:a55a52a967923d8544a4c295
golden_v2_candidate_85842ce70cb8fb271e95d55c | transcript | chunk:baseline_phase1_char_safe:retrieval:a678ca099628dabb332d3817,chunk:baseline_phase1_char_safe:retrieval:bedfaf927e51319247b6f4f3
golden_v2_candidate_85b1eb4bb65d45dbc5190cc5 | transcript | chunk:baseline_phase1_char_safe:retrieval:5c96b5d69c9867fd8841195c
golden_v2_candidate_86820b454e3c8cdee6593300 | web | chunk:baseline_phase1_char_safe:retrieval:2313387282fc30c460fe176b,chunk:baseline_phase1_char_safe:retrieval:2d5edd029d5b31a64ea1167f,chunk:baseline_phase1_char_safe:retrieval:4973cd065f709cb67e58866f,chunk:baseline_phase1_char_safe:retrieval:5a479b007329c90db3e84bd6,chunk:baseline_phase1_char_safe:retrieval:9a94bc962e29920c7ca0f8d2,chunk:baseline_phase1_char_safe:retrieval:ced9de04025bde9fab6aba70
golden_v2_candidate_8712a278768203eaf9b7860f | transcript | chunk:baseline_phase1_char_safe:retrieval:2cb12148e3821ac80fba8662,chunk:baseline_phase1_char_safe:retrieval:ff68100e1cf50d627051b096
golden_v2_candidate_87306f6024587844fa2e8b83 | transcript | chunk:baseline_phase1_char_safe:retrieval:cc8066253d0f3fa5eb66732c
golden_v2_candidate_883b6628a55f54b2ae2022a6 | transcript | chunk:baseline_phase1_char_safe:retrieval:bb0e90dd9b435501fa0c8900
golden_v2_candidate_890e31f64f622676180203b1 | transcript | chunk:baseline_phase1_char_safe:retrieval:643692ed3eb878e6bd8a7b17,chunk:baseline_phase1_char_safe:retrieval:ac1958a33edcdcdbbe4a20e5,chunk:baseline_phase1_char_safe:retrieval:cfda40a0220c20c3295a2dd8
golden_v2_candidate_8969bb1bdf824dfd7c46bbd0 | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd
golden_v2_candidate_8995cc36aa6580c02f83f7b2 | transcript | chunk:baseline_phase1_char_safe:retrieval:0c1fc7923c6611049fb7fc05,chunk:baseline_phase1_char_safe:retrieval:7c59f0a3b05400a3e7bb2e17
golden_v2_candidate_89c081b2f16e9a95a56b3248 | transcript | chunk:baseline_phase1_char_safe:retrieval:098d61c12efd6f144a18e2c6,chunk:baseline_phase1_char_safe:retrieval:cf6cb49929f0f54c40899dcb,chunk:baseline_phase1_char_safe:retrieval:f407ebfc88b79100176a30f9
golden_v2_candidate_8a25392b5603d74806e11287 | transcript | chunk:baseline_phase1_char_safe:retrieval:9fb7fa93526d464d2ad45e1b,chunk:baseline_phase1_char_safe:retrieval:ba001618ccd5e2ab1ba25e65
golden_v2_candidate_8a6c8ee24edce020341624a6 | transcript | chunk:baseline_phase1_char_safe:retrieval:2590325423e12de333046102,chunk:baseline_phase1_char_safe:retrieval:4925c0c68dea865411cdc122,chunk:baseline_phase1_char_safe:retrieval:a257a3632068dccd058d6bba
golden_v2_candidate_8a7fbff6405b8d7971435217 | transcript | chunk:baseline_phase1_char_safe:retrieval:1ced0a6b534f93cde36f8b0d,chunk:baseline_phase1_char_safe:retrieval:a9c67f6191636fdb836fface
golden_v2_candidate_8af157ce17092164484c0f57 | web | chunk:baseline_phase1_char_safe:retrieval:253a10d19c9bbea0d36e09a8
golden_v2_candidate_8b58e9dad76326e4ad481235 | book | chunk:baseline_phase1_char_safe:retrieval:48b8d3ef0456ac0cc3bc854d
golden_v2_candidate_8c410c8fdc0e936cd4f6d48a | transcript | chunk:baseline_phase1_char_safe:retrieval:2d57b6135e3c368523904293
golden_v2_candidate_8c5f6a8e4d95199d779a5e27 | transcript | chunk:baseline_phase1_char_safe:retrieval:12eda2f2dc8bae6ddfa6ef9f,chunk:baseline_phase1_char_safe:retrieval:37930c98e51f96ccf23949e3,chunk:baseline_phase1_char_safe:retrieval:ec8e9f458b8b9c07c7384220
golden_v2_candidate_8c7e230c195badfd3072e906 | transcript | chunk:baseline_phase1_char_safe:retrieval:0298d75205ad0ace2c55e720,chunk:baseline_phase1_char_safe:retrieval:6dc6e52e03089936827b38f2
golden_v2_candidate_8cd0cf8cab590fb3d856a28f | transcript | chunk:baseline_phase1_char_safe:retrieval:08ed23ac4584ffcbe1102289,chunk:baseline_phase1_char_safe:retrieval:5055da4ee00fd3a4b7cd397c,chunk:baseline_phase1_char_safe:retrieval:5dce1c352efa4f7243b10150
golden_v2_candidate_8d0211efeb1f9ba94c48749b | transcript | chunk:baseline_phase1_char_safe:retrieval:5463a9708a38f46fd30096e0
golden_v2_candidate_8e10dec63af89bab45a49f6e | transcript | chunk:baseline_phase1_char_safe:retrieval:3c8c8762e293de1f78387d22
golden_v2_candidate_8f9734d404d0798f84b45947 | transcript | chunk:baseline_phase1_char_safe:retrieval:f091ffb2faa8ea2c58ccc949
golden_v2_candidate_8f9752ba08de2db5203a9e95 | transcript | chunk:baseline_phase1_char_safe:retrieval:0ef21ee81a6bcb9205fb6c37,chunk:baseline_phase1_char_safe:retrieval:56d76003d8f50acc4d374c91
golden_v2_candidate_9021920f5b15da57950a43df | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd,chunk:baseline_phase1_char_safe:retrieval:bd123f42cf8bc714ca160a86
golden_v2_candidate_90e2d271a39091b4e47f0efd | book | chunk:baseline_phase1_char_safe:retrieval:1fdc557b96a8489e8371a6e9,chunk:baseline_phase1_char_safe:retrieval:914578879896ad0ad30ac3e3
golden_v2_candidate_91979b0be8e4c2fa49068b85 | web | chunk:baseline_phase1_char_safe:retrieval:8e72cc4dae7f6740ef338e11
golden_v2_candidate_91b6f0386c30667941df7685 | book | chunk:baseline_phase1_char_safe:retrieval:25cd93adc17b512ce6e7a61c
golden_v2_candidate_92045aa224ba1a5274006de2 | transcript | chunk:baseline_phase1_char_safe:retrieval:46cf25d58425685439b24f48,chunk:baseline_phase1_char_safe:retrieval:f5533815d7015e05ff56a25a
golden_v2_candidate_925616d5ce83cb348416e9fe | transcript | chunk:baseline_phase1_char_safe:retrieval:0387b508b575e816e5a9ebdb,chunk:baseline_phase1_char_safe:retrieval:995ccfc04139d4eb44e32586
golden_v2_candidate_92869710906a4b5367e9b5e4 | transcript | chunk:baseline_phase1_char_safe:retrieval:14b303dae7afe99d25a85c77
golden_v2_candidate_928d91671b445420f3f13f96 | transcript | chunk:baseline_phase1_char_safe:retrieval:f1660dd52274e459c45e0523
golden_v2_candidate_92bcd82df4d551416d3b1fe7 | transcript | chunk:baseline_phase1_char_safe:retrieval:47c8bf2c4ca9d7d2710c6eca
golden_v2_candidate_93ee824e5a3e54ee24094c8e | transcript | chunk:baseline_phase1_char_safe:retrieval:7a6d192f7ddc7fdae9fd87ce
golden_v2_candidate_9536f6c35f2cea0bd008360f | transcript | chunk:baseline_phase1_char_safe:retrieval:3401c54c7a30229399538aab
golden_v2_candidate_95da8048fb4842ab7dddfbcf | transcript | chunk:baseline_phase1_char_safe:retrieval:ac1958a33edcdcdbbe4a20e5
golden_v2_candidate_9692e702a95f8c1c305c7689 | web | chunk:baseline_phase1_char_safe:retrieval:cd8c44abe1a5101c16901aea
golden_v2_candidate_96ba8baf76f5ab10b16d76fe | transcript | chunk:baseline_phase1_char_safe:retrieval:0ce1d7a351b454c0683cfac4,chunk:baseline_phase1_char_safe:retrieval:6f22095d1fdfd5ccf4d6e776
golden_v2_candidate_96c9a4b2827d3de227581b93 | transcript | chunk:baseline_phase1_char_safe:retrieval:de17470e02d432515682851d
golden_v2_candidate_96cd6a97eff15bc59bf8b280 | transcript | chunk:baseline_phase1_char_safe:retrieval:14b303dae7afe99d25a85c77
golden_v2_candidate_97af19f15d36837200f77c5e | transcript | chunk:baseline_phase1_char_safe:retrieval:0346a9e18bd57f7edc825afc
golden_v2_candidate_97dd8162866125f79c433741 | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd,chunk:baseline_phase1_char_safe:retrieval:20fd4029f6cf3e881b5b21cf
golden_v2_candidate_980c6db481e2ca8e186b1e42 | transcript | chunk:baseline_phase1_char_safe:retrieval:2aea3c871ce687ebcf3e7113,chunk:baseline_phase1_char_safe:retrieval:e7559e8c4faa0546c98d3cb0
golden_v2_candidate_9815a69fe691e1b1b3c6679e | web | chunk:baseline_phase1_char_safe:retrieval:53e4168746276c13654b0d06
golden_v2_candidate_9823176f50675360cc26b004 | transcript | chunk:baseline_phase1_char_safe:retrieval:19c47d2c868cc19a4aaf7038
golden_v2_candidate_98abefb8b736e63d1cbb39d3 | book | chunk:baseline_phase1_char_safe:retrieval:56093eaef2c4249fc9b50427
golden_v2_candidate_9955127a1f2c5a2f5a9a75c6 | transcript | chunk:baseline_phase1_char_safe:retrieval:2c40c84f8645c42635c6b7e1,chunk:baseline_phase1_char_safe:retrieval:b739297bb205aca087af794b
golden_v2_candidate_9961aba9795cf9235aa5d4b1 | book | chunk:baseline_phase1_char_safe:retrieval:990c2ed3fb08d4593a51ba44
golden_v2_candidate_996a7e557f7c850d3a9b192c | book | chunk:baseline_phase1_char_safe:retrieval:2d1d74919151b62320b4f901
golden_v2_candidate_99bdc717f8b1c64bf7d417b7 | transcript | chunk:baseline_phase1_char_safe:retrieval:13740205a15b8e61f551d2ff,chunk:baseline_phase1_char_safe:retrieval:202ba84c1209d77adfc40342
golden_v2_candidate_9a6ca47034b911663cb641a3 | transcript | chunk:baseline_phase1_char_safe:retrieval:4b1c153409f6fde949781d48,chunk:baseline_phase1_char_safe:retrieval:d3f0eb72fa499f5d5cc0f9c0
golden_v2_candidate_9a7eb39b30f0aea78174b986 | transcript | chunk:baseline_phase1_char_safe:retrieval:2176a9a67fb6f545789ad7dd,chunk:baseline_phase1_char_safe:retrieval:cad30b9bb72ee02632ef6367
golden_v2_candidate_9aaa1950251e2ba33fcdbdcf | transcript | chunk:baseline_phase1_char_safe:retrieval:1a52f21b79175a2b1184d317,chunk:baseline_phase1_char_safe:retrieval:ff4e51aeecab01d08ab789bc
golden_v2_candidate_9ae16488d69db5ee4e60d5ac | transcript | chunk:baseline_phase1_char_safe:retrieval:02fe4b136bc02a242f62d7c5
golden_v2_candidate_9b71e907b860840da813c24d | transcript | chunk:baseline_phase1_char_safe:retrieval:9e9c18d4535c36b1f76efd65
golden_v2_candidate_9c71036ac1d2cf4fc12c80e9 | web | chunk:baseline_phase1_char_safe:retrieval:06f523c41b0ff59ea1d5940a,chunk:baseline_phase1_char_safe:retrieval:40787a243fedba56e80a0bff
golden_v2_candidate_9cafca223c509cb9afd75c70 | transcript | chunk:baseline_phase1_char_safe:retrieval:a59614d4b8278c0759d2d4f7,chunk:baseline_phase1_char_safe:retrieval:c64b40f853c142fef3b2b7a2,chunk:baseline_phase1_char_safe:retrieval:c7ffb432ed43a259c3d4938b
golden_v2_candidate_9d936a352bbba4a264f8e813 | web | chunk:baseline_phase1_char_safe:retrieval:53e4168746276c13654b0d06
golden_v2_candidate_9e43481cfe3b4a991e30a16f | transcript | chunk:baseline_phase1_char_safe:retrieval:1b88e33e04c756793d7bc9fb,chunk:baseline_phase1_char_safe:retrieval:a8304bdc26498778f1951e2d
golden_v2_candidate_9eda1eaeef3faa33a709930e | transcript | chunk:baseline_phase1_char_safe:retrieval:2ef0ed10c7a92d1b3e8a14a2,chunk:baseline_phase1_char_safe:retrieval:3a86a446c81c06422b20c5d7,chunk:baseline_phase1_char_safe:retrieval:448975862eea6a50771c62c4
golden_v2_candidate_9ee509b8e6aa25564b48d872 | transcript | chunk:baseline_phase1_char_safe:retrieval:6603cc95546c6abf715f8da8,chunk:baseline_phase1_char_safe:retrieval:f916a0476d087038af031b91
golden_v2_candidate_9f062d5ea99fc899cd12e15a | transcript | chunk:baseline_phase1_char_safe:retrieval:bab1126acc150cc6ca9a603c
golden_v2_candidate_a009435e5021ec75b13b268c | book | chunk:baseline_phase1_char_safe:retrieval:e55ff6318dcd54df224957fe
golden_v2_candidate_a07c9bb9dcfb9aa6e9f66248 | transcript | chunk:baseline_phase1_char_safe:retrieval:b2f8c0b8d181968ff612e0fd,chunk:baseline_phase1_char_safe:retrieval:f24b691b7e6d94749c03cf7b
golden_v2_candidate_a0a088ce8762df31b75db35a | transcript | chunk:baseline_phase1_char_safe:retrieval:6043dc24e209166381417bde
golden_v2_candidate_a0a8f8c719ae287a8b241406 | transcript | chunk:baseline_phase1_char_safe:retrieval:966fb3911f53306197de5020
golden_v2_candidate_a0c7bf7fb940c9c3d5569eb2 | transcript | chunk:baseline_phase1_char_safe:retrieval:63c4064502039dfb7927df54,chunk:baseline_phase1_char_safe:retrieval:84dc9f810a0459df9749c7da,chunk:baseline_phase1_char_safe:retrieval:c831738c463ef1665ed36a44
golden_v2_candidate_a115832e0ec58f615e87093f | transcript | chunk:baseline_phase1_char_safe:retrieval:90457644706705a4182f3e4b,chunk:baseline_phase1_char_safe:retrieval:ffbd53ef10cb3e0ed5c0c035
golden_v2_candidate_a2474e26e2ea1590a3b4242e | transcript | chunk:baseline_phase1_char_safe:retrieval:8133297406f4a83934797d4d,chunk:baseline_phase1_char_safe:retrieval:b3e5bb488ede51eb07484fb9
golden_v2_candidate_a355413937dc891daaf92251 | book | chunk:baseline_phase1_char_safe:retrieval:d3d1f119611f7e289c9a1639
golden_v2_candidate_a42f3a4bd069894fb434c462 | transcript | chunk:baseline_phase1_char_safe:retrieval:3feb405bab53bb4896ee5874,chunk:baseline_phase1_char_safe:retrieval:57bba827aa97ff599234c5ba
golden_v2_candidate_a4546bc21a452bcd7455a21c | transcript | chunk:baseline_phase1_char_safe:retrieval:0ef21ee81a6bcb9205fb6c37
golden_v2_candidate_a51d1c1ed9c0e179b90c081d | transcript | chunk:baseline_phase1_char_safe:retrieval:42c73f6eecc322a807445e0e
golden_v2_candidate_a59567c0c9a80422ac82dea7 | transcript | chunk:baseline_phase1_char_safe:retrieval:31819b340f70424e5ee47fae,chunk:baseline_phase1_char_safe:retrieval:be94b9e8454744993c5cf628
golden_v2_candidate_a61f77ea35a1e58dd3cbab14 | web | chunk:baseline_phase1_char_safe:retrieval:1691d203ac1fc708499caa4b,chunk:baseline_phase1_char_safe:retrieval:207141fcdcd6039b8b838d27
golden_v2_candidate_a648d6b3ba4634c5381c0293 | transcript | chunk:baseline_phase1_char_safe:retrieval:4834bc1792ad4162d419cca6,chunk:baseline_phase1_char_safe:retrieval:90457644706705a4182f3e4b
golden_v2_candidate_a6be6c9376e1251079271e43 | web | chunk:baseline_phase1_char_safe:retrieval:cb00ce39c7433ff87edbe034
golden_v2_candidate_a711257d61731a35c59af075 | web | chunk:baseline_phase1_char_safe:retrieval:f7813f02382d18c2856138db
golden_v2_candidate_a7fdf8ffee140d82351fe26d | transcript | chunk:baseline_phase1_char_safe:retrieval:b82883877ff2d3f394b0ecf2
golden_v2_candidate_a8117f7034a0aafa01aa31bf | transcript | chunk:baseline_phase1_char_safe:retrieval:892364b72cfeea4e765aaa60
golden_v2_candidate_a8aa81ba9ef504b6e43819c3 | transcript | chunk:baseline_phase1_char_safe:retrieval:95b8d2a032bf7153a3b75756,chunk:baseline_phase1_char_safe:retrieval:c0042468054eb1b9f79d7a6a
golden_v2_candidate_a8ebb64a2c9a9a9166a74955 | transcript | chunk:baseline_phase1_char_safe:retrieval:581804d8d3658ca71e21d2e1,chunk:baseline_phase1_char_safe:retrieval:7b4f1865e0002d1a038e4313
golden_v2_candidate_a96af300ff481122b23fee63 | transcript | chunk:baseline_phase1_char_safe:retrieval:84760cd4a38b46d952f1d32a
golden_v2_candidate_a979fa0398ea81c2af807b05 | transcript | chunk:baseline_phase1_char_safe:retrieval:4b1c153409f6fde949781d48,chunk:baseline_phase1_char_safe:retrieval:59872d83d0df15f1bf1cfa43
golden_v2_candidate_ab25b49334b4a8ad0fe00867 | transcript | chunk:baseline_phase1_char_safe:retrieval:535f746ba408f1856577c49e,chunk:baseline_phase1_char_safe:retrieval:7a6d192f7ddc7fdae9fd87ce
golden_v2_candidate_ab7dfab0bfeb8b781d127a85 | transcript | chunk:baseline_phase1_char_safe:retrieval:ade16507d6e531fc3ace0187,chunk:baseline_phase1_char_safe:retrieval:c61235de8426f89b73e6d88f,chunk:baseline_phase1_char_safe:retrieval:f0b97dfc8cd998d871a9fe7d
golden_v2_candidate_abbec2aa1eae1aa1ac0ba0cd | transcript | chunk:baseline_phase1_char_safe:retrieval:0831007a860df03845721be5,chunk:baseline_phase1_char_safe:retrieval:640568df54e76e49447181dc
golden_v2_candidate_abccc6e9611a9838ea50afc1 | transcript | chunk:baseline_phase1_char_safe:retrieval:6b07a2d92aa46d0d0eb15b01
golden_v2_candidate_ac0d9c95e9fc8a1555ad8aa5 | transcript | chunk:baseline_phase1_char_safe:retrieval:24064e5eed64ac15500a5f9c,chunk:baseline_phase1_char_safe:retrieval:b4883b5edf68402cf75ea77a
golden_v2_candidate_ad1374f57d8e6158fad5f4a9 | transcript | chunk:baseline_phase1_char_safe:retrieval:fb8e56e096a910b98443d337
golden_v2_candidate_ad4f1bcd7a873bc7c6887b66 | transcript | chunk:baseline_phase1_char_safe:retrieval:30aa629eb9368d1c1020f667
golden_v2_candidate_ad6b2fa4c50d22ef9e9e4408 | transcript | chunk:baseline_phase1_char_safe:retrieval:0054d92b331e056e4e041eb4
golden_v2_candidate_ae461eba9a77bd9f2bf67aaa | book | chunk:baseline_phase1_char_safe:retrieval:c2f4f7184b49782444cda910
golden_v2_candidate_ae706e3a591565df0f8da0cd | transcript | chunk:baseline_phase1_char_safe:retrieval:b57eb6bf59f818e3e7edeba8,chunk:baseline_phase1_char_safe:retrieval:b70faa8a4dff1c5949149011
golden_v2_candidate_afb1a87461c388df7fa772c3 | transcript | chunk:baseline_phase1_char_safe:retrieval:0908be57786f6367a7ee70bf,chunk:baseline_phase1_char_safe:retrieval:60ede679d0dc7a10a68fe001,chunk:baseline_phase1_char_safe:retrieval:c8da1a9aedcca7a58997143f
golden_v2_candidate_b030f996c3668ee13c2ecc5e | transcript | chunk:baseline_phase1_char_safe:retrieval:332843b24ab4f1d854a828ea,chunk:baseline_phase1_char_safe:retrieval:6fe0a4dc7d930d1834de9e87
golden_v2_candidate_b06e11e808088575e0f556d2 | transcript | chunk:baseline_phase1_char_safe:retrieval:b9901bfb26f91599e60fc264,chunk:baseline_phase1_char_safe:retrieval:da8ceb59b5a482f884620380
golden_v2_candidate_b0d6013dc8ab6c7b7cbb57b8 | transcript | chunk:baseline_phase1_char_safe:retrieval:fa17ddbf4668f8ac1bce4ed4
golden_v2_candidate_b197b7d637afeb7cd738903e | transcript | chunk:baseline_phase1_char_safe:retrieval:78847f2ccd532dc9bd253735
golden_v2_candidate_b1da5fbff4dd7ab978590ffa | web | chunk:baseline_phase1_char_safe:retrieval:07a483edcdaefc9d5ec4eab9,chunk:baseline_phase1_char_safe:retrieval:1553c0fdf2acd8cd61136920,chunk:baseline_phase1_char_safe:retrieval:46d33d22bae1c36fa592317b
golden_v2_candidate_b27b417b21d6efcec56cc0a6 | transcript | chunk:baseline_phase1_char_safe:retrieval:2f8cce6503361eb27c8553e5
golden_v2_candidate_b2c9ef616a7ad63f953e3dad | transcript | chunk:baseline_phase1_char_safe:retrieval:3195a5cedf8a7762a0febd72,chunk:baseline_phase1_char_safe:retrieval:a394eb18ff2e3bf42c2d86cf
golden_v2_candidate_b334b917f0b2cfba88ec0fd6 | transcript | chunk:baseline_phase1_char_safe:retrieval:57078478f72667ecbd741925
golden_v2_candidate_b35a83c9739afc480bba4d5d | book | chunk:baseline_phase1_char_safe:retrieval:555203f5288c055639117705,chunk:baseline_phase1_char_safe:retrieval:78044c34a5123e018a89ac54
golden_v2_candidate_b387e7094348f160b022a268 | web | chunk:baseline_phase1_char_safe:retrieval:24efc74fbbbadd8821790c44,chunk:baseline_phase1_char_safe:retrieval:a14ac260759e5686cd65ce1f
golden_v2_candidate_b395216b9c1ed80bb9f4d592 | book | chunk:baseline_phase1_char_safe:retrieval:1e99613d2868c13232e0c5bd
golden_v2_candidate_b3ed44fa3b80f94b3742fd83 | transcript | chunk:baseline_phase1_char_safe:retrieval:de4944894b5c7d351f03425e
golden_v2_candidate_b4c37295440ca660d03c4965 | transcript | chunk:baseline_phase1_char_safe:retrieval:f7e840fd35956d9c0e34d0b7
golden_v2_candidate_b5013808994c1d14545322a8 | transcript | chunk:baseline_phase1_char_safe:retrieval:20749d34c570f4a2e0d8512e,chunk:baseline_phase1_char_safe:retrieval:a0d4bda011844a24382f26d7
golden_v2_candidate_b59de63a7c605e51370607b9 | transcript | chunk:baseline_phase1_char_safe:retrieval:4f39f047da24337f7da50525,chunk:baseline_phase1_char_safe:retrieval:9f95c9dd5a135999d090f03b
golden_v2_candidate_b5efa0820af75434da9c50cc | transcript | chunk:baseline_phase1_char_safe:retrieval:0458f7fdbd8d8c934a5d60d3,chunk:baseline_phase1_char_safe:retrieval:91da43024b999b354b46c8b3,chunk:baseline_phase1_char_safe:retrieval:f32ce26723b38dedd9bbfabc
golden_v2_candidate_b60aa5e1d62723b3d55c0ec8 | transcript | chunk:baseline_phase1_char_safe:retrieval:839215f6583b12ba1245849d,chunk:baseline_phase1_char_safe:retrieval:ac1f0e6c899ff88a3767039f,chunk:baseline_phase1_char_safe:retrieval:b68206694a98f1212e7485ae
golden_v2_candidate_b6433cb9d46ef3e140e84172 | web | chunk:baseline_phase1_char_safe:retrieval:7fccb3e979ac22116b9faa24,chunk:baseline_phase1_char_safe:retrieval:a6e95f3115916ee457029e9e
golden_v2_candidate_b6b3fcd4e6a42e9a2169fdd1 | transcript | chunk:baseline_phase1_char_safe:retrieval:44e9e11a243d218787615d2a,chunk:baseline_phase1_char_safe:retrieval:4ff5cd566b9e7307e3372e88,chunk:baseline_phase1_char_safe:retrieval:da8ceb59b5a482f884620380
golden_v2_candidate_b6c573828de4d8a7409474c4 | transcript | chunk:baseline_phase1_char_safe:retrieval:377fed28164a6cb4be8b41f7,chunk:baseline_phase1_char_safe:retrieval:fa8b94598ba3547ddfad7156
golden_v2_candidate_b7058cb689b1ed12a5ec3e80 | transcript | chunk:baseline_phase1_char_safe:retrieval:0f3f3c06ec8d42611ce25055,chunk:baseline_phase1_char_safe:retrieval:c752eb377caca8522337fde7
golden_v2_candidate_b7e25d47a37b6f8c32e04c10 | transcript | chunk:baseline_phase1_char_safe:retrieval:f60036be8b905567844e3af6
golden_v2_candidate_b948288455b1e341fc1c952d | web | chunk:baseline_phase1_char_safe:retrieval:0925c218b2c0a8aacb80efac,chunk:baseline_phase1_char_safe:retrieval:11c8df5ef8d2b52644201bbf,chunk:baseline_phase1_char_safe:retrieval:3e0f2f5f9100246aebf4c32b,chunk:baseline_phase1_char_safe:retrieval:9150026f0651529a001de4a0,chunk:baseline_phase1_char_safe:retrieval:dca658b97883207ba9e48493,chunk:baseline_phase1_char_safe:retrieval:e0a99641e89b972e7fbc2eae
golden_v2_candidate_b962f350dff23f1d8322363e | transcript | chunk:baseline_phase1_char_safe:retrieval:05be2ca93ca37267c8f963c6,chunk:baseline_phase1_char_safe:retrieval:2499f8cc392577b959877907
golden_v2_candidate_b98d4750a719add5292edb19 | transcript | chunk:baseline_phase1_char_safe:retrieval:4ccdb928b55981ceec60c8e8,chunk:baseline_phase1_char_safe:retrieval:4e74fc32fff557bdf4598f9f
golden_v2_candidate_ba2e28d6edf7e86d0ea3e628 | web | chunk:baseline_phase1_char_safe:retrieval:7fccb3e979ac22116b9faa24,chunk:baseline_phase1_char_safe:retrieval:a6e95f3115916ee457029e9e
golden_v2_candidate_baf6463d694da3712ecff205 | transcript | chunk:baseline_phase1_char_safe:retrieval:4d037db7c9fdd2a00e45efe1
golden_v2_candidate_bb31f2e8f6ff2edf40e5ebca | transcript | chunk:baseline_phase1_char_safe:retrieval:8c3376a58ac697564fdf46e6
golden_v2_candidate_bc12e2cdfa4e553ca64db9b8 | book | chunk:baseline_phase1_char_safe:retrieval:88e14b780e077f51cc6c259f
golden_v2_candidate_bc13f989b842883ad1036863 | transcript | chunk:baseline_phase1_char_safe:retrieval:4c4ab495fa8697bb20d5388e,chunk:baseline_phase1_char_safe:retrieval:58fd04640f7755ee08647f5c
golden_v2_candidate_bc4d390dfb03244f9eb07636 | transcript | chunk:baseline_phase1_char_safe:retrieval:98486b8fb630df9fb59d12ad
golden_v2_candidate_bdd1af89bd6b10c3ce051ba8 | transcript | chunk:baseline_phase1_char_safe:retrieval:591bdefbed8157152c9ba756
golden_v2_candidate_bdfd3587f29c30b4ad7a75ee | transcript | chunk:baseline_phase1_char_safe:retrieval:706cbc73c44b340218c600cc
golden_v2_candidate_be1ba40c2d3dc2fcd030932e | transcript | chunk:baseline_phase1_char_safe:retrieval:995ccfc04139d4eb44e32586
golden_v2_candidate_be605d8d96d8fe45504782e1 | transcript | chunk:baseline_phase1_char_safe:retrieval:0f705e63384d758a9989ad23,chunk:baseline_phase1_char_safe:retrieval:a3b22ab72fef1173d37c0fdc
golden_v2_candidate_be95c1997763aadca927c963 | web | chunk:baseline_phase1_char_safe:retrieval:24d06afcc09831d489320126
golden_v2_candidate_bea3982f704ccd3d81a736b8 | book | chunk:baseline_phase1_char_safe:retrieval:5390b92d1e2030ae3d532b12
golden_v2_candidate_bf8e90116abf07f4446a9029 | transcript | chunk:baseline_phase1_char_safe:retrieval:0a9679d9f8f2313e31a03af7,chunk:baseline_phase1_char_safe:retrieval:3195a5cedf8a7762a0febd72
golden_v2_candidate_c04f348ef10c885d7c6c5e09 | transcript | chunk:baseline_phase1_char_safe:retrieval:067fcd152ad3b6ce022d8dc1,chunk:baseline_phase1_char_safe:retrieval:355c2c23bcc8b70dcf4feff7
golden_v2_candidate_c170d9efeca35d93e1c1a8b3 | transcript | chunk:baseline_phase1_char_safe:retrieval:148b619834a2665ff59c7185,chunk:baseline_phase1_char_safe:retrieval:477649e16eafd214a62e1faf
golden_v2_candidate_c1957cba642c6e80a3ba5b14 | transcript | chunk:baseline_phase1_char_safe:retrieval:3f2dabf13ccb34b83d473dc0,chunk:baseline_phase1_char_safe:retrieval:42f42f5e5a053fc42d487dd4
golden_v2_candidate_c24e508673dd768b0e24bacb | transcript | chunk:baseline_phase1_char_safe:retrieval:1b4522505798c31e63b919a2,chunk:baseline_phase1_char_safe:retrieval:6377985499d75722153c4192
golden_v2_candidate_c31b311ad9c1a558d9be4231 | transcript | chunk:baseline_phase1_char_safe:retrieval:8e1d85833d395b050bbdd80f
golden_v2_candidate_c3fe9b34e77f685ff794ccad | transcript | chunk:baseline_phase1_char_safe:retrieval:698d1b2ea2e5d0278d3264b0,chunk:baseline_phase1_char_safe:retrieval:da23058d6c299aeb773d1bb8
golden_v2_candidate_c699a7699026358d8cd8e07a | web | chunk:baseline_phase1_char_safe:retrieval:a1fb872be5203e4d02679ff0
golden_v2_candidate_c6a0dbf4225030230b4c3ea5 | transcript | chunk:baseline_phase1_char_safe:retrieval:1af10e42fec6c110d48b248b,chunk:baseline_phase1_char_safe:retrieval:317a6ad696f19633bf401ec1
golden_v2_candidate_c6eac4eb005d6f4edafdfb79 | transcript | chunk:baseline_phase1_char_safe:retrieval:59691d906070ef0ffc2a79f2,chunk:baseline_phase1_char_safe:retrieval:c0270a5ab0a963ce0afdbc8e
golden_v2_candidate_c72200f3d8e6e7c1ec140f16 | transcript | chunk:baseline_phase1_char_safe:retrieval:19c47d2c868cc19a4aaf7038,chunk:baseline_phase1_char_safe:retrieval:724e4b2614b5bb91cd3e7436
golden_v2_candidate_c7da9bdba2766797020a547d | transcript | chunk:baseline_phase1_char_safe:retrieval:0113e95346eb410548408a14,chunk:baseline_phase1_char_safe:retrieval:786620b6916dd74c18f5e95b
golden_v2_candidate_c7e66dfc7d6de2ac4b29129d | transcript | chunk:baseline_phase1_char_safe:retrieval:643692ed3eb878e6bd8a7b17,chunk:baseline_phase1_char_safe:retrieval:9b81bc62861d8eeceb177878
golden_v2_candidate_c800370015d8283d074a0c2b | web | chunk:baseline_phase1_char_safe:retrieval:bf279278b3e23f4be378543a
golden_v2_candidate_c81ccffa008701cb4f3e9ad6 | transcript | chunk:baseline_phase1_char_safe:retrieval:643692ed3eb878e6bd8a7b17,chunk:baseline_phase1_char_safe:retrieval:9b81bc62861d8eeceb177878
golden_v2_candidate_c8425d6f299ef54b9f1b5187 | transcript | chunk:baseline_phase1_char_safe:retrieval:0a7c2b050f73c97fb1f43872
golden_v2_candidate_c85e400adf050170a62d7b9b | book | chunk:baseline_phase1_char_safe:retrieval:fce10ab31ec9347d6afbc4e8
golden_v2_candidate_c860fd7fe8839f6544041d69 | transcript | chunk:baseline_phase1_char_safe:retrieval:094d6dc4451ca84f2a071d26,chunk:baseline_phase1_char_safe:retrieval:16afe7d09bd31e7322e6ff26
golden_v2_candidate_c951ee4795f0e2aeaf38ae27 | book | chunk:baseline_phase1_char_safe:retrieval:382f3b3968a920c32e53d1ec
golden_v2_candidate_c95227768b7e2ba8e43540d8 | transcript | chunk:baseline_phase1_char_safe:retrieval:efa68bde3d09c2e1e821286d
golden_v2_candidate_c959cedac160c078a9fbce3e | transcript | chunk:baseline_phase1_char_safe:retrieval:13c6124662637f4f628b7224,chunk:baseline_phase1_char_safe:retrieval:3509830a76c7b244998fc42b,chunk:baseline_phase1_char_safe:retrieval:f902c4a19af2732472b75a68
golden_v2_candidate_c995723bbddd8e2fccd96f9d | transcript | chunk:baseline_phase1_char_safe:retrieval:8b8d2573745c11907fb9a5ab
golden_v2_candidate_caa3be4d57b3af412f7e89e4 | transcript | chunk:baseline_phase1_char_safe:retrieval:f2a1c93ba953e1958d08cba5
golden_v2_candidate_cae3a5e432572030c23b76eb | web | chunk:baseline_phase1_char_safe:retrieval:16417b93c838bfcf93034496,chunk:baseline_phase1_char_safe:retrieval:abd4d6c81fede3f7658efb16,chunk:baseline_phase1_char_safe:retrieval:aef3ce1ffcd1a0f180b2efd7
golden_v2_candidate_cb03da2edf78e67f41a8e56e | transcript | chunk:baseline_phase1_char_safe:retrieval:0346a9e18bd57f7edc825afc,chunk:baseline_phase1_char_safe:retrieval:2d57b6135e3c368523904293
golden_v2_candidate_cba3825038563e318a1bf6fe | transcript | chunk:baseline_phase1_char_safe:retrieval:98c0f420d1634048b81684bd,chunk:baseline_phase1_char_safe:retrieval:e0c514760f8b302ef426bfbb
golden_v2_candidate_ccb45c17689f768030abadaa | transcript | chunk:baseline_phase1_char_safe:retrieval:6cf91c0b0b4310320443b9b2,chunk:baseline_phase1_char_safe:retrieval:a3b1f9832e1ff3a2f1796747,chunk:baseline_phase1_char_safe:retrieval:c446746e05559d5d27d7c12f
golden_v2_candidate_ce4d27f1c35ff203f16e7ccf | transcript | chunk:baseline_phase1_char_safe:retrieval:7fc23b9f3fad611667ff249b,chunk:baseline_phase1_char_safe:retrieval:c75e38421e028656ff47e248
golden_v2_candidate_ce98d8c47369c0bb54f58825 | transcript | chunk:baseline_phase1_char_safe:retrieval:06f8f224bcf39bf25073929e,chunk:baseline_phase1_char_safe:retrieval:df522de54acc7296aa8a041d
golden_v2_candidate_cf1c39bc6e9cfcc387bf5be2 | transcript | chunk:baseline_phase1_char_safe:retrieval:31819b340f70424e5ee47fae,chunk:baseline_phase1_char_safe:retrieval:be94b9e8454744993c5cf628
golden_v2_candidate_cfe37709e47eda53d037b61d | transcript | chunk:baseline_phase1_char_safe:retrieval:28085cf731a0382a32171387,chunk:baseline_phase1_char_safe:retrieval:90bb8e724441e4445acef3ec
golden_v2_candidate_d01cf37a61e66a9067e6f691 | transcript | chunk:baseline_phase1_char_safe:retrieval:33543ae7306eb03b24c6c19e,chunk:baseline_phase1_char_safe:retrieval:dc8bd18acfdd3b63e19ef327
golden_v2_candidate_d020b1683c8075a2a9f07c98 | transcript | chunk:baseline_phase1_char_safe:retrieval:839215f6583b12ba1245849d,chunk:baseline_phase1_char_safe:retrieval:ac1f0e6c899ff88a3767039f
golden_v2_candidate_d0d61edfcc6ddfaff9859a4e | transcript | chunk:baseline_phase1_char_safe:retrieval:c1e46e2e1749b9b5cb5663fb,chunk:baseline_phase1_char_safe:retrieval:d60366d68372d60c88a40620
golden_v2_candidate_d1669ec65666f34ad3219838 | transcript | chunk:baseline_phase1_char_safe:retrieval:8133297406f4a83934797d4d,chunk:baseline_phase1_char_safe:retrieval:b3e5bb488ede51eb07484fb9
golden_v2_candidate_d219e97cfb4852e4bcaba3e5 | transcript | chunk:baseline_phase1_char_safe:retrieval:21c3cfb0e4f41f6e76e64643,chunk:baseline_phase1_char_safe:retrieval:6049cfe6bfefa2773a7f59bd
golden_v2_candidate_d2f6d6d6cdba820643d9efd0 | book | chunk:baseline_phase1_char_safe:retrieval:be0bac7a20919fe4c25a6716,chunk:baseline_phase1_char_safe:retrieval:f57d7548784caee49971f6e1
golden_v2_candidate_d40512b33e4bdcd47881725f | transcript | chunk:baseline_phase1_char_safe:retrieval:8b799819c9f82ea210ca64a2,chunk:baseline_phase1_char_safe:retrieval:d7ec370eb2eb07cdb7a71f51
golden_v2_candidate_d5529e59506e061eb05febf5 | transcript | chunk:baseline_phase1_char_safe:retrieval:5442a056ca130e1766aa2371,chunk:baseline_phase1_char_safe:retrieval:5be67a090f577422e47a8f92
golden_v2_candidate_d56995099b3f97d894097de9 | transcript | chunk:baseline_phase1_char_safe:retrieval:31819b340f70424e5ee47fae,chunk:baseline_phase1_char_safe:retrieval:be94b9e8454744993c5cf628
golden_v2_candidate_d578ae87a18846c95ccec109 | transcript | chunk:baseline_phase1_char_safe:retrieval:0a9466cec336b6108ec140d2,chunk:baseline_phase1_char_safe:retrieval:c3d7d0cdcfbc5148b1de1519,chunk:baseline_phase1_char_safe:retrieval:e87830b58f9f9ca85ecb91f1,chunk:baseline_phase1_char_safe:retrieval:ea5771fe60483eb98c353729
golden_v2_candidate_d5a6b5bc7241d036059380ef | book | chunk:baseline_phase1_char_safe:retrieval:ac8f00838e831bdc2b636f7a,chunk:baseline_phase1_char_safe:retrieval:eb69b575378f54da073e084e
golden_v2_candidate_d5c368626d645c162b2c05f2 | transcript | chunk:baseline_phase1_char_safe:retrieval:770178cc3f0a1bee514898cc,chunk:baseline_phase1_char_safe:retrieval:fa0920e1c562b19fc09de141
golden_v2_candidate_d63ade202d36693d7be4833e | transcript | chunk:baseline_phase1_char_safe:retrieval:10fa51d4d13d644849565d54,chunk:baseline_phase1_char_safe:retrieval:9cbec2eb373eeca39778c06d
golden_v2_candidate_d6510c295dc71acf9836c464 | web | chunk:baseline_phase1_char_safe:retrieval:820965f3e1e0a81210dc7a65,chunk:baseline_phase1_char_safe:retrieval:e8c8bb2b492c61943853011b
golden_v2_candidate_d6567f3fadd507e7070038d9 | transcript | chunk:baseline_phase1_char_safe:retrieval:248d01c69e68aaa5d5f4b2f7
golden_v2_candidate_d65c983eb335ed38871bbd11 | transcript | chunk:baseline_phase1_char_safe:retrieval:37b8108f44a5c39633d9567c,chunk:baseline_phase1_char_safe:retrieval:e65a66aaeaf935b1fe1fa601
golden_v2_candidate_d69a3e6993b246ab46268ef1 | transcript | chunk:baseline_phase1_char_safe:retrieval:bff5d18bc2e5ee3b7c6f3ca1,chunk:baseline_phase1_char_safe:retrieval:d6ca5ffeb65c01057fde4c0d
golden_v2_candidate_d73ff5d11813d30428896b79 | transcript | chunk:baseline_phase1_char_safe:retrieval:85c8df979a525fa55f371bea
golden_v2_candidate_d79e191cb5d1f93fc02970a8 | transcript | chunk:baseline_phase1_char_safe:retrieval:146e11c15689b065e79c3da8
golden_v2_candidate_d7c03816fb86c0127cffa935 | web | chunk:baseline_phase1_char_safe:retrieval:53fea943d97fab9794df4b53,chunk:baseline_phase1_char_safe:retrieval:ad81701281305988b61b34f3
golden_v2_candidate_d7c4db39732e14e06a15aabf | transcript | chunk:baseline_phase1_char_safe:retrieval:8cb1a876ecdae866158e9dfa,chunk:baseline_phase1_char_safe:retrieval:9e3b3712f07a8ed7b3c042be
golden_v2_candidate_d836245be67e0df58df26159 | transcript | chunk:baseline_phase1_char_safe:retrieval:6aed256fcde8e629ae1c9ec4,chunk:baseline_phase1_char_safe:retrieval:8deb4bac7c2269738d4846ca
golden_v2_candidate_d874df6098e9dd7681f0db1c | web | chunk:baseline_phase1_char_safe:retrieval:07a483edcdaefc9d5ec4eab9,chunk:baseline_phase1_char_safe:retrieval:1553c0fdf2acd8cd61136920,chunk:baseline_phase1_char_safe:retrieval:46d33d22bae1c36fa592317b
golden_v2_candidate_d9239c740049f57c4e13de3e | book | chunk:baseline_phase1_char_safe:retrieval:5340159f1818833d04908ebd
golden_v2_candidate_d9baff0bcb7f5aad4e4ad457 | transcript | chunk:baseline_phase1_char_safe:retrieval:2ef0ed10c7a92d1b3e8a14a2,chunk:baseline_phase1_char_safe:retrieval:3a86a446c81c06422b20c5d7,chunk:baseline_phase1_char_safe:retrieval:448975862eea6a50771c62c4
golden_v2_candidate_da6314e986a1329530dd38bf | transcript | chunk:baseline_phase1_char_safe:retrieval:2bd5c851d33c6488973e6d9d
golden_v2_candidate_da8f00c46ba7fc95361e96fe | book | chunk:baseline_phase1_char_safe:retrieval:25cd93adc17b512ce6e7a61c
golden_v2_candidate_dae163bb9c064df98bc6c818 | transcript | chunk:baseline_phase1_char_safe:retrieval:1c22d1a3aaa9cbd604c739ee,chunk:baseline_phase1_char_safe:retrieval:c96e14f2a1602468718692a6
golden_v2_candidate_daf92983879c62b8d61c7d8e | transcript | chunk:baseline_phase1_char_safe:retrieval:180fe460189542819e889e9f,chunk:baseline_phase1_char_safe:retrieval:1812f5512d9b024827e8149c,chunk:baseline_phase1_char_safe:retrieval:c0e1b9fbad8056a2ee49ec4e
golden_v2_candidate_dafa1ef0305f4d13ad964bbf | transcript | chunk:baseline_phase1_char_safe:retrieval:05c663cdce7cf39cd87c932f,chunk:baseline_phase1_char_safe:retrieval:e4ae9c9b1901a69dc1f24565
golden_v2_candidate_dbea9a66e69aca17e4417056 | transcript | chunk:baseline_phase1_char_safe:retrieval:0387b508b575e816e5a9ebdb
golden_v2_candidate_dbf99c10217456e112da5be0 | transcript | chunk:baseline_phase1_char_safe:retrieval:240513f625e852310742e755,chunk:baseline_phase1_char_safe:retrieval:afccc88099aadc0111c04154
golden_v2_candidate_dc3ee778b40c5a66a89e1113 | transcript | chunk:baseline_phase1_char_safe:retrieval:1dc53737b4b761aa394e4cc5,chunk:baseline_phase1_char_safe:retrieval:ee0567f7af0aa294c9138426
golden_v2_candidate_dc51da340d08ffed9179a2d9 | book | chunk:baseline_phase1_char_safe:retrieval:e9534c79efd2ef8c27b19161,chunk:baseline_phase1_char_safe:retrieval:ef367a616b7795aa42b44306
golden_v2_candidate_ddf292a6b01ec9ae935050c1 | transcript | chunk:baseline_phase1_char_safe:retrieval:2b0f78ca6409dd64711da831,chunk:baseline_phase1_char_safe:retrieval:3574283beaf8d7347ac81f75
golden_v2_candidate_de1189aad5271cbbbe2e55ed | transcript | chunk:baseline_phase1_char_safe:retrieval:98486b8fb630df9fb59d12ad
golden_v2_candidate_de1359e551f08dc705a12fbd | book | chunk:baseline_phase1_char_safe:retrieval:60195ea00875c3652aee8083,chunk:baseline_phase1_char_safe:retrieval:df95bdc16f66d057b429c409
golden_v2_candidate_de58370aafd9d44ed6c23f20 | transcript | chunk:baseline_phase1_char_safe:retrieval:1c22d1a3aaa9cbd604c739ee
golden_v2_candidate_defcf711442974296a4df075 | transcript | chunk:baseline_phase1_char_safe:retrieval:b8f80bdb83c98aa6e32c28d5,chunk:baseline_phase1_char_safe:retrieval:f24b691b7e6d94749c03cf7b
golden_v2_candidate_df4a4ee2fb35dc4721152634 | web | chunk:baseline_phase1_char_safe:retrieval:0e8b39522d32bd7c57efd588,chunk:baseline_phase1_char_safe:retrieval:87002f8361acd81229907f37
golden_v2_candidate_e16c39356a8a4b39c4ad492a | transcript | chunk:baseline_phase1_char_safe:retrieval:10a5bdef38622d7c7a3f370b,chunk:baseline_phase1_char_safe:retrieval:d955f69edda58d31a09a1db2
golden_v2_candidate_e1724434e22eaf71d620e835 | transcript | chunk:baseline_phase1_char_safe:retrieval:3feb405bab53bb4896ee5874,chunk:baseline_phase1_char_safe:retrieval:df488a9fd702928a64e5b092
golden_v2_candidate_e1cd6ca2f6130d8bc45d14a7 | transcript | chunk:baseline_phase1_char_safe:retrieval:93827105531d91edc4051dc5,chunk:baseline_phase1_char_safe:retrieval:ff4c6ebce3c21d140cc408fa
golden_v2_candidate_e202f6d01d45a731234bbc19 | web | chunk:baseline_phase1_char_safe:retrieval:bf279278b3e23f4be378543a
golden_v2_candidate_e20312766f91aec0fbf88467 | transcript | chunk:baseline_phase1_char_safe:retrieval:2092a2999cd59a7247655e27
golden_v2_candidate_e20d2c447ecc42a880c8a76e | transcript | chunk:baseline_phase1_char_safe:retrieval:2c40c84f8645c42635c6b7e1,chunk:baseline_phase1_char_safe:retrieval:8aeb953f27c92b5b481ad5af
golden_v2_candidate_e2264ed6bf7a6228cc351d8d | transcript | chunk:baseline_phase1_char_safe:retrieval:24064e5eed64ac15500a5f9c,chunk:baseline_phase1_char_safe:retrieval:b4883b5edf68402cf75ea77a
golden_v2_candidate_e230b85a67df1a8c36b04af1 | transcript | chunk:baseline_phase1_char_safe:retrieval:da098dc0ffc64319ea46537f,chunk:baseline_phase1_char_safe:retrieval:f80f5b00a88fe3f9113f9a7f
golden_v2_candidate_e23894f4dc5ff93f01284fd2 | transcript | chunk:baseline_phase1_char_safe:retrieval:4ccdb928b55981ceec60c8e8
golden_v2_candidate_e24aad8e032c8083b7c5b871 | transcript | chunk:baseline_phase1_char_safe:retrieval:2f453c63339be5beef38a65d,chunk:baseline_phase1_char_safe:retrieval:8cc9ac58404b0b209ec5e8cb
golden_v2_candidate_e2fc12fabc99f5b59c9f3309 | transcript | chunk:baseline_phase1_char_safe:retrieval:da098dc0ffc64319ea46537f,chunk:baseline_phase1_char_safe:retrieval:f80f5b00a88fe3f9113f9a7f
golden_v2_candidate_e3ea8ba5ecbac7b098fcbc30 | transcript | chunk:baseline_phase1_char_safe:retrieval:46cf25d58425685439b24f48,chunk:baseline_phase1_char_safe:retrieval:f5533815d7015e05ff56a25a
golden_v2_candidate_e44117f4bc1a2f17dec7ae84 | book | chunk:baseline_phase1_char_safe:retrieval:a323e968981b66598e494d1d
golden_v2_candidate_e4adac38575dcf9cb87f7ccf | transcript | chunk:baseline_phase1_char_safe:retrieval:0b8c36b77901a32dc3bc2eed,chunk:baseline_phase1_char_safe:retrieval:724e4b2614b5bb91cd3e7436
golden_v2_candidate_e509f06ae25e487117f9e8c2 | transcript | chunk:baseline_phase1_char_safe:retrieval:be64c4fa6ab044c7491c111a
golden_v2_candidate_e55539e9243d153c3c563043 | transcript | chunk:baseline_phase1_char_safe:retrieval:e85a8fc7bc29e82a16479129
golden_v2_candidate_e5ac6d18cc453af032c41810 | transcript | chunk:baseline_phase1_char_safe:retrieval:4bc354a7aa8c8b2a03a1a63a,chunk:baseline_phase1_char_safe:retrieval:bc0a65588f517b431d77b876
golden_v2_candidate_e6070204974f740033d55b90 | transcript | chunk:baseline_phase1_char_safe:retrieval:37d9b96d00c03cc06deba1f3,chunk:baseline_phase1_char_safe:retrieval:a22c8df3f342d2d2f5aba2e3
golden_v2_candidate_e65e51ccd577f8f4691288ab | web | chunk:baseline_phase1_char_safe:retrieval:3b0a41b78cd040c330671bb6,chunk:baseline_phase1_char_safe:retrieval:a31368bb4e14cda0122a42b8,chunk:baseline_phase1_char_safe:retrieval:b18054d2ca6f258e1f292aa4
golden_v2_candidate_e7eb8cf31a27a9fb5da11504 | transcript | chunk:baseline_phase1_char_safe:retrieval:21c3cfb0e4f41f6e76e64643,chunk:baseline_phase1_char_safe:retrieval:6049cfe6bfefa2773a7f59bd
golden_v2_candidate_e8540247d67db69f1e296f51 | transcript | chunk:baseline_phase1_char_safe:retrieval:ff4e51aeecab01d08ab789bc
golden_v2_candidate_e868d3c81281474e8a4ab018 | transcript | chunk:baseline_phase1_char_safe:retrieval:0458f7fdbd8d8c934a5d60d3,chunk:baseline_phase1_char_safe:retrieval:91da43024b999b354b46c8b3,chunk:baseline_phase1_char_safe:retrieval:f32ce26723b38dedd9bbfabc
golden_v2_candidate_ea24b560782b6b884e52a4bf | transcript | chunk:baseline_phase1_char_safe:retrieval:93ee255e69e6b46b4cb64062
golden_v2_candidate_eb558330bd3cbadaceacccc6 | transcript | chunk:baseline_phase1_char_safe:retrieval:a370e4817c3eb2056dc61b99
golden_v2_candidate_ebcdd3f23dcccb016c083cd4 | transcript | chunk:baseline_phase1_char_safe:retrieval:3aa8ec4778bcfa8bc6e6c916
golden_v2_candidate_ebf061129a6a1f5b69f2d39c | book | chunk:baseline_phase1_char_safe:retrieval:5340159f1818833d04908ebd
golden_v2_candidate_ec24486f13af89b79d942970 | web | chunk:baseline_phase1_char_safe:retrieval:38d5210456e53815f990b3eb,chunk:baseline_phase1_char_safe:retrieval:8b147cf6bd296197529bc591,chunk:baseline_phase1_char_safe:retrieval:fcb6de80433c8fec4597d3ec
golden_v2_candidate_ec493b7ef908fe4e18612c9b | transcript | chunk:baseline_phase1_char_safe:retrieval:2cb9a463e4fb66963fc782f4
golden_v2_candidate_ec8b663fd4c08ad2bca7edac | transcript | chunk:baseline_phase1_char_safe:retrieval:9c02869d5c6e733d6105427e,chunk:baseline_phase1_char_safe:retrieval:ed189d075429440288350a24
golden_v2_candidate_ec964dc76e120941058f6ec7 | transcript | chunk:baseline_phase1_char_safe:retrieval:839215f6583b12ba1245849d,chunk:baseline_phase1_char_safe:retrieval:ac1f0e6c899ff88a3767039f
golden_v2_candidate_ecb048adfa92094eee10eafb | transcript | chunk:baseline_phase1_char_safe:retrieval:9422983e051dc8fb55c7895e
golden_v2_candidate_ecb2db77fd97d122b7b901e2 | transcript | chunk:baseline_phase1_char_safe:retrieval:8038d66096261bf5199cf912,chunk:baseline_phase1_char_safe:retrieval:b2a9f3422c4a8d2808505bf9
golden_v2_candidate_ece206873dc9abc0c4dc42de | web | chunk:baseline_phase1_char_safe:retrieval:5115ea68363a88223a7b63f4,chunk:baseline_phase1_char_safe:retrieval:d23e2b96ef3d6265a6992d4c
golden_v2_candidate_ed27ddd21ed4c6d82d9fd8aa | web | chunk:baseline_phase1_char_safe:retrieval:0715e18769d0fe4446c84243,chunk:baseline_phase1_char_safe:retrieval:5777ead31bc6184a04753e0a,chunk:baseline_phase1_char_safe:retrieval:6e10d96521405ce45d534a27
golden_v2_candidate_edebea6777558ab4d4f32e2a | transcript | chunk:baseline_phase1_char_safe:retrieval:25fcb1f9da134091eb74750b
golden_v2_candidate_ee1318cef4afd770f7f05a18 | transcript | chunk:baseline_phase1_char_safe:retrieval:aa37d2d5a5efbf530d3a18ee,chunk:baseline_phase1_char_safe:retrieval:fa3f4be46018165de0797498
golden_v2_candidate_ee304f0ab771a25d42ae30c7 | transcript | chunk:baseline_phase1_char_safe:retrieval:160197767d9f9ef70494c5cd,chunk:baseline_phase1_char_safe:retrieval:bd123f42cf8bc714ca160a86
golden_v2_candidate_ee7c239a4fc654c58a6dbd59 | transcript | chunk:baseline_phase1_char_safe:retrieval:d7885a00638a1d5342afe611
golden_v2_candidate_ee84f5dc32ead4a9636ca4cf | book | chunk:baseline_phase1_char_safe:retrieval:a5240d1f6e6ba2af6bae8a62
golden_v2_candidate_ef0c2e46555bcadeed3f9a9e | web | chunk:baseline_phase1_char_safe:retrieval:8c9ecd4821ca45bfb0ccc4c1,chunk:baseline_phase1_char_safe:retrieval:a94295423a4b77376b450db6
golden_v2_candidate_f077826f6371eaa20311ac4e | transcript | chunk:baseline_phase1_char_safe:retrieval:6278cd9a21f3a659d1cde7e4,chunk:baseline_phase1_char_safe:retrieval:d8096019db59f5a0a83713ef
golden_v2_candidate_f0e885693e07505404196a6f | transcript | chunk:baseline_phase1_char_safe:retrieval:1f3cf6e9cc213012481c6fb1,chunk:baseline_phase1_char_safe:retrieval:4b9aa0c0557847c5ed558be8,chunk:baseline_phase1_char_safe:retrieval:9c68a42ce25648a660aec7e1
golden_v2_candidate_f18c4305dae0408d69ee3734 | book | chunk:baseline_phase1_char_safe:retrieval:e55ff6318dcd54df224957fe
golden_v2_candidate_f1b40d6b705d1193f3048bb2 | transcript | chunk:baseline_phase1_char_safe:retrieval:04215d3f49d6836f8284702f,chunk:baseline_phase1_char_safe:retrieval:195a1de654368448a80188fb,chunk:baseline_phase1_char_safe:retrieval:19e8202e5e91dd5db69e2784
golden_v2_candidate_f1c286756966f1ded0375e1f | book | chunk:baseline_phase1_char_safe:retrieval:bf759a80e432726fa3e3037f
golden_v2_candidate_f25c97c5ede29181653e194f | transcript | chunk:baseline_phase1_char_safe:retrieval:1af10e42fec6c110d48b248b,chunk:baseline_phase1_char_safe:retrieval:317a6ad696f19633bf401ec1
golden_v2_candidate_f2edbef908fe222ab6d3067e | transcript | chunk:baseline_phase1_char_safe:retrieval:fb05f5ecd189631e5979280a
golden_v2_candidate_f342babf3e3b5bfd30b4e661 | transcript | chunk:baseline_phase1_char_safe:retrieval:13740205a15b8e61f551d2ff,chunk:baseline_phase1_char_safe:retrieval:202ba84c1209d77adfc40342
golden_v2_candidate_f3a4a9d4da50e67b20af9746 | transcript | chunk:baseline_phase1_char_safe:retrieval:2c71637e70cd314d5f6def4f
golden_v2_candidate_f450f93aa207fdbf8b99009d | transcript | chunk:baseline_phase1_char_safe:retrieval:086e3b55450c88a3cc2350a5,chunk:baseline_phase1_char_safe:retrieval:1ddd9d4aecdd19b40dfa1a21
golden_v2_candidate_f4b4ff5ddef02c7b12c149fd | transcript | chunk:baseline_phase1_char_safe:retrieval:51ec9976a0d033e337c348b4,chunk:baseline_phase1_char_safe:retrieval:64cd38b4edfd7737dedb7a57,chunk:baseline_phase1_char_safe:retrieval:6a079bee030c2f820d3c6725
golden_v2_candidate_f5404b4e64d2d86abea98a02 | transcript | chunk:baseline_phase1_char_safe:retrieval:3f2fd8687f6693e04e87d955,chunk:baseline_phase1_char_safe:retrieval:b377ef38791115f7de7903a2
golden_v2_candidate_f62c10a0d125700265c69e0c | book | chunk:baseline_phase1_char_safe:retrieval:a4fc3424f0d2115888599bf7
golden_v2_candidate_f63e9bfdaecde4dd3b8a964b | web | chunk:baseline_phase1_char_safe:retrieval:2f8ca5545842ee6c8458ce15,chunk:baseline_phase1_char_safe:retrieval:a60480343566b61b6bb106c1,chunk:baseline_phase1_char_safe:retrieval:ef9c0984c059e7fe45f6a12f,chunk:baseline_phase1_char_safe:retrieval:f16df6e7f37e3bc5f5b20eb1
golden_v2_candidate_f64e6e55298f5039fe5e092d | transcript | chunk:baseline_phase1_char_safe:retrieval:98c0f420d1634048b81684bd,chunk:baseline_phase1_char_safe:retrieval:e0c514760f8b302ef426bfbb
golden_v2_candidate_f754b5dbb4d6f8ebaed9010c | transcript | chunk:baseline_phase1_char_safe:retrieval:a59614d4b8278c0759d2d4f7,chunk:baseline_phase1_char_safe:retrieval:c64b40f853c142fef3b2b7a2,chunk:baseline_phase1_char_safe:retrieval:c7ffb432ed43a259c3d4938b
golden_v2_candidate_f7e9bc7265dbe1d42d47a8bf | web | chunk:baseline_phase1_char_safe:retrieval:749b56e75922341a31fa5f3f,chunk:baseline_phase1_char_safe:retrieval:ba0640876d3b75694ddcf644
golden_v2_candidate_f7f6f878cb4f4f10a29ccc32 | web | chunk:baseline_phase1_char_safe:retrieval:8dd8e6dfae4bc5d809c092dd,chunk:baseline_phase1_char_safe:retrieval:ac3e7521b1d4a48af2b13add
golden_v2_candidate_f8a7086adbf106fd3b212e4a | transcript | chunk:baseline_phase1_char_safe:retrieval:08b0017a76390ad79e3eb667,chunk:baseline_phase1_char_safe:retrieval:21242273491249433fa03760,chunk:baseline_phase1_char_safe:retrieval:ba270996d1ceb8ba05a0b370
golden_v2_candidate_f9a1f5db69cc6c51a6fa042b | transcript | chunk:baseline_phase1_char_safe:retrieval:b2f8c0b8d181968ff612e0fd,chunk:baseline_phase1_char_safe:retrieval:f24b691b7e6d94749c03cf7b
golden_v2_candidate_f9abe25d4889089a48b9245a | transcript | chunk:baseline_phase1_char_safe:retrieval:5984d8c66816b8fbd7a48a32,chunk:baseline_phase1_char_safe:retrieval:dc7b4fcf9fef00d0c20538e5,chunk:baseline_phase1_char_safe:retrieval:e03ef83dbe33771a5d7b3bb5
golden_v2_candidate_f9b23949e7f7d8c800fb02fb | transcript | chunk:baseline_phase1_char_safe:retrieval:c06c7394a0f48ff969ce8b3f,chunk:baseline_phase1_char_safe:retrieval:c3d7d0cdcfbc5148b1de1519
golden_v2_candidate_f9e265f3df7228d04ac8cb9f | transcript | chunk:baseline_phase1_char_safe:retrieval:be2ce8fde9a0d5a51873b580,chunk:baseline_phase1_char_safe:retrieval:c0d9a220607ac9f4a31a6740
golden_v2_candidate_fa057f5b7d1f5e7913541b21 | book | chunk:baseline_phase1_char_safe:retrieval:da566284230c6917ba6e24ba
golden_v2_candidate_fa23a3fc172e77ae04e76664 | transcript | chunk:baseline_phase1_char_safe:retrieval:332843b24ab4f1d854a828ea,chunk:baseline_phase1_char_safe:retrieval:6fe0a4dc7d930d1834de9e87
golden_v2_candidate_fa86dfa08cd9816af0340dd0 | transcript | chunk:baseline_phase1_char_safe:retrieval:2ecba9dbb9f20a6cc3ecffc4,chunk:baseline_phase1_char_safe:retrieval:d55cc7b64475c7b49460d060
golden_v2_candidate_fb24e7dbb6a736cae864fb5e | transcript | chunk:baseline_phase1_char_safe:retrieval:3a86a446c81c06422b20c5d7
golden_v2_candidate_fb251cfc1c5249eef219e44f | book | chunk:baseline_phase1_char_safe:retrieval:87419c9393bd5fe0a54c2c59
golden_v2_candidate_fb2db21ab34f289bee2a7d05 | web | chunk:baseline_phase1_char_safe:retrieval:08fc73dc10612a38a6ad81f9
golden_v2_candidate_fc15c78661d2c13bae1f3bd1 | transcript | chunk:baseline_phase1_char_safe:retrieval:8133297406f4a83934797d4d,chunk:baseline_phase1_char_safe:retrieval:b3e5bb488ede51eb07484fb9
golden_v2_candidate_fc2ab79fd1c43d66dc0b04d1 | transcript | chunk:baseline_phase1_char_safe:retrieval:fa3c072bfc5a18995263ddd3,chunk:baseline_phase1_char_safe:retrieval:fc4d5ddc334e09d700a72798
golden_v2_candidate_fc40f939350ed87dbdf03e55 | transcript | chunk:baseline_phase1_char_safe:retrieval:1af10e42fec6c110d48b248b,chunk:baseline_phase1_char_safe:retrieval:317a6ad696f19633bf401ec1
golden_v2_candidate_fce745065f4eaf659b5eac88 | transcript | chunk:baseline_phase1_char_safe:retrieval:987c3fc1e032af9d6ea03587
golden_v2_candidate_fe0ba4a5da7629a0f0e8c39a | transcript | chunk:baseline_phase1_char_safe:retrieval:0e66a48bcc5a687d64a06949,chunk:baseline_phase1_char_safe:retrieval:78847f2ccd532dc9bd253735
golden_v2_candidate_fe168bcce1c5706f2861a479 | transcript | chunk:baseline_phase1_char_safe:retrieval:ea2a527ccefa578e341c8da8
golden_v2_candidate_fe52d665114aad34d4301f43 | transcript | chunk:baseline_phase1_char_safe:retrieval:892364b72cfeea4e765aaa60,chunk:baseline_phase1_char_safe:retrieval:b32a44881254d3ddfea189b8
golden_v2_candidate_fee1bb68dab0b7bfdd20b560 | web | chunk:baseline_phase1_char_safe:retrieval:250669c6a835d4261afaba3e
golden_v2_candidate_feff1795b9dbb8cf03ebade0 | web | chunk:baseline_phase1_char_safe:retrieval:53fea943d97fab9794df4b53,chunk:baseline_phase1_char_safe:retrieval:ad81701281305988b61b34f3
golden_v2_candidate_ff22de7cfd1b6337da19d6c0 | transcript | chunk:baseline_phase1_char_safe:retrieval:081651bb9126de46ebc8da29,chunk:baseline_phase1_char_safe:retrieval:72f3cacf0647030a91fe4387,chunk:baseline_phase1_char_safe:retrieval:cef6608ae2b46e5753d8df8c
</pre></details>
<h3>۱۱. جمع‌بندی وضعیت رسمی</h3>
<p><strong>DEMO-02:</strong> HYBRID10_DEVELOPMENT_OFFLINE_COMPLETE (۲٬۶۶۴ ردیف، کیفیت آرشیوی معتبر)<br><strong>DEMO-03:</strong> HYBRID20_COVERAGE_COMPLETE (۲٬۶۶۴ ردیف، مستقل از ONNX)<br><strong>DEMO-04:</strong> FINAL_TOP10_20_SCORE_RECONSTRUCTION = BLOCKED (منشأ امتیاز + Char منطبق مفقود)<br><strong>تصمیم:</strong> فقط ادامهٔ ممیزی آفلاین نامزد ۲۰ جفت؛ هیچ آزمون خصوصی بدون مجوز و شواهد تکمیلی.</p>
</div>
