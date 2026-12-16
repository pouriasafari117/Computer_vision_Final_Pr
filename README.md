<div dir="rtl" align="right">

# GestureMusic

سیستم سبک کنترل موسیقی با اشارات دست از طریق دوربین لپ‌تاپ، مبتنی بر روش‌های کلاسیک پردازش تصویر کتاب *Introduction to Medical Image Analysis* (Paulsen & Moeslund, 2020).

## ایده
کاربر با چهار علامت ایستا و ساده (یک انگشت به بالا/پایین/راست/چپ) دستورات پخش موسیقی را اجرا می‌کند. فایل اصلی `main.py` است و هر مرحله در فایل جداگانه `stepX_...py` نوشته و در `main.py` ایمپورت می‌شود. برنامه فریم‌های زنده دوربین را پردازش می‌کند، علامت را تشخیص می‌دهد و اکشن مربوطه را از طریق توابع اتصال به اپ موسیقی (که کاربر تعریف می‌کند) انجام می‌دهد. طراحی کامل در [`docs/GESTURE_DESIGN.md`](docs/GESTURE_DESIGN.md) آمده است.

## محدودیت روش‌ها (منطبق بر سورس درس)
همه متدهای بینایی استفاده‌شده باید از کتاب سورس بیایند؛ بنابراین از MediaPipe، Deep Learning و لندمارک دست استفاده نمی‌شود:

| مرحله | روش | بخش سورس |
|---|---|---|
| ورودی و کوچک‌سازی | Resize کل فریم به 160×120 (نسخه رنگی + خاکستری برای دیباگ) | ۱۰.۱.۲، ۸.۲.۲ |
| نرمال‌سازی نور (دیباگ/جایگزین) | Histogram Stretching، Gamma | ۴.۲.۱، ۴.۳.۱ |
| آستانه خاکستری (دیباگ/جایگزین) | Thresholding، Otsu | ۴.۴، ۴.۴.۱ |
| **جداسازی دست (ماسک اصلی)** | Normalized RGB + فاصله Chroma در صفحه `rg` تا نمونه پوست | ۸.۲.۳، ۸.۴، ۸.۴.۱، ۹.۲ |
| حذف نویز | Median / Rank Filter | ۵.۱ |
| مورفولوژی | Closing، Opening، Erosion، Dilation | ۶.۲، ۶.۳.۱، ۶.۳.۲ |
| جداسازی دست | Grass-Fire (BLOB Extraction) + انتخاب جزء دست (نه بزرگ‌ترین جزء) | ۷.۱.۱، ۷.۳ |
| ویژگی‌ها | Area، Bounding Box Ratio، Compactness، Center of Mass، Perimeter، Circularity، برآمدگی‌های جهتی | ۷.۲ |
| طبقه‌بندی | Minimum Distance / Prototype | ۷.۳ |
| تشخیص جهت انگشت | برآمدگی‌های جهتی جزء (بالاترین/پایین‌ترین/چپ‌ترین/راست‌ترین) | ۷.۲ |
| (اختیاری) تایید شکل | Template Matching / NCC | ۵.۲.۱ |

> اتصال به اپ موسیقی (مثلاً ارسال کلیدهای مدیا یا فراخوانی API) متد بینایی نیست و در ماژول/تابع جداگانه‌ای داخل همان فایل قرار می‌گیرد.
> ماسک خاکستری+Otsu پس از تست روی دو فریم برای جداسازی دست **رد شد** (دست به بدن/آستین می‌چسبد) و فقط به‌عنوان نمایش دیباگ نگه داشته شده است؛ جزئیات در [`docs/SEGMENTATION_TEST_RESULTS.md`](docs/SEGMENTATION_TEST_RESULTS.md).

## Pipeline
1. دریافت فریم دوربین، Flip افقی و Resize کل فریم به 160×120 (نگه‌داشتن نسخه رنگی).
2. (دیباگ/جایگزین) Histogram Stretching و Gamma و آستانه Otsu روی خاکستری.
3. جداسازی پوست: Normalized RGB (بخش ۸.۲.۳) و فاصله هر پیکسل تا پروتوتایپ پوست در صفحه `rg` با آستانه `0.075` و بازه شدت `25 تا 210` ← ماسک دودویی دست.
4. Median Blur ← Closing برای پرکردن حفره‌ها ← Opening برای حذف نویز.
5. Grass-Fire برای برچسب‌زدن BLOBها؛ حذف اجزای کوچک؛ **انتخاب جزء دست با قاعده موقعیت/شکل/ردیابی** (بزرگ‌ترین جزء معمولاً صورت است).
6. استخراج ویژگی‌ها: Area، Bounding Box Ratio، Compactness، Centroid، Circularity و چهار برآمدگی جهتی.
7. تشخیص علامت ایستا از جهت انگشت (تایید ۱ تا ۳ فریم + Cooldown برای صدا).
8. اجرای اکشن موسیقی با فراخوانی تابع اتصال.

## اشارات
| علامت | اکشن |
|---|---|
| یک انگشت به بالا | Volume Up |
| یک انگشت به پایین | Volume Down |
| یک انگشت به راست | Next Track |
| یک انگشت به چپ | Previous Track |

## کارایی مورد انتظار
- پردازش هر فریم پس از Resize به 160×120: حدود ۵ تا ۲۰ میلی‌ثانیه روی CPU.
- چون علامت‌ها ایستا هستند، یک فریم کافی است و برنامه با ۱ تا ۲fps هم اجرا می‌شود.
- در ۲fps تاخیر هر علامت حدود ۰.۵ تا ۱ ثانیه است.
- شرط دقت مناسب: نور نسبتاً یکنواخت و پس‌زمینه ساده.

## ساختار پروژه
در فاز فعلی عمداً ساده نگه داشته می‌شود:

```text
Computer_vision_Final_Pr/
├── main.py                   # برنامه اصلی و اتصال مراحل
├── step1_camera.py           # دوربین، Flip و Resize 160×120 (+ خاکستری دیباگ)
├── step2_threshold.py        # Histogram Stretching، Gamma و Otsu (دیباگ/جایگزین)
├── step3_skin_chroma.py      # (بعدی) ماسک پوست با Normalized RGB + Chroma
├── step4_cleanup.py          # (بعدی) Median و مورفولوژی
├── step5_blob.py             # (بعدی) Grass-Fire و انتخاب جزء دست
├── step6_features.py         # (بعدی) ویژگی‌ها و برآمدگی‌های جهتی
├── step7_gesture.py          # (بعدی) تشخیص چهار علامت + Cooldown
├── step8_music.py            # (بعدی) توابع اتصال اپ موسیقی
├── step9_debug.py            # (بعدی) دیباگ و کالیبراسیون رنگ پوست
├── tests/                    # اسکریپت‌های تست و ثبت فریم
├── docs/
│   ├── STEP_DECISIONS.md
│   ├── GESTURE_DESIGN.md
│   ├── SEGMENTATION_TEST_RESULTS.md
│   └── issues/
├── README.md
└── LICENSE
```

هر مرحله در فایل `stepX_...py` نوشته می‌شود و `main.py` آن را ایمپورت می‌کند. توابع بر اساس مراحل کتاب تفکیک می‌شوند (پردازش نقطه‌ای، مورفولوژی، BLOB، ویژگی‌ها، تشخیص علامت، اتصال موسیقی، نمایش دیباگ).

## نصب و اجرا
```bash
pip install opencv-python numpy
python main.py
```

## مستندات تصمیمات مراحل
تصمیم‌های فنی هر مرحله (متد، دلیل، گزینه‌های دیگر و وضعیت) در [`docs/STEP_DECISIONS.md`](docs/STEP_DECISIONS.md) نگهداری می‌شود و پس از هر مرحله به‌روزرسانی می‌شود.

## نقشه راه (Roadmap)
هر مورد به‌صورت یک Issue قابل تیک‌خوردن در [`docs/issues/`](docs/issues/README.md) نگهداری می‌شود. برای تیک زدن، `- [ ]` را به `- [x]` تغییر بده و Push کن.

- [x] [01 - راه‌اندازی حلقه دوربین، کوچک‌سازی و خاکستری‌سازی (فصل ۲، ۸ و ۱۰)](docs/issues/01-camera-resize-grayscale.md)
- [x] [02 - نرمال‌سازی نور و آستانه‌گذاری Otsu/ثابت (فصل ۴) — دیباگ/جایگزین](docs/issues/02-normalization-thresholding.md)
- [ ] [03 - جداسازی پوست با Chroma، ماسک اصلی دست (فصل ۸.۲.۳، ۸.۴.۱ و ۹.۲)](docs/issues/03-skin-chroma-segmentation.md)
- [ ] [04 - فیلتر Median و مورفولوژی Closing/Opening (فصل ۵ و ۶)](docs/issues/04-median-morphology.md)
- [ ] [05 - استخراج BLOB با Grass-Fire و انتخاب جزء دست (فصل ۷.۱)](docs/issues/05-blob-grassfire.md)
- [ ] [06 - استخراج ویژگی‌های BLOB و برآمدگی‌های جهتی (فصل ۷.۲)](docs/issues/06-blob-features.md)
- [ ] [07 - تشخیص چهار علامت ایستا و نگاشت اکشن‌ها + Cooldown](docs/issues/07-gesture-state-machine.md)
- [ ] [08 - اتصال به اپ موسیقی از طریق توابع قابل‌ویرایش کاربر](docs/issues/08-music-app-integration.md)
- [ ] [09 - حالت دیباگ/کالیبراسیون رنگ پوست و نمایش ماسک و ویژگی‌ها](docs/issues/09-debug-calibration.md)
- [ ] [10 - تست، اندازه‌گیری تاخیر و مستندسازی نهایی](docs/issues/10-testing-docs.md)

</div>
