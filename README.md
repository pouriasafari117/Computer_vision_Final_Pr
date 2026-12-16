<div dir="rtl" align="right">

# GestureMusic

سیستم سبک کنترل موسیقی با اشارات دست از طریق دوربین لپ‌تاپ، مبتنی بر روش‌های کلاسیک پردازش تصویر کتاب *Introduction to Medical Image Analysis* (Paulsen & Moeslund, 2020).

## ایده
کاربر با چهار علامت ایستا و ساده (یک انگشت به بالا/پایین/راست/چپ) دستورات پخش موسیقی را اجرا می‌کند. فایل اصلی `main.py` است و هر مرحله در فایل جداگانه `stepX_...py` نوشته و در `main.py` ایمپورت می‌شود. برنامه فریم‌های زنده دوربین را پردازش می‌کند، علامت را تشخیص می‌دهد و اکشن مربوطه را از طریق توابع اتصال به اپ موسیقی (که کاربر تعریف می‌کند) انجام می‌دهد. طراحی کامل در [`docs/GESTURE_DESIGN.md`](docs/GESTURE_DESIGN.md) آمده است.

## محدودیت روش‌ها (منطبق بر سورس درس)
همه متدهای بینایی استفاده‌شده باید از کتاب سورس بیایند؛ بنابراین از MediaPipe، Deep Learning و لندمارک دست استفاده نمی‌شود:

| مرحله | روش | بخش سورس |
|---|---|---|
| ورودی و کوچک‌سازی | Resize کل فریم به 160×120، تبدیل RGB به خاکستری | ۱۰.۱.۲، ۸.۲.۲ |
| نرمال‌سازی نور | Histogram Stretching، Gamma | ۴.۲.۱، ۴.۳.۱ |
| آستانه‌گذاری | Thresholding، Otsu | ۴.۴، ۴.۴.۱ |
| حذف نویز | Median / Rank Filter | ۵.۱ |
| مورفولوژی | Closing، Opening، Erosion، Dilation | ۶.۲، ۶.۳.۱، ۶.۳.۲ |
| جداسازی دست | Grass-Fire (BLOB Extraction) | ۷.۱.۱ |
| ویژگی‌ها | Area، Bounding Box Ratio، Compactness، Center of Mass، Perimeter، Circularity | ۷.۲ |
| طبقه‌بندی | Minimum Distance / Prototype | ۷.۳ |
| تشخیص جهت انگشت | Bounding Box Ratio و Center of Mass | ۷.۲ |
| (اختیاری) تایید شکل | Template Matching / NCC | ۵.۲.۱ |

> اتصال به اپ موسیقی (مثلاً ارسال کلیدهای مدیا یا فراخوانی API) متد بینایی نیست و در ماژول/تابع جداگانه‌ای داخل همان فایل قرار می‌گیرد.

## Pipeline
1. دریافت فریم دوربین، Resize کل فریم به 160×120 و تبدیل به خاکستری.
2. Histogram Stretching و Gamma اختیاری برای کاهش اثر نور.
3. آستانه‌گذاری (Otsu یا آستانه ثابت قابل‌تنظیم).
4. Median Blur ← Closing برای پرکردن حفره‌ها ← Opening برای حذف نویز.
5. Grass-Fire برای برچسب‌زدن BLOBها؛ حذف اجزای چسبیده به مرز و کوچک؛ انتخاب بزرگ‌ترین BLOB به‌عنوان دست.
6. استخراج ویژگی‌ها: Area، Bounding Box Ratio، Compactness، Centroid، Circularity.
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
├── main.py              # برنامه اصلی و اتصال مراحل
├── step1_camera.py      # دوربین، Flip، Resize و خاکستری‌سازی
├── step2_threshold.py   # Histogram Stretching، Gamma و Otsu/آستانه
├── docs/
│   ├── STEP_DECISIONS.md
│   ├── GESTURE_DESIGN.md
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

- [ ] [01 - راه‌اندازی حلقه دوربین، کوچک‌سازی و خاکستری‌سازی (فصل ۲، ۸ و ۱۰)](docs/issues/01-camera-resize-grayscale.md)
- [ ] [02 - نرمال‌سازی نور و آستانه‌گذاری Otsu/ثابت (فصل ۴)](docs/issues/02-normalization-thresholding.md)
- [ ] [03 - فیلتر Median و مورفولوژی Closing/Opening (فصل ۵ و ۶)](docs/issues/03-median-morphology.md)
- [ ] [04 - استخراج BLOB با Grass-Fire و انتخاب دست (فصل ۷.۱)](docs/issues/04-blob-grassfire.md)
- [ ] [05 - استخراج ویژگی‌های BLOB (فصل ۷.۲)](docs/issues/05-blob-features.md)
- [ ] [06 - تشخیص چهار علامت ایستا و نگاشت اکشن‌ها + Cooldown](docs/issues/06-gesture-state-machine.md)
- [ ] [07 - اتصال به اپ موسیقی از طریق توابع قابل‌ویرایش کاربر](docs/issues/07-music-app-integration.md)
- [ ] [08 - حالت دیباگ/کالیبراسیون و نمایش ماسک و ویژگی‌ها](docs/issues/08-debug-calibration.md)
- [ ] [09 - تست، اندازه‌گیری تاخیر و مستندسازی نهایی](docs/issues/09-testing-docs.md)

</div>
