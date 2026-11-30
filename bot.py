#!/usr/bin/env python3
"""
Restart369 Bot v2 - scheduled posts + Muse-written posts.

Two kinds of posts, both go to the topic you choose:
1. Ready text - a text you supply, in schedule.json or a file in posts/
2. Muse-written text - a text Muse writes for you, in muse_posts/

How it works:
- Token comes only from TELEGRAM_BOT_TOKEN. Never put it in the code.
- Topic is message_thread_id. Topic 3 = https://t.me/Restart_369/3
  Topic 2 = https://t.me/Restart_369/2 - just change topic_id.
- Run once now:
    python bot.py
    python bot.py --post-now --topic 2 --file muse_posts/quantum.txt
- Check the schedule and send what is due (use this in a cron job):
    python bot.py --check-schedule
    python bot.py --check-schedule --dry-run
- List the schedule:
    python bot.py --list-schedule

Schedule file: schedule.json next to this file.
Sent tracking: sent.json next to this file, so a daily item is
sent only once per day.

Requirements:
    pip install requests
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    TEHRAN = ZoneInfo("Asia/Tehran")
except Exception:  # noqa: BLE001 - fallback to local time
    TEHRAN = None

import requests

BASE_DIR = Path(__file__).resolve().parent
SCHEDULE_FILE = BASE_DIR / "schedule.json"
SENT_FILE = BASE_DIR / "sent.json"

DEFAULT_CHAT_ID = os.environ.get("CHAT_ID", "@Restart_369")
DEFAULT_TOPIC_ID = int(os.environ.get("TOPIC_ID", "3"))

QUANTUM_TEXT = """کوانتوم یعنی دنیای چیزهای خیلی خیلی کوچیک؛ اتم‌ها و ذره‌ها. تو دنیای بزرگ ما همه‌چیز مشخصه: توپ یا اینجاست یا اونجا. ولی تو دنیای کوچیک، قانون‌ها عوض می‌شه.

۱. برهم‌نهی
یه سکه رو در نظر بگیر. وقتی می‌چرخه، نه شیر کامله نه خط، یه جورایی هر دوتاشه با هم. ذره‌های کوانتومی هم همین‌طورن؛ تا وقتی نگاهشون نکنی، همزمان می‌تونن تو چند حالت باشن. وقتی اندازه می‌گیری، تازه یکی رو انتخاب می‌کنن.

نکته عمیقش اینه: این ندانستن ما نیست، خود طبیعت هنوز تصمیم نگرفته.

۲. درهم‌تنیدگی
فرض کن دو تا تاس جادویی داری. هر وقت یکیشون ۶ بیاد، اون یکی هم حتماً ۶ میاد، حتی اگه یکیشون تهران باشه و اون یکی ماه. به هم وصلن، بدون اینکه چیزی بینشون رد و بدل بشه. انیشتین به این می‌گفت «عمل شبح‌وار از راه دور».

۳. عدم قطعیت
نمی‌تونی هم‌زمان هم جای دقیق یه ذره رو بدونی، هم سرعت دقیقش رو. هرچی یکیش رو دقیق‌تر بفهمی، اون یکی مبهم‌تر می‌شه. این نقص ابزار ما نیست، قانون خود جهانه.

خلاصه‌ش: دنیای ما قطعی و مشخصه، دنیای کوانتوم احتمالیه. همه‌چیز تا لحظه‌ی نگاه کردن، یه ابری از احتمال‌هاست.

همین قانون‌هاست که کامپیوترهای کوانتومی، لیزر و خیلی از تکنولوژی‌های امروز رو ساخته."""


def get_token() -> str:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("خطا: TELEGRAM_BOT_TOKEN تنظیم نشده است.", file=sys.stderr)
        print("مثال: export TELEGRAM_BOT_TOKEN='توکن ربات'", file=sys.stderr)
        raise SystemExit(1)
    return token


def send_to_topic(token: str, text: str, chat_id: str, topic_id: int) -> dict:
    """Send text to one topic. Returns Telegram's JSON reply."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "message_thread_id": topic_id,
        "text": text,
    }
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram error: {data}")
    return data


def load_text(entry: dict) -> str:
    """Get the text for a schedule entry.

    Entry can have:
    - "text": the text itself
    - "file": a path relative to this folder, e.g. "posts/quantum.txt"
      or "muse_posts/quantum.txt"
    """
    if entry.get("text"):
        return entry["text"]
    if entry.get("file"):
        path = BASE_DIR / entry["file"]
        return path.read_text(encoding="utf-8").strip()
    raise ValueError("Schedule entry needs 'text' or 'file'.")


def load_schedule() -> list:
    if not SCHEDULE_FILE.exists():
        return []
    return json.loads(SCHEDULE_FILE.read_text(encoding="utf-8"))


def load_sent() -> dict:
    if not SENT_FILE.exists():
        return {}
    try:
        return json.loads(SENT_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_sent(sent: dict) -> None:
    SENT_FILE.write_text(
        json.dumps(sent, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def post_now(token: str, text: str, chat_id: str, topic_id: int) -> int:
    try:
        result = send_to_topic(token, text, chat_id, topic_id)
    except requests.HTTPError as e:
        print(f"خطا از تلگرام: {e}", file=sys.stderr)
        if e.response is not None:
            print(e.response.text, file=sys.stderr)
        print(
            "بررسی کن: ربات ادمین گروه است؟ Post Messages روشن است؟ تاپیک باز است؟",
            file=sys.stderr,
        )
        return 1
    message = result["result"]
    print("پست با موفقیت فرستاده شد.")
    print(f"chat: {message['chat'].get('title', chat_id)}")
    print(f"message_id: {message['message_id']}")
    print(f"topic (message_thread_id): {message.get('message_thread_id')}")
    return 0


def check_schedule(token: str, dry_run: bool = False, window_minutes=None) -> int:
    """Send every enabled schedule entry that is due today and not yet sent.

    Times in schedule.json are Tehran time.
    window_minutes: only post if now is within this many minutes after
    the entry time. This stops duplicates on GitHub Actions, where the
    runner is fresh every time and sent.json does not persist.
    With window_minutes=None (local cron), the old behaviour is kept:
    anything due today and not yet sent in sent.json is posted.
    """
    now = datetime.now(TEHRAN) if TEHRAN is not None else datetime.now()
    today = now.strftime("%Y-%m-%d")
    now_hm = now.strftime("%H:%M")
    schedule = load_schedule()
    sent = load_sent()
    did_anything = False

    for entry in schedule:
        if not entry.get("enabled", True):
            continue
        entry_id = entry.get("id", "no-id")
        entry_date = entry.get("date")  # None = every day, or "YYYY-MM-DD"
        entry_time = entry.get("time", "10:00")
        if entry_date and entry_date != today:
            continue
        # Parse entry time today, in Tehran time.
        try:
            hh, mm = entry_time.split(":")
            entry_dt = now.replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
        except ValueError:
            print(f"[{entry_id}] ساعت اشتباه است: {entry_time}", file=sys.stderr)
            continue
        if entry_dt > now:
            continue
        if window_minutes is not None:
            diff_min = (now - entry_dt).total_seconds() / 60
            if diff_min >= window_minutes:
                continue  # missed the window, do not post late / twice
        elif entry_time > now_hm:
            continue
        if sent.get(entry_id) == today:
            continue  # already sent today, do not duplicate

        did_anything = True
        chat_id = entry.get("chat_id", DEFAULT_CHAT_ID)
        topic_id = int(entry.get("topic_id", DEFAULT_TOPIC_ID))
        source = entry.get("source", "ready")
        try:
            text = load_text(entry)
        except Exception as e:  # noqa: BLE001 - show the real error
            print(f"[{entry_id}] خطا در خواندن متن: {e}", file=sys.stderr)
            continue

        if dry_run:
            print(
                f"[dry-run] {entry_id}: would post to {chat_id} "
                f"topic {topic_id} at {entry_time} (source: {source}, "
                f"{len(text)} chars)"
            )
            continue

        print(f"[{entry_id}] posting to {chat_id} topic {topic_id} ...")
        code = post_now(token, text, chat_id, topic_id)
        if code == 0:
            sent[entry_id] = today
            save_sent(sent)
        else:
            print(f"[{entry_id}] ارسال ناموفق بود، دوباره تلاش می‌شود.", file=sys.stderr)

    if not did_anything:
        print(f"چیزی برای ارسال نیست. امروز {today} ساعت {now_hm}.")
    return 0


def list_schedule() -> int:
    schedule = load_schedule()
    if not schedule:
        print("schedule.json خالی است یا وجود ندارد.")
        return 0
    for entry in schedule:
        print(
            f"- {entry.get('id')}: "
            f"{entry.get('date') or 'هر روز'} {entry.get('time')} | "
            f"{entry.get('chat_id', DEFAULT_CHAT_ID)} topic {entry.get('topic_id')} | "
            f"source={entry.get('source', 'ready')} | "
            f"enabled={entry.get('enabled', True)} | "
            f"file={entry.get('file', '-')}"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Restart369 Bot v2")
    parser.add_argument("--post-now", action="store_true",
                        help="Send one post right now.")
    parser.add_argument("--topic", type=int, default=DEFAULT_TOPIC_ID,
                        help="Topic id, e.g. 3 or 2. Default: 3")
    parser.add_argument("--chat", default=DEFAULT_CHAT_ID,
                        help="Chat id, default @Restart_369")
    parser.add_argument("--file", default=None,
                        help="Text file to post, e.g. posts/quantum.txt")
    parser.add_argument("--check-schedule", action="store_true",
                        help="Send due items from schedule.json.")
    parser.add_argument("--dry-run", action="store_true",
                        help="With --check-schedule, only show what would be sent.")
    parser.add_argument("--list-schedule", action="store_true",
                        help="List schedule.json entries.")
    parser.add_argument("--window-minutes", type=int, default=None,
                        help="With --check-schedule, only post entries whose time "
                             "is within this many minutes ago. Use 15 on GitHub Actions.")
    args = parser.parse_args()

    if args.list_schedule:
        return list_schedule()

    token = get_token()

    if args.check_schedule:
        return check_schedule(token, dry_run=args.dry_run,
                              window_minutes=args.window_minutes)

    # Default and --post-now: send one post now.
    if args.file:
        text = (BASE_DIR / args.file).read_text(encoding="utf-8").strip()
    else:
        # Default file, so the quantum text lives in one place.
        quantum_file = BASE_DIR / "posts" / "quantum.txt"
        text = quantum_file.read_text(encoding="utf-8").strip() if quantum_file.exists() else QUANTUM_TEXT

    return post_now(token, text, args.chat, args.topic)


if __name__ == "__main__":
    raise SystemExit(main())
