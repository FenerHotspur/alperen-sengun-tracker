# Changelog

## 2026-12-25 — New dashboard and derived career figures
- Rewrote `index.html` (with `assets/app.css`, `assets/app.js`): game-by-game season strip, next-game countdown with calendar file, milestones, comparison, career, records and a downloadable share card, in EN/TR with light and dark modes.
- `scripts/update_stats.py`: season and career totals, double-doubles and triple-doubles are now derived from the game log (`derive_from_gamelog`, `--derive-only`). They had stopped at 25 games and 15 career triple-doubles.
- Added `data/schedule.json` (upcoming games to 23 January 2027, UTC tip-off). It has no automatic refresh, see `DATA_SOURCES.md`.
- Added `data/records_tr.json` (Turkish record texts keyed by the English title) and `data/photos.json` (empty slot for licensed photos).
- Legends from `data/lineage.json` are listed on the dashboard and linked in the top menu.
- Removed the estimated player card rating, the empty shot chart and season figures that no source refreshes (plus/minus, offensive and defensive rebounds, efficiency).

## 2026-12-20 — Lifetime Autonomous System Layer
- Added `scripts/health_audit.py` (JSON/HTML link integrity, live site probes, severity classification, `HEALTH_STATUS.json`, `MAINTENANCE_LOG.md`).
- Added `scripts/self_heal.py` (SHA-256 `data/backup_manifest.json` snapshot/verify + simulated corruption & rollback test).
- Added `scripts/daily_digest.py` (deterministic UTC `data/daily_digest.json` generator).
- Added `status.html` public read-only system status dashboard sharing the obsidian/crimson/gold theme and `as_lang` EN/TR switcher.
- Added `.github/workflows/daily-maintenance.yml` and `.github/workflows/weekly-monthly-audit.yml`.
- Added resilience documentation: `SYSTEM_ARCHITECTURE.md`, `AUTONOMOUS_OPERATIONS.md`, `RECOVERY_PLAN.md`, `DATA_SOURCES.md`, `MAINTENANCE_LOG.md`, `CHANGELOG.md`, `HEALTH_STATUS.json`.

## 2026-12-20 — Basketball Humanity Archive (`d144f1c`, `425927d`)
- Deployed `humanity.html` (9 collections, 12 verified EN/TR profiles, UTC daily rotation, timeline, Alperen connections, zero-backend GitHub Issue nomination form), `data/humanity_archive.json`, `scripts/validate_heritage.py`, and `.github/workflows/validate-heritage.yml`.
- Aligned `localStorage` language key to `as_lang` between `heritage.html` and `humanity.html`.

## 2026-12-20 — Next-Gen Heritage Edition (`911c2d0`)
- Deployed `heritage.html`, `data/lineage.json`, `scripts/scout_tags.py`, and 6 editorial plates.
