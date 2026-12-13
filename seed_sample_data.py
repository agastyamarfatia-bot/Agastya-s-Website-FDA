#!/usr/bin/env python3
"""
Seeds sample food-safety data for countries/regions that have fewer than 5 real updates.
All seeded items are clearly marked with "sample": true so they are never mistaken
for official recalls. This ensures every country/region displays with demo content
while real data from official sources takes priority.
"""
from __future__ import annotations

import json
import random
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FEED_JS = ROOT / "data" / "feed.js"
COUNTRIES_JS = ROOT / "data" / "countries.js"

MIN_ITEMS_PER_COUNTRY = 6

SAMPLE_TEMPLATES = [
    {
        "title": "Sample food safety advisory for {country}",
        "summary": "This is a demonstration item. No real recall data is available from official sources for this country. Replace with real data when available.",
        "category": "Alert",
        "classification": "Sample (demo)",
    },
    {
        "title": "Sample consumer protection notice for {country}",
        "summary": "Demonstration item showing how official alerts would appear. This is not a real product recall.",
        "category": "News",
        "classification": "Sample (demo)",
    },
    {
        "title": "Sample foodborne illness advisory for {country}",
        "summary": "Demo item illustrating outbreak notification format. No actual health emergency is being reported.",
        "category": "Alert",
        "classification": "Sample (demo)",
    },
    {
        "title": "Sample product recall notice for {country}",
        "summary": "Demonstration recall item. This is sample data for display purposes only.",
        "category": "Recall",
        "classification": "Sample (demo)",
    },
    {
        "title": "Sample food labelling advisory for {country}",
        "summary": "Demo labelling guidance item. Not an actual regulatory notice.",
        "category": "News",
        "classification": "Sample (demo)",
    },
    {
        "title": "Sample imported food alert for {country}",
        "summary": "Demonstration alert about imported food products. Sample data only.",
        "category": "Alert",
        "classification": "Sample (demo)",
    },
]

AGENCIES_BY_REGION = {
    "India": "FSSAI",
    "United States": "FDA",
    "United Kingdom": "UK FSA",
    "Canada": "CFIA",
    "European Union": "EFSA",
    "Asia-Pacific": "National Authority",
    "Global (UN)": "WHO",
}


def load_countries():
    raw = COUNTRIES_JS.read_text(encoding="utf-8")
    data = json.loads(raw[raw.index("=") + 1:].rstrip().rstrip(";"))
    return {c["iso3"]: c for c in data["countries"]}


def iso3_for_region(region, countries_meta):
    """Find an ISO3 code for a given region name."""
    for iso, c in countries_meta.items():
        if c.get("region") == region or c["name"] == region:
            return iso
    return None


def generate_sample_item(country_meta, region, offset_days):
    """Create one clearly-labeled sample data item."""
    template = random.choice(SAMPLE_TEMPLATES)
    country_name = country_meta["name"] if country_meta else region
    iso3 = country_meta["iso3"] if country_meta else iso3_for_region(region, {})
    agency = AGENCIES_BY_REGION.get(region, "National Authority")

    dt = datetime.now(timezone.utc) - timedelta(days=offset_days)
    return {
        "title": template["title"].format(country=country_name),
        "link": f"https://www.who.int/countries/{iso3.lower()}/" if iso3 else "https://www.who.int/",
        "summary": template["summary"],
        "date": dt.isoformat(),
        "source": "sample-data",
        "agency": agency + " (sample)",
        "region": region,
        "category": template["category"],
        "extra": {"classification": template["classification"]},
        "sample": True,
    }


def main() -> int:
    countries_meta = load_countries()

    raw = FEED_JS.read_text(encoding="utf-8")
    feed_data = json.loads(raw[raw.index("=") + 1:].rstrip().rstrip(";"))
    items = feed_data.get("items", [])

    # Count existing items per region (exclude samples)
    region_counts = {}
    for it in items:
        if it.get("sample"):
            continue
        region = it.get("region", "Unknown")
        region_counts[region] = region_counts.get(region, 0) + 1

    # Find regions/countries below minimum
    all_regions = set()
    for iso, c in countries_meta.items():
        all_regions.add(c.get("region", "Unknown"))
    # Also include regions from existing items
    for it in items:
        all_regions.add(it.get("region", "Unknown"))

    new_items = []
    for region in sorted(all_regions):
        count = region_counts.get(region, 0)
        if count < MIN_ITEMS_PER_COUNTRY:
            needed = MIN_ITEMS_PER_COUNTRY - count
            # Find a representative country for this region
            rep_country = None
            for iso, c in countries_meta.items():
                if c.get("region") == region:
                    rep_country = c
                    break
            for i in range(needed):
                new_items.append(generate_sample_item(rep_country, region, i))

    if new_items:
        items.extend(new_items)
        # Sort by date descending
        items.sort(key=lambda i: i.get("date") or "", reverse=True)
        feed_data["items"] = items

        out = "// Generated by fetch_feeds.py and seed_sample_data.py - do not edit by hand.\n"
        out += "window.FEED_DATA = " + json.dumps(feed_data, ensure_ascii=False, indent=1) + ";\n"
        FEED_JS.write_text(out, encoding="utf-8")
        print(f"Added {len(new_items)} sample items. Total items: {len(items)}")
    else:
        print("All regions already have 6+ items. No seeding needed.")

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())