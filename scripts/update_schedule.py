#!/usr/bin/env python3
"""Refresh data/schedule.json (upcoming Rockets games) from the NBA's public schedule file, with ESPN as backup.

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
NBA_URL = "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json"
TEAM = "HOU"


def parse_nba(payload: dict[str, Any], now: dt.datetime) -> list[dict[str, Any]]:
    games: dict[str, dict[str, Any]] = {}
    for day in payload["leagueSchedule"]["gameDates"]:
        for g in day.get("games", []):
            home, away = g.get("homeTeam") or {}, g.get("awayTeam") or {}
            if TEAM not in (home.get("teamTricode"), away.get("teamTricode")) or not g.get("gameDateTimeUTC"):
                continue
            tip = dt.datetime.fromisoformat(g["gameDateTimeUTC"].replace("Z", "+00:00"))
            is_home = home.get("teamTricode") == TEAM
            opp = away if is_home else home
            if tip < now - dt.timedelta(hours=4) or not opp.get("teamName"):
                continue
            row = {
                "tipoff": tip.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "opponent": f"{opp.get('teamCity', '')} {opp['teamName']}".strip(),
                "abbr": opp.get("teamTricode", ""),
                "home": is_home,
            }
            if "TBD" in str(g.get("gameStatusText", "")).upper():
                row["time_tbd"] = True
            games[row["tipoff"]] = row
    return [games[k] for k in sorted(games)]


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
    games: list[dict[str, Any]] = []
    source = ""
    for source, url, parse in (("NBA public schedule", NBA_URL, parse_nba), ("ESPN public team schedule", URL, parse_schedule)):
        try:
            games = parse(fetch_json(url), now)
        except Exception as exc:  # try the next source, then keep the last good file
            print(f"{source}: {exc}")
        if games:
            break
    if not games:
        print(f"Schedule not refreshed; keeping {len(stored['games'])} stored games.")
        return 0
    if games != stored["games"]:
        atomic_write_json(PATH, {"source": source, "updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "games": games})
    print(f"{len(games)} upcoming games from {source}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
