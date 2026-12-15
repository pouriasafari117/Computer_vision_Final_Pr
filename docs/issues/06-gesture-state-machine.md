<div dir="rtl" align="right">

# Issue 06: State Machine تشخیص اشاره و نگاشت اکشن‌ها

- **وضعیت:** - [ ]
- **برچسب‌ها:** `gesture-recognition`, `state-machine`, `chapter-7`
- **وابسته به:** 05
- **منبع درسی:** بخش ۷.۳ (Minimum Distance / Prototype Classification)، بخش ۴.۵.۳ (تفاضل فریم)

## توضیح
تشخیص اشاره‌ها بر اساس بازه/prototype ویژگی‌ها و جابه‌جایی Centroid، با تایید چند فریم پیاپی و Cooldown برای جلوگیری از تکرار فرمان.

## کارها
- [ ] تعریف Prototype و بازه ویژگی برای کف دست باز و مشت
- [ ] طبقه‌بندی شکل با Minimum Distance (بخش ۷.۳)
- [ ] تشخیص Swipe چپ/راست با جابه‌جایی افقی Centroid در N فریم
- [ ] تشخیص حرکت بالا/پایین برای Volume
- [ ] تایید چند فریم پیاپی (Debounce)
- [ ] اعمال Cooldown بین اکشن‌های تکراری
- [ ] نگاشت نهایی: کف دست=Play/Pause، مشت=Stop/Mute، راست=Next، چپ=Previous، بالا=Volume Up، پایین=Volume Down

## معیار پذیرش
- هر اشاره پایدار فقط یک بار اکشن را فعال کند.
- حرکت‌های ناخواسته و لرزش دست فرمان اشتباه تولید نکنند.

</div>
