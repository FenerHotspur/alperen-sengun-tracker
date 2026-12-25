# Data Sources & Attribution Policy

Every statistic, historical claim, and profile in this repository must come from a verifiable primary source.

## Primary Sources
- **Naismith Memorial Basketball Hall of Fame** (`https://www.hoophall.com/`) — Historical player, coach, and contributor biographies.
- **FIBA** (`https://www.fiba.basketball/`) — International player records and historical milestones.
- **Existing Stats Pipeline** (`scripts/update_stats.py`) — Maintains `data/stats.json`, `data/update_status.json`, and `data/update_log.json`.

## Integrity Rules
1. Every profile in `data/humanity_archive.json` and legend in `data/lineage.json` must carry a valid `https://` `source_url` verified by `scripts/validate_heritage.py`.
2. Zero fabricated statistics, quotes, awards, or AI-generated "archival" photographs.
3. Typographic monogram plates are used intentionally for historical figures in `humanity.html`.
4. If an external data source fails or times out, the repository retains the last verified snapshot and records its timestamp instead of overwriting it with empty or guessed data.

## Failure Modes
- **Upstream rate limits or downtime:** Handled by keeping the last verified `data/stats.json` intact.
- **Changed external page URLs:** Flagged during periodic audits; update the `source_url` only after checking the new canonical HTTPS link.

## Schedule
- `data/schedule.json`: Sportradar schedule feed, tip-off in UTC, added by hand on 2026-12-25 and covering games up to 23 January 2027.
- There is no automatic refresh: on 2026-12-25 both the ESPN schedule endpoint and the NBA schedule file refused requests. Do not work around that. Extend the file from a verified source before it runs out.
