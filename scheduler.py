#!/usr/bin/env python3
"""
Scheduler for Restart369 Bot v2.

Run this every minute from a cron job. It checks schedule.json
and sends only the items that are due and not yet sent today.

Example cron (every minute):
    * * * * * cd /path/to/telegram-bot-restart369 && TELEGRAM_BOT_TOKEN="..." python3 scheduler.py

Or run it once by hand:
    python3 scheduler.py
    python3 scheduler.py --dry-run
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def main() -> int:
    cmd = [sys.executable, str(BASE_DIR / "bot.py"), "--check-schedule"]
    if "--dry-run" in sys.argv:
        cmd.append("--dry-run")
    result = subprocess.run(cmd, cwd=BASE_DIR)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
