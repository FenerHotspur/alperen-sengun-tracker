#!/usr/bin/env python3
"""Validate data/humanity_archive.json and data/lineage.json integrity."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_humanity() -> None:
    p = ROOT / "data" / "humanity_archive.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    col_ids = {c["id"] for c in d.get("collections", [])}
    assert len(col_ids) == 9, f"Expected 9 collections, got {len(col_ids)}"

    seen = set()
    used_cols = set()
    for prof in d.get("profiles", []):
        pid = prof.get("id")
        assert pid and pid not in seen, f"Invalid/duplicate profile id: {pid}"
        seen.add(pid)
        assert prof.get("collection") in col_ids, f"Unknown collection for {pid}"
        used_cols.add(prof["collection"])
        url = prof.get("source_url", "")
        assert url.startswith("https://"), f"Non-HTTPS source for {pid}: {url}"
        assert len(prof.get("facts_en", [])) == 3, f"Expected 3 EN facts for {pid}"
        assert len(prof.get("facts_tr", [])) == 3, f"Expected 3 TR facts for {pid}"

    missing = col_ids - used_cols
    assert not missing, f"Empty collections: {missing}"
    assert len(d.get("timeline", [])) >= 10, "Timeline too short"
    print(f"OK humanity_archive.json: {len(col_ids)} collections, {len(seen)} verified profiles, {len(d['timeline'])} timeline events")


def check_lineage() -> None:
    p = ROOT / "data" / "lineage.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    for leg in d.get("legends", []):
        assert leg.get("source_url", "").startswith("https://"), f"Bad URL: {leg.get('id')}"
    print(f"OK lineage.json: {len(d.get('legends', []))} legends")


if __name__ == "__main__":
    try:
        check_humanity()
        check_lineage()
    except AssertionError as exc:
        print(f"VALIDATION ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
