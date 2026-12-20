# Autonomous Operations

This repository runs scheduled maintenance using free GitHub-native Actions. Every scheduled workflow can also be triggered manually via `workflow_dispatch`.

## Schedule (UTC)
| Workflow | Cadence | Purpose |
| --- | --- | --- |
| `update-stats.yml` | Daily `08:00` | Fetches/validates `data/stats.json` and commits only if valid and changed. |
| `daily-maintenance.yml` | Daily `09:15` | Validates archives, regenerates `data/daily_digest.json`, checks live site health, updates `HEALTH_STATUS.json`, `MAINTENANCE_LOG.md`, and `data/backup_manifest.json`. |
| `validate-heritage.yml` | Weekly Mon `06:30` + Push | Validates `data/humanity_archive.json` and `data/lineage.json`. |
| `weekly-monthly-audit.yml` | Weekly Mon `07:00` / Monthly 1st `07:30` | Full Python/JS/YAML syntax check, backup manifest verification, simulated failure/rollback test, and artifact report upload. |

## Issue Classification
`scripts/health_audit.py` classifies issues into:
- **`DATA_ISSUE`** — Missing/corrupt JSON or missing HTTPS source URLs (blocks commits).
- **`AUTO_REPAIRABLE`** — Broken relative HTML references or formatting issues flagged for review/safe repair.
- **`EXTERNAL_OUTAGE`** — Transient HTTP/network failure on external sites or GitHub Pages probe (recorded in `HEALTH_STATUS.json`, never overwrites verified data).
- **`SECURITY_REVIEW` / `HUMAN_REVIEW`** — Permission changes, dependency updates with breaking changes, or disputed historical claims.

## Guardrails
- No workflow modifies authentication, GitHub secrets, repository ownership, or security permissions.
- No workflow fabricates basketball statistics or historical quotes when an upstream source is unavailable.
- `MAINTENANCE_LOG.md` is capped at 120 most recent entries to avoid unbounded repository growth.
