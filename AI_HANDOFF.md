# AI handoff — alperen-sengun-tracker

Static GitHub Pages dashboard for Alperen Şengün's (Houston Rockets) statistics, plus a heritage/"humanity" archive.
Live site: https://fenerhotspur.github.io/alperen-sengun-tracker/ (from `HEALTH_STATUS.json`).

## Layout
- Pages: `index.html`, `heritage.html`, `humanity.html`, `status.html`, `control-center.html`; images in `assets/`.
- Data: `data/stats.json` (stats + game log), `data/update_status.json`, `data/update_log.json`, `data/humanity_archive.json`, `data/lineage.json`, `data/daily_digest.json`, `data/backup_manifest.json`.
- Scripts: `scripts/update_stats.py`, `health_audit.py`, `self_heal.py`, `daily_digest.py`, `validate_heritage.py`, `agents_orchestrator.py`, `scout_tags.py`.
- Workflows (`.github/workflows/`): `update-stats.yml`, `daily-maintenance.yml`, `validate-heritage.yml`, `weekly-monthly-audit.yml`, `master-orchestrator.yml` (manual). Schedules: `AUTONOMOUS_OPERATIONS.md`.

## Rules for agents
- Bots commit data every day: always `git pull` before committing and never overwrite newer bot commits.
- Never type statistics in by hand; data comes only from the update scripts (sources in `DATA_SOURCES.md`).
- Health: `HEALTH_STATUS.json` (`overall_status`) and `data/update_status.json` (`last_successful_update`, `last_error`).
- More detail: `SYSTEM_ARCHITECTURE.md`, `RECOVERY_PLAN.md`, `AGENT_MATRIX.md`, `MAINTENANCE_LOG.md`, `CHANGELOG.md`.
