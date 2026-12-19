# Alperen Şengün — Stats & Records Tracker

An automated, English-language **GitHub Pages** dashboard tracking Houston Rockets center **Alperen Şengün**'s career statistics, season-by-season progression, NBA records, franchise milestones, and international achievements.

## Quick Setup (3 Steps)

1. Create a new public GitHub repository (e.g., `alperen-sengun-tracker`).
2. Upload all files from this folder (including `.github/workflows/update-stats.yml`).
3. Go to **Settings → Pages**, set **Source** to `Deploy from a branch`, choose `main` / `/ (root)`, and save.

Your live site will be available at `https://<your-username>.github.io/alperen-sengun-tracker/`.

## Automated Updates

A **GitHub Actions** workflow (`.github/workflows/update-stats.yml`) runs daily at **08:00 UTC** (and anytime manually from the **Actions** tab). It executes `scripts/update_stats.py`, updates `data/stats.json`, and commits any changes automatically so GitHub Pages stays up to date.
