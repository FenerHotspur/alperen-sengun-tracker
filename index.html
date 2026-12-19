#!/usr/bin/env python3
"""
Safely updates Alperen Sengun's current-season NBA statistics in data/stats.json
using ESPN's public athlete statistics endpoint (athlete ID: 4871144).

Design guarantees:
- Standard library only (zero external dependencies, no secrets/API keys).
- Preserves all historical seasons, player metadata, and curated records.
- Strict schema and numeric range validation before any write.
- Atomic file replacement (temp file in same directory + os.replace).
- Updates last_updated only when at least one statistic actually changes.
- Graceful failure: never overwrites valid data with incomplete/invalid responses.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "stats.json"

ESPN_ATHLETE_ID = "4871144"
ESPN_STATS_URL = (
    f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/"
    f"athletes/{ESPN_ATHLETE_ID}/stats"
)
REQUEST_TIMEOUT_SECONDS = 20
USER_AGENT = "Mozilla/5.0 (compatible; AlperenSengunStatsTracker/1.0)"

REQUIRED_TOP_KEYS = ("player", "last_updated", "current_season", "seasons", "records")
STAT_FIELD_MAP = (
    ("GP", "gp", int),
    ("GS", "gs", int),
    ("MIN", "mpg", float),
    ("PTS", "ppg", float),
    ("REB", "rpg", float),
    ("AST", "apg", float),
    ("STL", "spg", float),
    ("BLK", "bpg", float),
    ("FG%", "fg_pct", float),
    ("3P%", "tp_pct", float),
    ("FT%", "ft_pct", float),
)

# Conservative sanity bounds for NBA regular-season per-game/season stats
STAT_BOUNDS: dict[str, tuple[float, float]] = {
    "gp": (1, 82),
    "gs": (0, 82),
    "mpg": (0.0, 48.0),
    "ppg": (0.0, 60.0),
    "rpg": (0.0, 30.0),
    "apg": (0.0, 20.0),
    "spg": (0.0, 6.0),
    "bpg": (0.0, 6.0),
    "fg_pct": (0.0, 100.0),
    "tp_pct": (0.0, 100.0),
    "ft_pct": (0.0, 100.0),
}


def normalize_season(label: str) -> str:
    """Normalize season strings (e.g., '2026-27' and '2026–27') for matching."""
    return label.strip().replace("\u2013", "-").replace("\u2014", "-")


def fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
        if resp.status != 200:
            raise ValueError(f"Unexpected HTTP status: {resp.status}")
        raw = resp.read().decode("utf-8")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise ValueError("API payload is not a JSON object.")
    return payload


def validate_existing_schema(data: dict[str, Any]) -> None:
    for key in REQUIRED_TOP_KEYS:
        if key not in data:
            raise ValueError(f"Missing required top-level key in stats.json: {key}")
    if not isinstance(data["current_season"], dict):
        raise ValueError("current_season must be a JSON object.")
    if not isinstance(data["seasons"], list) or not data["seasons"]:
        raise ValueError("seasons must be a non-empty JSON list.")
    if not isinstance(data["records"], list):
        raise ValueError("records must be a JSON list.")


def extract_latest_averages(payload: dict[str, Any]) -> tuple[str | None, dict[str, int | float]]:
    categories = payload.get("categories")
    if not isinstance(categories, list):
        raise ValueError("Missing 'categories' list in ESPN response.")

    avg_cat = next(
        (c for c in categories if isinstance(c, dict) and c.get("name") == "averages"),
        None,
    )
    if not avg_cat:
        raise ValueError("Missing 'averages' category in ESPN response.")

    labels = avg_cat.get("labels")
    statistics = avg_cat.get("statistics")
    if not isinstance(labels, list) or not isinstance(statistics, list) or not statistics:
        raise ValueError("Incomplete 'averages' labels or statistics in ESPN response.")

    latest = statistics[-1]
    if not isinstance(latest, dict) or not isinstance(latest.get("stats"), list):
        raise ValueError("Latest season entry is malformed.")

    raw_row = dict(zip(labels, latest["stats"]))
    season_info = latest.get("season", {})
    season_name = season_info.get("displayName") if isinstance(season_info, dict) else None

    parsed: dict[str, int | float] = {}
    for src_key, dst_key, cast_type in STAT_FIELD_MAP:
        if src_key not in raw_row:
            continue
        raw_val = raw_row[src_key]
        if raw_val in (None, "", "--"):
            continue
        num = float(str(raw_val).replace(",", "").strip())
        low, high = STAT_BOUNDS[dst_key]
        if not (low <= num <= high):
            raise ValueError(f"Out-of-bounds value for {dst_key}: {num} (expected {low}..{high})")
        parsed[dst_key] = int(round(num)) if cast_type is int else round(num, 1)

    if len(parsed) < 8:
        raise ValueError(f"Incomplete stat row parsed (only {len(parsed)} fields); aborting update.")
    if "gp" in parsed and "gs" in parsed and parsed["gs"] > parsed["gp"]:
        raise ValueError(f"Invalid games started ({parsed['gs']}) > games played ({parsed['gp']}).")

    return (str(season_name).strip() if season_name else None), parsed


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    serialized = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    # Verify round-trip JSON validity before touching the target file
    json.loads(serialized)

    fd, tmp_name = tempfile.mkstemp(prefix=".stats_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            tmp_file.write(serialized)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def main() -> int:
    if not DATA_PATH.exists():
        print(f"ERROR: {DATA_PATH} not found.", file=sys.stderr)
        return 1

    try:
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        validate_existing_schema(data)
    except Exception as exc:
        print(f"ERROR: Existing stats.json failed validation: {exc}", file=sys.stderr)
        return 1

    try:
        payload = fetch_json(ESPN_STATS_URL)
        season_name, parsed = extract_latest_averages(payload)
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"WARNING: Live fetch/validation skipped ({exc}); existing data/stats.json preserved.")
        return 0

    cur = data["current_season"]
    changed = False

    if season_name:
        display_season = season_name.replace("-", "\u2013")
        if cur.get("season") != display_season:
            cur["season"] = display_season
            changed = True

    for key, new_val in parsed.items():
        if cur.get(key) != new_val:
            cur[key] = new_val
            changed = True

    # Sync only the matching season row in seasons[]; never overwrite historical seasons
    target_norm = normalize_season(str(cur.get("season", "")))
    season_keys = ("gp", "gs", "mpg", "ppg", "rpg", "apg", "spg", "bpg", "fg_pct", "tp_pct", "ft_pct")
    matching_row = next(
        (row for row in data["seasons"] if normalize_season(str(row.get("season", ""))) == target_norm),
        None,
    )
    if matching_row is not None:
        for key in season_keys:
            if key in parsed and matching_row.get(key) != parsed[key]:
                matching_row[key] = parsed[key]
                changed = True
    elif season_name and all(k in parsed for k in season_keys):
        new_row: dict[str, Any] = {"season": cur["season"]}
        for key in season_keys:
            new_row[key] = parsed[key]
        data["seasons"].append(new_row)
        changed = True

    if not changed:
        print("No statistical changes detected; data/stats.json left unchanged.")
        return 0

    data["last_updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    validate_existing_schema(data)
    atomic_write_json(DATA_PATH, data)
    print(f"Updated data/stats.json for {cur.get('season')} (snapshot {data['last_updated']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
