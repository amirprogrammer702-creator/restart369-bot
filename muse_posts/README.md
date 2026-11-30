# muse_posts — جایی برای متن‌هایی که میوز می‌نویسد

هر فایل `.txt` در این پوشه، یک پست آماده است که میوز نوشته.

- فایل جدید بساز، مثلاً `muse_posts/space.txt`
- متن را داخل آن بگذار
- در `schedule.json` یک ورودی اضافه کن که `file` آن همین فایل باشد
  و `source` آن `muse` باشد

مثال در `schedule.json`:

```json
{
  "id": "muse-topic2-1500",
  "enabled": true,
  "time": "15:00",
  "chat_id": "@Restart_369",
  "topic_id": 2,
  "file": "muse_posts/quantum.txt",
  "source": "muse"
}
```

فایل `quantum.txt` در همین پوشه، همان متن کوانتوم است که میوز نوشته.
آن را عوض نکن، برای پست جدید یک فایل تازه بساز.
