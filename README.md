# ربات ری‌استارت — نسخه ۲: زمان‌بندی + متن‌های میوز

ربات `@Restart369Bot` برای گروه `Restart_369` است.
هر پست فقط در تاپیکی می‌رود که تو مشخص می‌کنی، مثلاً تاپیک ۳ یا تاپیک ۲.

## دو جور پست

**۱. متن آماده — تو متن را می‌دهی**
متن را در `posts/` بگذار، مثلاً `posts/quantum.txt`
در `schedule.json` بنویس کی، کجا، کدام فایل.

**۲. متن میوز — میوز متن را می‌نویسد**
متن‌هایی که میوز می‌نویسد در `muse_posts/` است.
برای پست جدید، یک فایل تازه در `muse_posts/` بساز، مثلاً `muse_posts/space.txt`
در `schedule.json` همان فایل را با `source: "muse"` مشخص کن.

## فایل‌ها

- `bot.py` — کد اصلی
- `scheduler.py` — برای اجرای هر دقیقه از cron
- `schedule.json` — لیست زمان‌بندی
- `posts/quantum.txt` — متن آماده کوانتوم
- `muse_posts/quantum.txt` — همان متن، به‌عنوان نمونه متن میوز
- `muse_posts/README.md` — توضیح پوشه متن‌های میوز
- `requirements.txt` — فقط `requests`
- `sent.json` — خودکار ساخته می‌شود؛ جلوی پست تکراری در یک روز را می‌گیرد

## schedule.json چطور کار می‌کند؟

هر ورودی این‌ها را دارد:

```json
{
  "id": "quantum-topic3-1000",
  "enabled": true,
  "date": null,
  "time": "10:00",
  "chat_id": "@Restart_369",
  "topic_id": 3,
  "file": "posts/quantum.txt",
  "source": "ready"
}
```

- `id`: یک اسم یکتا برای این زمان‌بندی
- `enabled`: `true` یعنی فعال، `false` یعنی خاموش
- `date`: `null` یعنی هر روز، یا `"2026-12-01"` یعنی فقط آن روز
- `time`: ساعت به شکل `HH:MM`
- `chat_id`: گروه، معمولاً `@Restart_369`
- `topic_id`: شماره تاپیک؛ ۳ یعنی `https://t.me/Restart_369/3`، ۲ یعنی تاپیک ۲
- `file`: فایل متن، نسبت به پوشه ربات
- `source`: `"ready"` یا `"muse"`

مثال آماده در فایل:
- هر روز ساعت ۱۰:۰۰، متن کوانتوم در تاپیک ۳
- ساعت ۱۵:۰۰ در تاپیک ۲، با متن میوز — فعلاً `enabled: false` است، برای فعال کردن آن را `true` کن.

## دستورها

توکن را فقط به‌صورت متغیر محیطی بده، داخل کد ننویس:

```bash
export TELEGRAM_BOT_TOKEN="توکن_ربات"
pip install -r requirements.txt
```

پست فوری، همین حالا:

```bash
python bot.py
python bot.py --post-now --topic 2 --file muse_posts/quantum.txt
```

دیدن لیست زمان‌بندی:

```bash
python bot.py --list-schedule
```

بررسی زمان‌بندی و فرستادن موردهای سررسیدشده:

```bash
python bot.py --check-schedule
python bot.py --check-schedule --dry-run
```

`--dry-run` چیزی نمی‌فرستد، فقط نشان می‌دهد چه چیزی فرستاده می‌شد.

## زمان‌بندی خودکار و رایگان

`bot.py --check-schedule` را هر دقیقه با cron اجرا کن.
یک بار در روز برای هر ورودی پست می‌فرستد و در `sent.json` یادداشت می‌کند، پس تکراری نمی‌فرستد.

مثال cron، هر دقیقه:

```
* * * * * cd /path/to/telegram-bot-restart369 && TELEGRAM_BOT_TOKEN="توکن_ربات" python3 scheduler.py
```

روی PythonAnywhere از بخش Tasks و روی Render از Cron Job هم می‌توانی همین دستور را بگذاری. `TELEGRAM_BOT_TOKEN` را در Environment Variables هاست بگذار.

## اگر خطا گرفتی

- `403 bot is not a member` → ربات به گروه اضافه نشده است.
- `403 not enough rights` → ربات ادمین نیست یا Post Messages خاموش است.
- `400 message thread not found` → شماره تاپیک اشتباه است.
- `401 Unauthorized` → توکن اشتباه است.
