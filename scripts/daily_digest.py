#!/usr/bin/env python3
"""Generate deterministic daily basketball digest from verified local JSON archives.

Never invents live statistics or unverified historical claims.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    now = dt.datetime.now(dt.timezone.utc)
    day_of_year = now.timetuple().tm_yday

    archive = json.loads((ROOT / "data" / "humanity_archive.json").read_text(encoding="utf-8"))
    stats = json.loads((ROOT / "data" / "stats.json").read_text(encoding="utf-8"))

    profiles = archive.get("profiles", [])
    timeline = archive.get("timeline", [])
    featured = profiles[day_of_year % len(profiles)] if profiles else None
    milestone = timeline[day_of_year % len(timeline)] if timeline else None

    recent_games = stats.get("recent_games", [])
    latest_game = recent_games[0] if recent_games else None

    digest = {
        "schema_version": "1.0",
        "generated_at": now.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "utc_date": now.date().isoformat(),
        "utc_day_of_year": day_of_year,
        "source_policy": "Derived solely from verified repository archives (data/humanity_archive.json and data/stats.json). No fabricated live stats.",
        "forgotten_legend_of_the_day": {
            "id": featured.get("id"),
            "name": featured.get("name"),
            "collection": featured.get("collection"),
            "period": featured.get("period"),
            "role": featured.get("role"),
            "source_url": featured.get("source_url"),
            "why_en": featured.get("why_en"),
            "why_tr": featured.get("why_tr"),
        } if featured else None,
        "history_milestone_of_the_day": milestone,
        "alperen_latest_verified": {
            "stats_updated_at": stats.get("updated_at") or stats.get("last_updated") or "unknown",
            "latest_game": latest_game,
        },
    }

    out = ROOT / "data" / "daily_digest.json"
    out.write_text(json.dumps(digest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK daily_digest.json generated for {digest['utc_date']} (featured: {featured['name'] if featured else 'none'})")


if __name__ == "__main__":
    main()
