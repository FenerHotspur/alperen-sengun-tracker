#!/usr/bin/env python3
"""Refresh data/schedule.json (upcoming Rockets games) from ESPN's public team schedule.

Keeps the stored file on any network or parse error, and never writes an empty list over
known games. Times are UTC; the page converts them to the visitor's own time zone.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from typing import Any

from update_stats import ROOT, atomic_write_json, fetch_json

PATH = ROOT / "data" / "schedule.json"
URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/hou/schedule"
TEAM = "HOU"


def parse_schedule(payload: dict[str, Any], now: dt.datetime) -> list[dict[str, Any]]:
    games: dict[str, dict[str, Any]] = {}
    for ev in payload.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        sides = {c.get("homeAway"): c.get("team", {}) for c in comp.get("competitors", [])}
        home, away = sides.get("home"), sides.get("away")
        if not home or not away or not ev.get("date"):
            continue
        tip = dt.datetime.fromisoformat(ev["date"].replace("Z", "+00:00"))
        if tip < now - dt.timedelta(hours=4):
            continue
        is_home = home.get("abbreviation") == TEAM
        opp = away if is_home else home
        if TEAM not in (home.get("abbreviation"), away.get("abbreviation")) or not opp.get("displayName"):
            continue
        row = {
            "tipoff": tip.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "opponent": opp["displayName"],
            "abbr": opp.get("abbreviation", ""),
            "home": is_home,
        }
        if comp.get("timeValid", ev.get("timeValid")) is False:
            row["time_tbd"] = True
        games[row["tipoff"]] = row
    return [games[k] for k in sorted(games)]


def main() -> int:
    now = dt.datetime.now(dt.timezone.utc)
    stored = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {"games": []}
    try:
        games = parse_schedule(fetch_json(URL), now)
        if not games:
            raise ValueError("no upcoming games in payload")
    except Exception as exc:  # keep the last good file
        print(f"Schedule not refreshed ({exc}); keeping {len(stored['games'])} stored games.")
        return 0
    if games != stored["games"]:
        atomic_write_json(PATH, {"source": "ESPN public team schedule", "updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "games": games})
    print(f"{len(games)} upcoming games.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
