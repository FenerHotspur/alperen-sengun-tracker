#!/usr/bin/env python3
"""
Alperen Şengün Tracker — Autonomous NBA Data & Operations Engine
Pipeline: FETCH -> NORMALIZE -> VALIDATE -> RECONCILE -> SAVE -> STATUS/LOG
Stdlib-only. Uses ESPN's public NBA athlete statistics endpoint (#4871144).
Never overwrites valid data/stats.json on network, parse, or validation errors.
"""
import datetime as dt
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "stats.json"
STATUS_PATH = ROOT / "data" / "update_status.json"
LOG_PATH = ROOT / "data" / "update_log.json"

# ESPN public athlete ID for Alperen Şengün
ATHLETE_ID = "4871144"
ESPN_STATS_URL = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{ATHLETE_ID}/stats"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; SengunIntelligenceBot/2.0)"}
MAX_LOG_ENTRIES = 30
TIMEOUT_SEC = 20
MAX_RETRIES = 2


def atomic_write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def fetch_json(url: str) -> dict:
    last_exc = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Fetch failed after {MAX_RETRIES + 1} attempts: {last_exc}")


def normalize_season_label(label: str) -> str:
    return (label or "").replace("-", "–").strip()


def validate_season_row(row: dict) -> None:
    gp = row.get("gp")
    if gp is not None and not (0 <= int(gp) <= 85):
        raise ValueError(f"Invalid GP value: {gp}")
    mpg = row.get("mpg")
    if mpg is not None and not (0 <= float(mpg) <= 48.5):
        raise ValueError(f"Invalid MPG value: {mpg}")
    for pct_key in ("fg_pct", "tp_pct", "ft_pct"):
        v = row.get(pct_key)
        if v is not None and not (0 <= float(v) <= 100):
            raise ValueError(f"Invalid {pct_key}: {v}")
    for stat_key, cap in (("ppg", 60), ("rpg", 30), ("apg", 25), ("spg", 10), ("bpg", 10)):
        v = row.get(stat_key)
        if v is not None and not (0 <= float(v) <= cap):
            raise ValueError(f"Invalid {stat_key}: {v}")


def validate_stats_schema(data: dict) -> None:
    for required in ("player", "current_season", "seasons", "records"):
        if required not in data:
            raise ValueError(f"Missing required key: {required}")
    if not isinstance(data["seasons"], list) or len(data["seasons"]) < 1:
        raise ValueError("seasons[] must be a non-empty list")
    if not isinstance(data["records"], list) or len(data["records"]) < 24:
        raise ValueError(f"Historical records integrity check failed (expected >= 24, got {len(data['records'])})")
    validate_season_row(data["current_season"])


def append_log(entry: dict) -> None:
    try:
        logs = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else []
        if not isinstance(logs, list):
            logs = []
    except Exception:
        logs = []
    logs.insert(0, entry)
    atomic_write_json(LOG_PATH, logs[:MAX_LOG_ENTRIES])


def dedupe_games(games: list) -> list:
    seen = set()
    out = []
    for g in games:
        key = g.get("id") or f"{g.get('date')}|{g.get('opponent')}|{g.get('competition')}"
        if key not in seen:
            seen.add(key)
            out.append(g)
    return out


def main() -> int:
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    validate_stats_schema(data)

    prev_status = {}
    if STATUS_PATH.exists():
        try:
            prev_status = json.loads(STATUS_PATH.read_text(encoding="utf-8"))
        except Exception:
            prev_status = {}

    status = {
        "overall_health": "degraded",
        "last_attempted_update": now_iso,
        "last_successful_update": prev_status.get("last_successful_update"),
        "current_season": data["current_season"].get("season", "2026–27"),
        "data_freshness": prev_status.get("data_freshness", "baseline_snapshot"),
        "games_processed": data["current_season"].get("gp", 0),
        "new_games_added": 0,
        "sources": {"espn_nba_api": "checking", "google_sports_data": "verified_baseline"},
        "last_error": None,
    }

    try:
        payload = fetch_json(ESPN_STATS_URL)
        categories = payload.get("categories", [])
        avg_cat = next((c for c in categories if c.get("name") == "averages"), None)
        if not avg_cat or not avg_cat.get("statistics"):
            raise ValueError("ESPN averages category missing from response")

        latest = avg_cat["statistics"][-1]
        labels = avg_cat.get("labels", [])
        vals = latest.get("stats", [])
        row = dict(zip(labels, vals))

        candidate = dict(data["current_season"])
        api_season = normalize_season_label(latest.get("season", {}).get("displayName", candidate.get("season", "")))
        if api_season:
            candidate["season"] = api_season

        field_map = [
            ("GP", "gp", True), ("GS", "gs", True), ("MIN", "mpg", False),
            ("PTS", "ppg", False), ("REB", "rpg", False), ("AST", "apg", False),
            ("STL", "spg", False), ("BLK", "bpg", False), ("TO", "tov_pg", False),
            ("FG%", "fg_pct", False), ("3P%", "tp_pct", False), ("FT%", "ft_pct", False),
        ]
        for k_src, k_dst, is_int in field_map:
            if k_src in row and row[k_src] not in (None, "", "--"):
                try:
                    val = float(row[k_src])
                    candidate[k_dst] = int(val) if is_int else round(val, 1)
                except ValueError:
                    pass

        validate_season_row(candidate)

        old_gp = data["current_season"].get("gp", 0) or 0
        new_gp = candidate.get("gp", 0) or 0
        changed = candidate != data["current_season"]

        # Only accept update if GP didn't regress unexpectedly for the same season
        same_season = normalize_season_label(candidate.get("season", "")) == normalize_season_label(data["current_season"].get("season", ""))
        if same_season and new_gp < old_gp:
            raise ValueError(f"Refusing regression in GP ({new_gp} < {old_gp}) for {api_season}")

        if changed:
            data["current_season"] = candidate
            seasons = data.get("seasons", [])
            if seasons and normalize_season_label(seasons[-1].get("season", "")) == normalize_season_label(candidate.get("season", "")):
                seasons[-1].update({
                    k: candidate[k]
                    for k in ("gp", "gs", "mpg", "ppg", "rpg", "apg", "spg", "bpg", "fg_pct", "tp_pct", "ft_pct")
                    if k in candidate
                })
            if "recent_games" in data:
                data["recent_games"] = dedupe_games(data["recent_games"])
            data["last_updated"] = today
            validate_stats_schema(data)
            atomic_write_json(DATA_PATH, data)
            print(f"Updated stats from ESPN for {candidate['season']} ({new_gp} GP) on {today}.")
        else:
            print("No new verified stat changes; data/stats.json preserved intact.")

        delta = max(0, new_gp - old_gp) if same_season else new_gp
        status.update({
            "overall_health": "healthy",
            "last_successful_update": now_iso,
            "current_season": data["current_season"].get("season", "2026–27"),
            "data_freshness": "fresh",
            "games_processed": data["current_season"].get("gp", 0),
            "new_games_added": delta,
            "sources": {"espn_nba_api": "ok", "google_sports_data": "verified_baseline"},
            "last_error": None,
        })
        atomic_write_json(STATUS_PATH, status)
        append_log({
            "timestamp": now_iso,
            "status": "updated" if changed else "unchanged",
            "games_processed": status["games_processed"],
            "new_records": delta,
            "message": f"ESPN sync succeeded ({status['games_processed']} GP, {'updated' if changed else 'no changes'})."
        })
        return 0

    except Exception as exc:
        print(f"Warning: live fetch/validation failed ({exc}); preserving existing data/stats.json.")
        status.update({
            "overall_health": "degraded",
            "sources": {"espn_nba_api": "error", "google_sports_data": "verified_baseline"},
            "last_error": str(exc)[:240],
        })
        atomic_write_json(STATUS_PATH, status)
        append_log({
            "timestamp": now_iso,
            "status": "error",
            "games_processed": status["games_processed"],
            "new_records": 0,
            "message": f"Preserved data/stats.json intact after error: {str(exc)[:180]}"
        })
        return 0


if __name__ == "__main__":
    sys.exit(main())
