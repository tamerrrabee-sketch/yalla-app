# Deployment guide

## Current deployments
| What | Where | How it deploys |
|---|---|---|
| Visitor app, provider app, team dashboard | https://tamerrrabee-sketch.github.io/yalla-app/ (`index.html`, `provider.html`, `admin.html`) | `.github/workflows/pages.yml` on every push to `main` → `gh-pages` branch |
| Android APK (debug) | GitHub Releases → "Latest Android build" (`android-latest`) | `.github/workflows/android.yml` on every push to `main` |
| Database | Supabase project `mvpwzobxuijvntcgvdru` (Free plan) | Manual: SQL Editor, files in `supabase/` (schema.sql, then v7_providers.sql — both applied) |
| Uptime check | GitHub Actions daily 05:17 UTC | `uptime.yml` |

Config: `config.js` holds the Supabase URL, publishable anon key and Turnstile site key (all public by design). The team alert topic lives only in the database (`app_settings`), never in the repo.

## Build locally
```
python3 tools/build_index.py          # builds index.html (enhance_v19.py must stay last)
python3 -m http.server 8765 &         # serve
python3 tests/smoke.py                # all screens × 6 languages
```
Android: `npm install && npm run android` (needs Android SDK) or use the CI artifact.

## Branches (from 14 Dec 2026)
- `main` = production (auto-deploys). **Recommended: protect it** (PR required, "Test app" must pass).
- `develop` = integration branch for Phase 1+.
- Feature branches → PR into `develop` → staging check → PR into `main`.
- `phase-0-audit` = this documentation (not deployed).

## Staging (to set up in Phase 1)
- Supabase: create a second free project `yalla-staging`; apply migrations there first.
- Front end: deploy `develop` to a separate free host (Cloudflare Pages project or a second GitHub Pages repo) with `config.js` pointing at staging.

## Release checklist (from Phase 1)
1. Migrations applied and tested on staging (SQL tests green). 2. E2E on staging green. 3. Backup taken (pg_dump) immediately before production migration. 4. Apply migration to production in a quiet hour. 5. Merge to `main`. 6. Verify live (smoke + manual booking on a test provider). 7. Note in CHANGELOG.md.

## Rollback
- Front end: revert the commit on `main` (Pages redeploys in ~3–8 min) or re-run the Pages workflow on an earlier commit.
- Database: run the matching `supabase/rollback/NNN_*.sql`; if data was damaged, restore the pre-migration dump to staging, verify, then to production.
- Source backup: `yalla-app-source-2026-12-14.zip` (state before Phase 1) and Git history.
