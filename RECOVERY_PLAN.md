# Recovery Plan

If a scheduled workflow fails, data becomes corrupted, or the original maintainer is unavailable, use these steps to restore service safely.

## Quick Verification
```bash
python3 scripts/validate_heritage.py
python3 scripts/health_audit.py --mode daily --check-live
python3 scripts/self_heal.py --verify-manifest
python3 scripts/self_heal.py --simulate-failure
```

## Rollback a Bad Commit
1. Never force-push `main`.
2. Identify the last known-good commit (or backup branch such as `backup/pre-humanity-archive`, `backup/pre-autonomous-system`).
3. Create a safe revert commit:
   ```bash
   git revert <bad-commit-sha>
   git push origin main
   ```
4. Re-run `Daily Autonomous Maintenance` via GitHub Actions → `workflow_dispatch`.

## Recovering Corrupted JSON Data
If `data/backup_manifest.json` reports a hash mismatch:
1. Inspect `git diff -- data/`.
2. Restore the affected file from the last verified commit:
   ```bash
   git checkout <last-good-sha> -- data/stats.json
   ```
3. Run `python3 scripts/health_audit.py` and `python3 scripts/validate_heritage.py` before committing.

## External Provider Outages
- If a stats provider is down, `update_stats.py` preserves the last verified `data/stats.json`.
- Do not fabricate replacement data; let `HEALTH_STATUS.json` record the degraded probe until the provider recovers.

## Continuity Without the Original Developer
- No external paid hosting, databases, or expiring personal tokens are required.
- Any collaborator with repository write access can run all workflows manually from the GitHub Actions tab and deploy directly via GitHub Pages on `main`.
