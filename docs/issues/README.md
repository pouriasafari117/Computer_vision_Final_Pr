<div dir="rtl" align="right">

# Issueها و پیگیری نقشه راه GestureMusic

هر Issue به‌صورت یک فایل Markdown در همین پوشه نگهداری می‌شود تا بدون نیاز به لاگین GitHub قابل مدیریت باشد.
برای تیک زدن هر کار، در فایل همان Issue و در جدول زیر `- [ ]` را به `- [x]` تغییر بده و Commit/Push کن.

## وضعیت کلی

| # | Issue | وضعیت | وابسته به |
|---|---|---|---|
| 01 | [راه‌اندازی دوربین، ROI و خاکستری‌سازی](01-camera-roi-grayscale.md) | - [ ] | — |
| 02 | [نرمال‌سازی نور و آستانه‌گذاری](02-normalization-thresholding.md) | - [ ] | 01 |
| 03 | [فیلتر Median و مورفولوژی](03-median-morphology.md) | - [ ] | 02 |
| 04 | [استخراج BLOB با Grass-Fire و انتخاب دست](04-blob-grassfire.md) | - [ ] | 03 |
| 05 | [استخراج ویژگی‌های BLOB](05-blob-features.md) | - [ ] | 04 |
| 06 | [State Machine تشخیص اشاره و نگاشت اکشن‌ها](06-gesture-state-machine.md) | - [ ] | 05 |
| 07 | [اتصال به اپ موسیقی](07-music-app-integration.md) | - [ ] | 06 |
| 08 | [حالت دیباگ و کالیبراسیون](08-debug-calibration.md) | - [ ] | 03 |
| 09 | [تست، اندازه‌گیری تاخیر و مستندسازی](09-testing-docs.md) | - [ ] | 01 تا 08 |

## قوانین
- همه متدهای بینایی باید از کتاب سورس *Introduction to Medical Image Analysis* (Paulsen & Moeslund, 2020) باشند.
- استفاده از MediaPipe، Deep Learning و لندمارک دست مجاز نیست.
- کل برنامه در یک فایل `main.py` باقی می‌ماند و توابع داخل آن بر اساس فصل‌های کتاب تفکیک می‌شوند.
- اتصال به اپ موسیقی (ارسال فرمان/کلید مدیا) بخش غیربینایی و ایزوله برنامه است.

</div>
