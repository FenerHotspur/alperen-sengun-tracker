#!/usr/bin/env python3
"""Rule-based Scout Tag Engine for Alperen Şengün Tracker.
Adds objective, non-speculative tags to recent_games in data/stats.json.
Never modifies historical numeric stats or overwrites valid data on errors.
"""
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS_PATH = ROOT / "data" / "stats.json"


def compute_scout_tags(game: dict) -> list[str]:
    if game.get("dnp") or str(game.get("status", "")).upper() == "DNP":
        return ["DNP"]

    pts = float(game.get("pts", 0) or 0)
    reb = float(game.get("reb", 0) or 0)
    ast = float(game.get("ast", 0) or 0)
    plus_minus = game.get("plus_minus")
    fga = float(game.get("fga", 0) or 0)
    fta = float(game.get("fta", 0) or 0)

    tags: list[str] = []
    double_cats = sum(1 for v in (pts, reb, ast) if v >= 10)
    if double_cats >= 3:
        tags.append("TRIPLE-DOUBLE")
    elif double_cats == 2:
        tags.append("DOUBLE-DOUBLE")

    if ast >= 7:
        tags.append("POINT-CENTER")
    if reb >= 12:
        tags.append("GLASS-CLEANER")
    if fga + 0.44 * fta > 0:
        ts = pts / (2 * (fga + 0.44 * fta))
        if ts >= 0.62:
            tags.append("HIGH-EFFICIENCY")
    if isinstance(plus_minus, (int, float)) and plus_minus >= 15:
        tags.append("PLUS-IMPACT")
    if pts >= 25:
        tags.append("SCORING-NIGHT")

    return tags[:2] if tags else ["SOLID-MINUTES"]


def atomic_write(path: Path, data: dict) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> None:
    data = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    games = data.get("recent_games", [])
    for g in games:
        g["scout_tags"] = compute_scout_tags(g)
    atomic_write(STATS_PATH, data)
    print(f"Scout tags updated for {len(games)} recent games.")


if __name__ == "__main__":
    main()
