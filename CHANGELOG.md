# Changelog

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
