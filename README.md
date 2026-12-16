<div dir="rtl" align="right">

# GestureMusic

سیستم سبک کنترل موسیقی با اشارات دست از طریق دوربین لپ‌تاپ، مبتنی بر روش‌های کلاسیک پردازش تصویر کتاب *Introduction to Medical Image Analysis* (Paulsen & Moeslund, 2020).

## ایده
کاربر با شکل‌ها و حرکت‌های ساده دست در مقابل دوربین، دستورات پخش موسیقی را اجرا می‌کند. کل برنامه در یک فایل `main.py` است و هنگام اجرا، فریم‌های زنده دوربین را پردازش می‌کند، اشاره را تشخیص می‌دهد و اکشن مربوطه را از طریق توابع اتصال به اپ موسیقی (که کاربر تعریف می‌کند) انجام می‌دهد.

## محدودیت روش‌ها (منطبق بر سورس درس)
همه متدهای بینایی استفاده‌شده باید از کتاب سورس بیایند؛ بنابراین از MediaPipe، Deep Learning و لندمارک دست استفاده نمی‌شود:

| مرحله | روش | بخش سورس |
|---|---|---|
| ورودی و ROI و خاکستری‌سازی | برش ROI، تبدیل RGB به خاکستری | ۲.۴.۲، ۸.۲.۲ |
| نرمال‌سازی نور | Histogram Stretching، Gamma | ۴.۲.۱، ۴.۳.۱ |
| آستانه‌گذاری | Thresholding، Otsu | ۴.۴، ۴.۴.۱ |
| حذف نویز | Median / Rank Filter | ۵.۱ |
| مورفولوژی | Closing، Opening، Erosion، Dilation | ۶.۲، ۶.۳.۱، ۶.۳.۲ |
| جداسازی دست | Grass-Fire (BLOB Extraction) | ۷.۱.۱ |
| ویژگی‌ها | Area، Bounding Box Ratio، Compactness، Center of Mass، Perimeter، Circularity | ۷.۲ |
| طبقه‌بندی | Minimum Distance / Prototype | ۷.۳ |
| تشخیص حرکت | Centroid Tracking و Pixelwise Differencing | ۷.۲.۷، ۴.۵.۳ |
| (اختیاری) Template Matching | NCC | ۵.۲.۱ |

> اتصال به اپ موسیقی (مثلاً ارسال کلیدهای مدیا یا فراخوانی API) متد بینایی نیست و در ماژول/تابع جداگانه‌ای داخل همان فایل قرار می‌گیرد.

## Pipeline
1. دریافت فریم دوربین، برش ROI و تبدیل به خاکستری.
2. Histogram Stretching/Gamma برای کاهش اثر نور.
3. آستانه‌گذاری (Otsu یا آستانه ثابت قابل‌تنظیم).
4. Median Blur ← Closing برای پرکردن حفره‌ها ← Opening برای حذف نویز.
5. Grass-Fire برای برچسب‌زدن BLOBها؛ حذف اجزای چسبیده به مرز و کوچک؛ انتخاب بزرگ‌ترین BLOB به‌عنوان دست.
6. استخراج ویژگی‌ها: Area، Bounding Box Ratio، Compactness، Centroid، Circularity.
7. تشخیص اشاره با State Machine (تایید چند فریم پیاپی + Cooldown).
8. اجرای اکشن موسیقی با فراخوانی تابع اتصال.

## اشارات
| اشاره | اکشن |
|---|---|
| کف دست باز | Play / Pause |
| مشت | Stop / Mute |
| حرکت افقی کف دست (راست) | Next Track |
| حرکت افقی کف دست (چپ) | Previous Track |
| حرکت عمودی کف دست (بالا) | Volume Up |
| حرکت عمودی کف دست (پایین) | Volume Down |

## کارایی مورد انتظار
- پردازش هر فریم روی ROI کوچک: حدود ۵ تا ۲۰ میلی‌ثانیه روی CPU.
- تاخیر کل تشخیص با دوربین ۳۰fps و تایید ۳ تا ۵ فریم: حدود ۰.۱۵ تا ۰.۴ ثانیه.
- شرط دقت مناسب: نور نسبتاً یکنواخت و پس‌زمینه ساده.

## ساختار پروژه
در فاز فعلی عمداً ساده نگه داشته می‌شود:

```text
Computer_vision_Final_Pr/
├── main.py        # کل برنامه: پردازش، تشخیص اشاره، اجرای دستور
├── README.md
└── LICENSE
```

داخل `main.py` توابع بر اساس مراحل کتاب تفکیک می‌شوند (پردازش نقطه‌ای، مورفولوژی، BLOB، ویژگی‌ها، تشخیص اشاره، اتصال موسیقی، نمایش دیباگ).

## نصب و اجرا
```bash
pip install opencv-python numpy
python main.py
```

## مستندات تصمیمات مراحل
تصمیم‌های فنی هر مرحله (متد، دلیل، گزینه‌های دیگر و وضعیت) در [`docs/STEP_DECISIONS.md`](docs/STEP_DECISIONS.md) نگهداری می‌شود و پس از هر مرحله به‌روزرسانی می‌شود.

## نقشه راه (Roadmap)
هر مورد به‌صورت یک Issue قابل تیک‌خوردن در [`docs/issues/`](docs/issues/README.md) نگهداری می‌شود. برای تیک زدن، `- [ ]` را به `- [x]` تغییر بده و Push کن.

- [ ] [01 - راه‌اندازی حلقه دوربین، ROI و خاکستری‌سازی (فصل ۲ و ۸.۲.۲)](docs/issues/01-camera-roi-grayscale.md)
- [ ] [02 - نرمال‌سازی نور و آستانه‌گذاری Otsu/ثابت (فصل ۴)](docs/issues/02-normalization-thresholding.md)
- [ ] [03 - فیلتر Median و مورفولوژی Closing/Opening (فصل ۵ و ۶)](docs/issues/03-median-morphology.md)
- [ ] [04 - استخراج BLOB با Grass-Fire و انتخاب دست (فصل ۷.۱)](docs/issues/04-blob-grassfire.md)
- [ ] [05 - استخراج ویژگی‌های BLOB (فصل ۷.۲)](docs/issues/05-blob-features.md)
- [ ] [06 - State Machine تشخیص اشاره و نگاشت اکشن‌ها + Cooldown](docs/issues/06-gesture-state-machine.md)
- [ ] [07 - اتصال به اپ موسیقی از طریق توابع قابل‌ویرایش کاربر](docs/issues/07-music-app-integration.md)
- [ ] [08 - حالت دیباگ/کالیبراسیون و نمایش ماسک و ویژگی‌ها](docs/issues/08-debug-calibration.md)
- [ ] [09 - تست، اندازه‌گیری تاخیر و مستندسازی نهایی](docs/issues/09-testing-docs.md)

</div>
