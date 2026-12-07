#!/usr/bin/env python3
"""
Auto-updater for Food Safety Watch.

Runs fetch_feeds.py and fetch_crises.py on a schedule so the website
and the 4D globe always show the latest official recalls, alerts and
outbreaks. No API keys, no paid services, no transactions. Standard
library only.

Usage:
    python3 auto_update.py          # loop every 60 minutes
    python3 auto_update.py --once   # run one update cycle and exit
    python3 auto_update.py --every 30   # loop every 30 minutes
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FEED_JS = ROOT / "data" / "feed.js"
CRISES_JSON = ROOT / "data" / "crises.json"
MARKER = ROOT / "data" / "update-marker.json"

DEFAULT_EVERY_MIN = 60


def file_hash(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return -1, "command timed out"
    except Exception as exc:  # noqa: BLE001
        return -1, str(exc)


def write_marker(changed: bool, note: str = "") -> None:
    payload = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "changed": changed,
        "note": note,
        "feed_hash": file_hash(FEED_JS),
        "crises_hash": file_hash(CRISES_JSON),
    }
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    MARKER.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")


def cycle() -> bool:
    """Run one update cycle. Returns True if feed data changed."""
    before_feed = file_hash(FEED_JS)
    before_crises = file_hash(CRISES_JSON)

    code, out = run([sys.executable, str(ROOT / "fetch_feeds.py")])
    ts = datetime.now(timezone.utc).isoformat()
    print(f"[{ts}] fetch_feeds.py -> {code}")
    for line in out.splitlines():
        if line.strip():
            print("  " + line.strip())

    after_feed = file_hash(FEED_JS)
    changed = after_feed != before_feed

    if changed:
        code2, out2 = run([sys.executable, str(ROOT / "fetch_crises.py")])
        ts2 = datetime.now(timezone.utc).isoformat()
        print(f"[{ts2}] fetch_crises.py -> {code2}")
        for line in out2.splitlines():
            if line.strip():
                print("  " + line.strip())
    else:
        print("  no feed changes detected; skipping crises refresh")

    write_marker(changed)
    return changed


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Continuous auto-updater for Food Safety Watch")
    parser.add_argument("--once", action="store_true", help="run one cycle and exit")
    parser.add_argument("--every", type=int, default=DEFAULT_EVERY_MIN,
                        help="minutes between update cycles (default: 60)")
    args = parser.parse_args()

    if args.once:
        cycle()
        return 0

    print(f"Auto-updater started: cycle every {args.every} minute(s). Press Ctrl+C to stop.")
    while True:
        try:
            cycle()
        except KeyboardInterrupt:
            print("\nAuto-updater stopped.")
            return 0
        except Exception as exc:  # noqa: BLE001 - keep the loop alive
            print(f"Update cycle error: {exc}")
        time.sleep(max(1, args.every) * 60)


if __name__ == "__main__":
    sys.exit(main())