#!/usr/bin/env python3
"""
Alperen Şengün Tracker — Autonomous NBA Data & Operations Engine
Pipeline: FETCH -> NORMALIZE -> VALIDATE -> RECONCILE -> SAVE -> STATUS/LOG
Stdlib-only. Uses ESPN's public NBA athlete endpoints (#4871144):
  - /stats   (career & season averages)
  - /gamelog (game-by-game scores, minutes, PTS, REB, AST, STL, BLK, shooting)
Never overwrites valid data/stats.json on network, parse, or validation errors.
"""
from __future__ import annotations

import copy
import datetime as dt
import gzip
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "stats.json"
STATUS_PATH = ROOT / "data" / "update_status.json"
LOG_PATH = ROOT / "data" / "update_log.json"

ATHLETE_ID = "4871144"
ESPN_STATS_URL = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{ATHLETE_ID}/stats"
ESPN_GAMELOG_URL = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{ATHLETE_ID}/gamelog"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SengunIntelligenceBot/2.1)",
    "Accept": "application/json",
    "Accept-Encoding": "gzip",
}
MAX_LOG_ENTRIES = 30
TIMEOUT_SEC = 25
MAX_RETRIES = 3
MAX_RECENT_GAMES = 85  # Full regular season + NBA Cup final; a lower cap re-counts trimmed games as new


def atomic_write_json(path: Path, payload: Any) -> None:
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    json.loads(serialized)  # Verify round-trip integrity before replacing
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(serialized)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def fetch_json(url: str) -> dict[str, Any]:
    last_exc: Exception | None = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
                raw = resp.read()
                if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                parsed = json.loads(raw.decode("utf-8"))
                if not isinstance(parsed, dict):
                    raise ValueError("Unexpected non-object JSON payload")
                return parsed
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                time.sleep(min(8, 2 ** attempt))
    raise RuntimeError(f"Fetch failed after {MAX_RETRIES + 1} attempts for {url}: {last_exc}")


def normalize_season_label(label: str) -> str:
    return (label or "").replace("-", "–").strip()


def parse_pair(val: str | None) -> tuple[int | None, int | None]:
    if not val or "-" not in str(val):
        return None, None
    parts = str(val).split("-", 1)
    try:
        return int(float(parts[0])), int(float(parts[1]))
    except ValueError:
        return None, None


def to_int(val: Any) -> int | None:
    if val in (None, "", "--"):
        return None
    try:
        return int(float(str(val)))
    except ValueError:
        return None


def to_float(val: Any) -> float | None:
    if val in (None, "", "--"):
        return None
    try:
        return float(str(val))
    except ValueError:
        return None


def validate_season_row(row: dict[str, Any]) -> None:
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


def validate_game_row(g: dict[str, Any]) -> None:
    if not g.get("date") or not g.get("opponent"):
        raise ValueError(f"Game row missing date or opponent: {g}")
    if g.get("min") is not None and not (0 <= int(g["min"]) <= 70):
        raise ValueError(f"Invalid game minutes {g['min']} on {g['date']}")
    if g.get("pts") is not None and not (0 <= int(g["pts"]) <= 100):
        raise ValueError(f"Invalid game pts {g['pts']} on {g['date']}")
    if g.get("reb") is not None and not (0 <= int(g["reb"]) <= 55):
        raise ValueError(f"Invalid game reb {g['reb']} on {g['date']}")
    if g.get("ast") is not None and not (0 <= int(g["ast"]) <= 35):
        raise ValueError(f"Invalid game ast {g['ast']} on {g['date']}")


def validate_stats_schema(data: dict[str, Any]) -> None:
    for required in ("player", "current_season", "seasons", "records"):
        if required not in data:
            raise ValueError(f"Missing required key: {required}")
    if not isinstance(data["seasons"], list) or len(data["seasons"]) < 1:
        raise ValueError("seasons[] must be a non-empty list")
    if not isinstance(data["records"], list) or len(data["records"]) < 24:
        raise ValueError(f"Historical records integrity check failed (expected >= 24, got {len(data['records'])})")
    validate_season_row(data["current_season"])
    for g in data.get("recent_games", []):
        validate_game_row(g)


def format_score(meta: dict[str, Any]) -> str | None:
    res = (meta.get("gameResult") or "").strip().upper()
    home_score = meta.get("homeTeamScore")
    away_score = meta.get("awayTeamScore")
    home_team_id = str(meta.get("homeTeamId", ""))
    my_team_id = str(meta.get("team", {}).get("id", "10"))
    if home_score is not None and away_score is not None:
        if my_team_id == home_team_id:
            score_str = f"{home_score}–{away_score}"
        else:
            score_str = f"{away_score}–{home_score}"
        return f"{res} {score_str}".strip() if res else score_str
    raw_score = meta.get("score")
    if raw_score:
        score_str = str(raw_score).replace("-", "–")
        return f"{res} {score_str}".strip() if res else score_str
    return None


def parse_gamelog_games(gl_payload: dict[str, Any]) -> list[dict[str, Any]]:
    labels = gl_payload.get("labels", [])
    events_meta = gl_payload.get("events", {})
    season_types = gl_payload.get("seasonTypes", [])
    games: list[dict[str, Any]] = []

    for st in season_types:
        st_name = str(st.get("displayName", "")).lower()
        # Focus on regular season / in-season cup games; skip preseason
        if "preseason" in st_name:
            continue
        for cat in st.get("categories", []):
            if str(cat.get("type", "")).lower() == "preseason":
                continue
            for ev_entry in cat.get("events", []):
                ev_id = str(ev_entry.get("eventId", ""))
                meta = events_meta.get(ev_id, {})
                if not meta:
                    continue
                vals = ev_entry.get("stats", [])
                mapped = dict(zip(labels, vals))
                game_date = str(meta.get("gameDate", ""))[:10]
                opp = meta.get("opponent", {}) or {}
                opp_name = opp.get("displayName", "Unknown")
                opp_abbr = opp.get("abbreviation", "OPP")
                at_vs = meta.get("atVs", "")
                is_home = at_vs == "vs"

                fgm, fga = parse_pair(mapped.get("FG"))
                tpm, tpa = parse_pair(mapped.get("3PT"))
                ftm, fta = parse_pair(mapped.get("FT"))
                mins = to_int(mapped.get("MIN"))
                pts = to_int(mapped.get("PTS"))
                reb = to_int(mapped.get("REB"))
                ast = to_int(mapped.get("AST"))
                stl = to_int(mapped.get("STL"))
                blk = to_int(mapped.get("BLK"))
                tov = to_int(mapped.get("TO"))
                fg_pct = to_float(mapped.get("FG%"))

                eff = None
                if None not in (pts, reb, ast, stl, blk, tov, fgm, fga, ftm, fta):
                    eff = pts + reb + ast + stl + blk - (fga - fgm) - (fta - ftm) - tov

                game_row: dict[str, Any] = {
                    "id": f"{game_date}-{opp_abbr}",
                    "espn_event_id": ev_id,
                    "date": game_date,
                    "opponent": opp_name,
                    "home": is_home,
                    "competition": "NBA",
                    "score": format_score(meta),
                    "dnp": mins is None or mins == 0,
                    "min": mins if mins is not None else 0,
                    "pts": pts,
                    "reb": reb,
                    "oreb": None,
                    "dreb": None,
                    "ast": ast,
                    "stl": stl,
                    "blk": blk,
                    "tov": tov,
                    "fgm": fgm,
                    "fga": fga,
                    "fg_pct": round(fg_pct, 1) if fg_pct is not None else None,
                    "tpm": tpm,
                    "tpa": tpa,
                    "ftm": ftm,
                    "fta": fta,
                    "pm": None,
                    "eff": eff,
                }
                validate_game_row(game_row)
                games.append(game_row)

    # Deduplicate by espn_event_id or date+opponent, newest first
    seen: set[str] = set()
    unique_games: list[dict[str, Any]] = []
    for g in sorted(games, key=lambda x: x["date"], reverse=True):
        key = g.get("espn_event_id") or f"{g['date']}|{g['opponent']}"
        if key not in seen:
            seen.add(key)
            unique_games.append(g)
    return unique_games


def _days_apart(a: Any, b: Any) -> int | None:
    try:
        return abs((dt.date.fromisoformat(str(a)) - dt.date.fromisoformat(str(b))).days)
    except ValueError:
        return None


def match_legacy_games(
    legacy: list[dict[str, Any]], fetched: list[dict[str, Any]]
) -> dict[int, dict[str, Any]]:
    """Pair rows lacking an espn_event_id with ESPN games: same opponent, exact date first, then +/-1 day.

    Legacy rows may carry the Türkiye (TRT) date while ESPN reports the previous day.
    Returns {index in fetched: legacy row}; each row and each game is used at most once.
    """
    pairs: dict[int, dict[str, Any]] = {}
    used: set[int] = set()
    for tolerance in (0, 1):
        for idx, fg in enumerate(fetched):
            if idx in pairs:
                continue
            for li, lg in enumerate(legacy):
                if li in used or str(lg.get("opponent", "")).lower() != fg["opponent"].lower():
                    continue
                # A DNP row on a neighbouring date is a different game from one he played in
                if tolerance and bool(lg.get("dnp")) != bool(fg.get("dnp")):
                    continue
                if _days_apart(lg.get("date"), fg["date"]) == tolerance:
                    pairs[idx] = lg
                    used.add(li)
                    break
    return pairs


def merge_recent_games(existing: list[dict[str, Any]], fetched: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int, int]:
    """Merge fetched gamelog entries into existing recent_games, preserving enriched fields (oreb, dreb, pm, competition).

    Returns (games, new_count, updated_count). new_count only covers games later than the
    newest stored one; older games that were missing are backfilled without counting as new.
    """
    by_id = {str(g["espn_event_id"]): g for g in existing if g.get("espn_event_id")}
    legacy = [g for g in existing if not g.get("espn_event_id")]
    legacy_match = match_legacy_games(legacy, fetched)
    newest_existing = max((str(g.get("date", "")) for g in existing), default="")

    new_count = 0
    updated_count = 0
    merged: list[dict[str, Any]] = []
    consumed: set[int] = set()

    for idx, fg in enumerate(fetched):
        tracked = by_id.get(str(fg.get("espn_event_id") or ""))
        old = legacy_match.get(idx)
        base = tracked or old
        if base is None:
            if fg["date"] > newest_existing:
                new_count += 1
            merged.append(fg)
            continue

        combined = dict(base)
        if tracked is not None:
            consumed.add(id(tracked))
        if old is not None:
            consumed.add(id(old))
            # Absorb the legacy duplicate: keep only values the ESPN row does not have
            for k, v in old.items():
                if combined.get(k) is None and v is not None:
                    combined[k] = v
        # Update core box-score & metadata fields while preserving non-null enriched fields
        for k in ("id", "espn_event_id", "date", "score", "min", "pts", "reb", "ast", "stl", "blk", "tov", "fgm", "fga", "fg_pct", "tpm", "tpa", "ftm", "fta"):
            if fg.get(k) is not None and (k != "score" or fg.get(k)):
                combined[k] = fg[k]
        if combined.get("eff") is None and fg.get("eff") is not None:
            combined["eff"] = fg["eff"]
        if fg.get("dnp") is False:
            combined["dnp"] = False
        if combined != base:
            updated_count += 1
        merged.append(combined)

    # Preserve any other existing games (e.g., DNP records not returned in ESPN gamelog)
    merged.extend(g for g in existing if id(g) not in consumed)

    merged.sort(key=lambda x: str(x.get("date", "")), reverse=True)
    return merged[:MAX_RECENT_GAMES], new_count, updated_count


def recompute_totals_from_gamelog(candidate: dict[str, Any], gamelog_games: list[dict[str, Any]]) -> None:
    played = [g for g in gamelog_games if not g.get("dnp") and g.get("min", 0) > 0]
    if not played:
        return
    gp = len(played)
    min_total = sum(g["min"] for g in played)
    pts_total = sum(g["pts"] or 0 for g in played)
    reb_total = sum(g["reb"] or 0 for g in played)
    ast_total = sum(g["ast"] or 0 for g in played)
    stl_total = sum(g["stl"] or 0 for g in played)
    blk_total = sum(g["blk"] or 0 for g in played)
    tov_total = sum(g["tov"] or 0 for g in played)
    fgm = sum(g["fgm"] or 0 for g in played)
    fga = sum(g["fga"] or 0 for g in played)
    tpm = sum(g["tpm"] or 0 for g in played)
    tpa = sum(g["tpa"] or 0 for g in played)
    ftm = sum(g["ftm"] or 0 for g in played)
    fta = sum(g["fta"] or 0 for g in played)

    candidate["gp"] = gp
    candidate["gs"] = max(int(candidate.get("gs") or gp), gp) if int(candidate.get("gs") or 0) == int(candidate.get("gp") or 0) else candidate.get("gs", gp)
    candidate["min_total"] = min_total
    candidate["pts_total"] = pts_total
    candidate["reb_total"] = reb_total
    candidate["ast_total"] = ast_total
    candidate["stl_total"] = stl_total
    candidate["blk_total"] = blk_total
    candidate["tov_total"] = tov_total
    candidate["fgm"] = fgm
    candidate["fga"] = fga
    candidate["two_pm"] = fgm - tpm
    candidate["two_pa"] = fga - tpa
    candidate["tpm"] = tpm
    candidate["tpa"] = tpa
    candidate["ftm"] = ftm
    candidate["fta_est"] = fta

    candidate["mpg"] = round(min_total / gp, 1)
    candidate["ppg"] = round(pts_total / gp, 1)
    candidate["rpg"] = round(reb_total / gp, 1)
    candidate["apg"] = round(ast_total / gp, 1)
    candidate["spg"] = round(stl_total / gp, 1)
    candidate["bpg"] = round(blk_total / gp, 1)
    candidate["tov_pg"] = round(tov_total / gp, 1)
    if fga > 0:
        candidate["fg_pct"] = round(fgm / fga * 100, 1)
        candidate["efg_pct"] = round((fgm + 0.5 * tpm) / fga * 100, 1)
    if fga - tpa > 0:
        candidate["two_pct"] = round((fgm - tpm) / (fga - tpa) * 100, 1)
    if tpa > 0:
        candidate["tp_pct"] = round(tpm / tpa * 100, 1)
    if fta > 0:
        candidate["ft_pct"] = round(ftm / fta * 100, 1)
    if fga + 0.44 * fta > 0:
        candidate["ts_pct"] = round(pts_total / (2 * (fga + 0.44 * fta)) * 100, 1)
    if tov_total > 0:
        candidate["ast_to_ratio"] = round(ast_total / tov_total, 2)


BOX_KEYS = ("pts", "reb", "ast", "stl", "blk")
PREV_THROUGH = "2025–26"


def count_tens(game: dict[str, Any]) -> int:
    return sum(1 for k in BOX_KEYS if (game.get(k) or 0) >= 10)


def derive_from_gamelog(data: dict[str, Any]) -> None:
    """Recompute every figure that follows from the game log, so nothing can lag behind it.

    Covers season double-/triple-doubles, career totals and the Şengün row of the comparison.
    `career_base` holds the totals of all completed seasons. It is taken once from the verified
    career totals minus the season totals of the same games, then rolled forward on a new season.
    """
    cs = data["current_season"]
    season = normalize_season_label(cs.get("season", ""))
    played = [g for g in data.get("recent_games", []) if not g.get("dnp") and (g.get("min") or 0) > 0]
    gp = int(cs.get("gp") or 0)
    if not played or len(played) != gp:
        print(f"Derive skipped: {len(played)} logged games vs {gp} GP.")
        return

    totals = {"gp": gp, "gs": int(cs.get("gs") or 0), "pts": cs["pts_total"], "reb": cs["reb_total"],
              "ast": cs["ast_total"], "stl": cs["stl_total"], "blk": cs["blk_total"], "minutes": cs["min_total"]}
    season_dd = sum(1 for g in played if count_tens(g) >= 2)
    season_td = sum(1 for g in played if count_tens(g) >= 3)
    career = data["career_totals_nba"]
    base = data.get("career_base")

    if base is None:
        # Verified career totals were captured after the first career.gp - 358 games of 2026–27
        done = sum(int(s["gp"]) for s in data["seasons"] if normalize_season_label(s["season"]) != season)
        first = sorted(played, key=lambda g: g["date"])[: int(career["gp"]) - done]
        base = {"through": PREV_THROUGH, "gp": done, "gs": int(career["gs"]) - len(first)}
        for k in BOX_KEYS:
            base[k] = int(career[k]) - sum(g[k] or 0 for g in first)
        base["minutes"] = int(career["minutes"]) - sum(g["min"] for g in first)
        # The verified record of 2026-11-26 is his 15th NBA triple-double
        base["triple_doubles"] = 15 - sum(1 for g in played if count_tens(g) >= 3 and g["date"] <= "2026-11-26")
        base["season_in_progress"] = season
    elif base.get("season_in_progress") != season:
        last = data.get("season_totals_last") or {}
        if last.get("season") != base.get("season_in_progress"):
            print("Derive skipped: previous season totals missing.")
            return
        for k in ("gp", "gs", *BOX_KEYS, "minutes", "triple_doubles"):
            base[k] += last[k]
        base["through"], base["season_in_progress"] = last["season"], season
    data["career_base"] = base

    cs["double_doubles"], cs["triple_doubles_season"] = season_dd, season_td
    data["season_totals_last"] = {"season": season, **totals, "triple_doubles": season_td}
    for k, v in totals.items():
        career[k] = base[k] + v
    career["triple_doubles"] = base["triple_doubles"] + season_td
    career["seasons"] = len(data["seasons"])
    career["source"] = f"Completed seasons through {base['through']} + {season} game log"
    data["player"]["triple_doubles_nba"] = career["triple_doubles"]
    # Figures no automated source refreshes: drop them instead of publishing stale values
    for k in ("plus_minus_total", "plus_minus_pg", "oreb_pg", "dreb_pg", "oreb_total", "dreb_total",
              "efficiency_total", "eff_per_game", "pf_total", "tech_fouls"):
        cs.pop(k, None)
    data.pop("player_card_estimate", None)
    data.pop("shot_chart_meta", None)

    for row in data.get("comparison_players", []):
        if row.get("name") == data["player"]["name"]:
            for k in ("gp", "mpg", "ppg", "rpg", "apg", "spg", "bpg", "fg_pct", "tp_pct", "ft_pct", "ts_pct"):
                row[k] = cs.get(k)
            row["tov"] = cs.get("tov_pg")
            row["source"] = "ESPN game log"


def append_log(entry: dict[str, Any]) -> None:
    try:
        logs = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else []
        if not isinstance(logs, list):
            logs = []
    except Exception:
        logs = []
    logs.insert(0, entry)
    atomic_write_json(LOG_PATH, logs[:MAX_LOG_ENTRIES])


def main() -> int:
    simulate_failure = "--simulate-failure" in sys.argv
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    original = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    validate_stats_schema(original)
    working = copy.deepcopy(original)

    if "--derive-only" in sys.argv:
        derive_from_gamelog(working)
        validate_stats_schema(working)
        if working != original:
            atomic_write_json(DATA_PATH, working)
        print("Derived figures recomputed from the stored game log.")
        return 0

    prev_status: dict[str, Any] = {}
    if STATUS_PATH.exists():
        try:
            prev_status = json.loads(STATUS_PATH.read_text(encoding="utf-8"))
        except Exception:
            prev_status = {}

    status: dict[str, Any] = {
        "overall_health": "degraded",
        "last_attempted_update": now_iso,
        "last_successful_update": prev_status.get("last_successful_update"),
        "current_season": working["current_season"].get("season", "2026–27"),
        "data_freshness": prev_status.get("data_freshness", "baseline_snapshot"),
        "games_processed": working["current_season"].get("gp", 0),
        "new_games_added": 0,
        "games_enriched": 0,
        "sources": {
            "espn_nba_stats": "checking",
            "espn_nba_gamelog": "checking",
            "google_sports_data": "verified_baseline",
        },
        "last_error": None,
    }

    try:
        if simulate_failure:
            raise RuntimeError("Simulated API outage for historical preservation test")

        # 1) Fetch season averages from ESPN /stats
        stats_gp = 0
        stats_ok = False
        stats_row: dict[str, Any] = {}
        api_season = normalize_season_label(working["current_season"].get("season", ""))
        try:
            stats_payload = fetch_json(ESPN_STATS_URL)
            avg_cat = next((c for c in stats_payload.get("categories", []) if c.get("name") == "averages"), None)
            if avg_cat and avg_cat.get("statistics"):
                latest = avg_cat["statistics"][-1]
                labels = avg_cat.get("labels", [])
                stats_row = dict(zip(labels, latest.get("stats", [])))
                api_season = normalize_season_label(latest.get("season", {}).get("displayName", api_season))
                stats_gp = to_int(stats_row.get("GP")) or 0
                stats_ok = True
                status["sources"]["espn_nba_stats"] = "ok"
            else:
                status["sources"]["espn_nba_stats"] = "empty"
        except Exception as exc:
            status["sources"]["espn_nba_stats"] = f"error: {str(exc)[:100]}"

        # 2) Fetch game-by-game box scores from ESPN /gamelog
        gamelog_games: list[dict[str, Any]] = []
        gamelog_ok = False
        try:
            gl_payload = fetch_json(ESPN_GAMELOG_URL)
            gamelog_games = parse_gamelog_games(gl_payload)
            if gamelog_games:
                gamelog_ok = True
                status["sources"]["espn_nba_gamelog"] = "ok"
            else:
                status["sources"]["espn_nba_gamelog"] = "empty"
        except Exception as exc:
            status["sources"]["espn_nba_gamelog"] = f"error: {str(exc)[:100]}"

        if not stats_ok and not gamelog_ok:
            raise RuntimeError("Both ESPN /stats and /gamelog endpoints failed or returned empty data")

        old_gp = int(working["current_season"].get("gp") or 0)
        candidate = copy.deepcopy(working["current_season"])
        if api_season:
            candidate["season"] = api_season

        new_games_added = 0
        games_enriched = 0
        if gamelog_ok:
            merged_games, new_games_added, games_enriched = merge_recent_games(
                working.get("recent_games", []), gamelog_games
            )
            working["recent_games"] = merged_games

        # Reconcile current_season: prefer /gamelog totals whenever /gamelog has >= GP as /stats
        played_gamelog = [g for g in gamelog_games if not g.get("dnp") and g.get("min", 0) > 0]
        if gamelog_ok and len(played_gamelog) >= max(old_gp, stats_gp):
            recompute_totals_from_gamelog(candidate, gamelog_games)
        elif stats_ok and stats_gp >= old_gp:
            field_map = [
                ("GP", "gp", True), ("GS", "gs", True), ("MIN", "mpg", False),
                ("PTS", "ppg", False), ("REB", "rpg", False), ("AST", "apg", False),
                ("STL", "spg", False), ("BLK", "bpg", False), ("TO", "tov_pg", False),
                ("FG%", "fg_pct", False), ("3P%", "tp_pct", False), ("FT%", "ft_pct", False),
            ]
            for k_src, k_dst, is_int in field_map:
                if k_src in stats_row and stats_row[k_src] not in (None, "", "--"):
                    val = to_float(stats_row[k_src])
                    if val is not None:
                        candidate[k_dst] = int(val) if is_int else round(val, 1)

        validate_season_row(candidate)

        new_gp = int(candidate.get("gp") or 0)
        same_season = normalize_season_label(candidate.get("season", "")) == normalize_season_label(
            original["current_season"].get("season", "")
        )
        if same_season and new_gp < old_gp:
            raise ValueError(f"Refusing regression in GP ({new_gp} < {old_gp}) for {api_season}")

        working["current_season"] = candidate
        seasons = working.get("seasons", [])
        if seasons and normalize_season_label(seasons[-1].get("season", "")) == normalize_season_label(candidate.get("season", "")):
            for k in ("gp", "gs", "mpg", "ppg", "rpg", "apg", "spg", "bpg", "fg_pct", "tp_pct", "ft_pct"):
                if k in candidate:
                    seasons[-1][k] = candidate[k]

        derive_from_gamelog(working)
        validate_stats_schema(working)

        data_changed = (
            working["current_season"] != original["current_season"]
            or working.get("recent_games") != original.get("recent_games")
            or working.get("seasons") != original.get("seasons")
            or working.get("career_totals_nba") != original.get("career_totals_nba")
        )

        if data_changed:
            working["last_updated"] = today
            working["data_source"] = "ESPN Public NBA API (/stats + /gamelog, athlete #4871144) & Google Sports Data baseline"
            atomic_write_json(DATA_PATH, working)
            print(f"Updated data/stats.json for {candidate['season']} ({new_gp} GP, +{new_games_added} new games, {games_enriched} enriched).")
        else:
            print("No new verified stat changes; data/stats.json preserved intact.")

        delta = max(0, new_gp - old_gp) if same_season else new_gp
        status.update({
            "overall_health": "healthy" if (stats_ok and gamelog_ok) else "partial",
            "last_successful_update": now_iso,
            "current_season": candidate.get("season", "2026–27"),
            "data_freshness": "fresh",
            "games_processed": len(gamelog_games) if gamelog_ok else new_gp,
            "new_games_added": max(delta, new_games_added),
            "games_enriched": games_enriched,
            "last_error": None,
        })
        atomic_write_json(STATUS_PATH, status)
        append_log({
            "timestamp": now_iso,
            "status": "updated" if data_changed else "unchanged",
            "games_processed": status["games_processed"],
            "new_records": status["new_games_added"],
            "message": f"ESPN sync ({status['overall_health']}): {new_gp} GP, {len(gamelog_games)} gamelog entries, +{new_games_added} new, {games_enriched} enriched.",
        })
        return 0

    except Exception as exc:
        print(f"Warning: live fetch/validation failed ({exc}); preserving existing data/stats.json.")
        status.update({
            "overall_health": "degraded",
            "last_error": str(exc)[:240],
        })
        if simulate_failure:
            print("SIMULATED FAILURE TEST PASSED: data/stats.json untouched.")
            return 0
        atomic_write_json(STATUS_PATH, status)
        append_log({
            "timestamp": now_iso,
            "status": "error",
            "games_processed": status["games_processed"],
            "new_records": 0,
            "message": f"Preserved data/stats.json intact after error: {str(exc)[:180]}",
        })
        return 0


if __name__ == "__main__":
    sys.exit(main())
