# افزودن گوشی جدید

هر گوشی یک فایل JSON در `apps/api/app/db/data/` است (نام فایل = اسلاگ گوشی).
`phones_catalog.py` همه‌ی فایل‌های این پوشه را می‌خواند، پس برای گوشی جدید
فقط یک JSON اضافه می‌کنید؛ نه کد فرانت‌اند تغییر می‌کند نه دیتابیس دستی.

## گام‌ها

1. فایل `apps/api/app/db/data/<slug>.json` را با این کلیدها بسازید:

```json
{
    "slug": "galaxy-s25-ultra",
    "name": "Samsung Galaxy S25 Ultra",
    "brand": {"slug": "samsung", "name": "Samsung"},
    "chip": {
        "slug": "snapdragon-8-elite",
        "name": "Snapdragon 8 Elite",
        "brand_slug": "qualcomm",
        "brand_name": "Qualcomm",
        "specs": { }
    },
    "release_date": "2025-02-03",
    "ram_gb": 12,
    "storage_gb": 256,
    "image_url": None,
    "specs": { }
}
```

2. ساختار `specs` را دقیقاً مثل گوشی‌های موجود پر کنید. کلیدهای موردنیاز در
   `apps/web/src/lib/specs.ts` (ثابت `SPEC_GROUPS`) تعریف شده‌اند. اگر کلیدی
   خالی بماند، آن ردیف در صفحه نمایش داده نمی‌شود.

3. امتیازهای ۰ تا ۱۰۰ را داخل `specs["scores"]` بگذارید
   (`display`, `camera`, `performance`, `gaming`, `battery`, `connectivity`,
   `overall`) و مقادیر بنچمارک را داخل `specs["benchmarks"]`. کلیدهای بنچمارک:

- Geekbench: `gb6_single`, `gb6_multi`, `gb6_gpu`
- AnTuTu: `antutu_total`, `antutu_cpu`, `antutu_gpu`, `antutu_ux`, `antutu_memory`
- DxOMark: `dxo_video`, `dxo_photo`, `dxo_generic`, `dxo_bokeh`, `dxo_preview`, `dxo_zoom`

   نمودار روشنایی از `display.brightness_nits`، عمر باتری از `battery.general`
   و بلندی صدا از `sound.max_loudness` خوانده می‌شود.

4. درج در دیتابیس (بدون حذف گوشی‌های دیگر):

```bash
docker compose exec api python -m app.db.upsert_phones
```

یا با تنظیم متغیر محیطی `MOBOCAL_UPSERT_PHONES=1` و ری‌استارت سرویس `api`
(عملیات ایدمپوتنت است).

5. صفحه‌ی محصول بلافاصله در دسترس است (`/phone/<slug>`). چون داده از API
   خوانده می‌شود، نیازی به بیلد مجدد فرانت‌اند نیست؛ فقط کش ISR (۳۰۰ ثانیه)
   یا ری‌استارت `web` برای دیدن سریع تغییرات لازم است.

## نکته‌ها

- **تصویر گوشی:** اسکرپر خودش عکس محصول را از نانوریویو دانلود می‌کند
  (`out/images/<slug>.jpg`) و `image_url` را در CSV/JSON برابر
  `/phones/<slug>.jpg` می‌گذارد؛ فقط فایل‌های `out/images/*` را در
  `apps/web/public/phones/` کپی کنید. اگر عکس اختصاصی دارید، همان فایل را با
  همین نام جایگزین کنید. اگر `image_url` خالی باشد، به‌جای عکس یک آیکون پیش‌فرض
  نمایش داده می‌شود. تصویر با `object-contain` و نسبت ثابت کادر رندر می‌شود، پس
  پس‌زمینه‌ی سفید یا شفاف هر دو قابل قبول است.
- برند و چیپ در صورت نبود خودکار ساخته می‌شوند.
- `canonical_key` به شکل `<brand-slug>|<slug>` ساخته می‌شود.
- برای بازنشانی کامل به «فقط گوشی‌های کاتالوگ» از
  `MOBOCAL_RESET_TWO_PHONES=1` استفاده کنید (مخرب: بقیه‌ی محصولات و نتایج
  بنچمارک حذف می‌شوند).

## گرفتن داده از نانوریویو (مرجع اصلی)

اسکریپر در `scrape_tools/nanoreview_scraper.py` است و خروجی آن دقیقاً همان
قالب `field,value` کاتالوگ است. روی سرور (داخل کانتینر API) اجرا کنید:

```bash
scp scrape_tools/nanoreview_scraper.py root@<host>:/opt/mobokal/scrape/
docker compose run --rm --no-deps -v /opt/mobokal/scrape:/scrape \
  --entrypoint bash api -lc "pip install -q curl_cffi beautifulsoup4 lxml && \
  python /scrape/nanoreview_scraper.py https://nanoreview.net/en/phone/<slug> --out /scrape/out"
```

اسکرپر عکس محصول را هم در `out/images/<slug>.jpg` دانلود می‌کند (برای غیرفعال‌کردن:
`--skip-images`). این عکس‌ها را در `apps/web/public/phones/` کپی کنید تا سایت به
نانوریویو وابسته نماند.

سپس CSV را به فایل JSON کاتالوگ تبدیل کنید:

```bash
docker compose run --rm --no-deps -v /opt/mobokal/scrape:/scrape \
  --entrypoint python api /scrape/gen_entry.py /scrape/out/<slug>.csv /scrape/out/<slug>.json
```

فایل JSON را در `apps/api/app/db/data/` بگذارید و `upsert_phones` را اجرا کنید.

نانوریویو باندهای `network_2g/3g/4g` را نمی‌دهد (این ردیف‌ها از اسکیما حذف
شده‌اند) و `benchmarks.dxo_preview` فقط برای بعضی گوشی‌ها موجود است. ردیف‌های
خالی در رابط کاربری نمایش داده نمی‌شوند.
