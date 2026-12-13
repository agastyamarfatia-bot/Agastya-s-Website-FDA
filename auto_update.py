#!/usr/bin/env python3
"""
Auto-updater for Food Safety Watch.

Runs the full data pipeline on a schedule so the website and the 4D globe
always show the latest official recalls, alerts and outbreaks. Every country
gets at least one official source link; every region gets at least 6 data
items (real + clearly-labeled sample demo data). No API keys, no paid
services, no transactions. Standard library only.

Pipeline:
  1. fetch_feeds.py        - collect real data from government/UN sources
  2. build_countries.py    - verify country authority links
  3. ensure_country_sources.py - add WHO country page for missing countries
  4. seed_sample_data.py   - ensure every region has 6+ items
  5. fetch_crises.py       - collect crises data for the 4D globe

Usage:
    python3 auto_update.py          # loop every 60 minutes
    python3 auto_update.py --once   # run one cycle and exit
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
COUNTRIES_JS = ROOT / "data" / "countries.js"
MARKER = ROOT / "data" / "update-marker.json"

DEFAULT_EVERY_MIN = 60

# Pipeline steps: (script_name, description)
PIPELINE = [
    ("fetch_feeds.py", "collecting real recalls/alerts from official sources"),
    ("build_countries.py", "verifying country authority links"),
    ("ensure_country_sources.py", "adding WHO country page for every country"),
    ("seed_sample_data.py", "ensuring every region has 6+ items"),
    ("fetch_crises.py", "collecting crises data for the 4D globe"),
]


def file_hash(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str], timeout: int = 300) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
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
        "countries_hash": file_hash(COUNTRIES_JS),
    }
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    MARKER.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")


def cycle() -> bool:
    """Run one full update cycle. Returns True if feed data changed."""
    before_feed = file_hash(FEED_JS)
    before_countries = file_hash(COUNTRIES_JS)
    before_crises = file_hash(CRISES_JSON)

    ts = datetime.now(timezone.utc).isoformat()
    print(f"\n[{ts}] Starting update cycle...")

    for script, desc in PIPELINE:
        code, out = run([sys.executable, str(ROOT / script)])
        print(f"  [{script}] {desc} -> exit {code}")
        for line in out.splitlines():
            if line.strip():
                print(f"    {line.strip()}")

    after_feed = file_hash(FEED_JS)
    after_countries = file_hash(COUNTRIES_JS)
    after_crises = file_hash(CRISES_JSON)

    changed = (after_feed != before_feed) or (after_countries != before_countries)

    write_marker(changed, "full pipeline run")
    print(f"  Cycle complete. Changed: {changed}")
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