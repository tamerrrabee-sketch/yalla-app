# Deployment guide

## Current deployments
| What | Where | How it deploys |
|---|---|---|
| Visitor app, provider app, team dashboard | https://tamerrrabee-sketch.github.io/yalla-app/ (`index.html`, `provider.html`, `admin.html`) | `.github/workflows/pages.yml` on every push to `main`: `npm ci` → extract check → `npm test` → `npm run build` in `web/` → publishes `web/dist` to the `gh-pages` branch (Vite build since Phase 3 step 9) |
| Android APK (debug) | GitHub Releases → "Latest Android build" (`android-latest`) | `.github/workflows/android.yml` on every push to `main` (wraps the same `web/dist` build, without provider/admin pages; configured by `tools/android_release.py`) |
| Android release AAB + APK (Play-ready, not uploaded) | Actions artifact `Yalla-android-release-unsigned` / `-signed` (30 days) | `.github/workflows/android-release.yml` on pushes to `main`/`phase-*` that touch the app, or Run workflow |
| Database | Supabase project `mvpwzobxuijvntcgvdru` (Free plan) | Manual: SQL Editor, files in `supabase/` (schema.sql, then v7_providers.sql — both applied) |
| Uptime check | GitHub Actions daily 05:17 UTC | `uptime.yml` |

Config: `config.js` holds the Supabase URL, publishable anon key and Turnstile site key (all public by design). The team alert topic lives only in the database (`app_settings`), never in the repo.

## Build locally
```
# Since D-015 (Phase 4) web/ is the source: edit web/src (and js/cloud.js, lang/*.json) directly.
# tools/build_index.py, enhance_v*.py, extract_web.py and the root index.html are frozen (kept for history only).
(cd web && npm ci && npm test && npm run build)   # unit tests, type-check, Vite build → web/dist (what Pages serves)
(cd web/dist && python3 -m http.server 8765 &)    # serve the deployable build
python3 tests/smoke.py                # all screens × 6 languages
python3 tests/golden/snapshot.py check && python3 tests/lazy_check.py && python3 tests/ui_check.py axe
```
Bump `VERSION` in the root `sw.js` on each deploy; the build adds the bundle files to its precache list.
Android: `(cd web && npm ci && npm run build) && npm install && npx cap add android && npm run android` (needs the Android SDK), or use the CI artifact.

## Android release (Play-ready, from Phase 7 step 7)
`android/` is generated (not committed); `tools/android_release.py` configures it (D-026) and `--check` verifies it. Local release build:
```bash
npx cap add android && npm run android        # web/dist copied, synced, configured
(cd android && ./gradlew bundleRelease assembleRelease)
tools/android_check.sh unsigned               # AAB contents, targetSdk ≥ 35, not debuggable, no backup, no cleartext, permissions
```
Signing uses only environment variables: `YALLA_UPLOAD_KEYSTORE` (path to the upload keystore), `YALLA_UPLOAD_KEYSTORE_PASSWORD`, `YALLA_UPLOAD_KEY_ALIAS`, `YALLA_UPLOAD_KEY_PASSWORD`; then `tools/android_check.sh signed`. In CI the owner adds secrets `ANDROID_UPLOAD_KEYSTORE_B64` (`base64 -w0 upload.jks`), `ANDROID_UPLOAD_KEYSTORE_PASSWORD`, `ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEY_PASSWORD`; the workflow then builds the signed AAB to upload in Play Console (Play App Signing keeps the app key; the upload key can be reset through Google if lost). Never commit a keystore.

## iOS app (unsigned, from Phase 7 step 6)
The Xcode project is committed in `ios/` (Capacitor 7, Swift Package Manager). To refresh it with the current web build:
```bash
(cd web && npm ci && npm run build)
npm install && npm run ios        # copies web/dist into ios/App/App/public, cap sync, checks ios_config
```
After a Capacitor upgrade or `npx cap add ios`, run `python3 tools/ios_config.py` (purpose strings in 6 languages, no signing team). CI `Build iOS (unsigned)` (`.github/workflows/ios.yml`, macOS) builds it for the simulator on pushes that touch the app. Signing, TestFlight and the App Store need the owner's Apple account (OWNER_TODO 7).

## Branches (from 14 Dec 2026)
- `main` = production (auto-deploys). **Recommended: protect it** (PR required, "Test app" must pass).
- `develop` = integration branch for Phase 1+.
- Feature branches → PR into `develop` → staging check → PR into `main`.
- `phase-0-audit` = this documentation (not deployed).

## Staging
- Supabase project **`yalla-staging`** (`xolejfzrlpvqruxwtojc`, free plan, guest sign-ins on, confirm email on). Holds schema.sql + v7 + all migrations and the test fixtures (test users `*@test.local`, provider `t_real`).
- Front end staging host: not set up yet (next step: second Pages site or Cloudflare Pages for `develop` with a staging `config.js`).

## Database changes (migrations)
1. Write `supabase/migrations/YYYYMMDD_NN_name.sql` (safe to re-run) and `supabase/rollbacks/YYYYMMDD_NN_name.down.sql`.
2. `supabase/tests/run_local.sh` must pass (migrate twice, tests, rollback, re-apply, tests). CI runs the same on every push.
3. Apply on staging in the SQL editor, then run the test files there.
4. Production: run `supabase/backups/snapshot.sql` (rename the schema date), then the migration. Check `select * from schema_migrations`.
5. Deploy the matching app to `main`.

## Backups
- In-database snapshot before each migration (`backup_YYYYMMDD` schema, not exposed by the API). Restore drill done on staging 14 Dec 2026.
- Weekly encrypted `pg_dump`: `.github/workflows/db-backup.yml`. Needs repository secrets `SUPABASE_DB_URL` (Supabase → Connect → Session pooler string) and `BACKUP_PASSPHRASE`. Until both exist the job skips. Decrypt: `gpg -d file.sql.gz.gpg | gunzip > dump.sql`.
- Daily managed backups need Supabase Pro ($25/month).

## Release checklist (from Phase 1)
1. Migrations applied and tested on staging (SQL tests green). 2. E2E on staging green. 3. Snapshot taken (`supabase/backups/snapshot.sql`) immediately before the production migration. 4. Apply migration to production in a quiet hour. 5. Merge to `main`. 6. Verify live (smoke + manual booking on a test provider). 7. Note in CHANGELOG.md.

## Rollback
- Front end: revert the commit on `main` (Pages redeploys in ~3–8 min) or re-run the Pages workflow on an earlier commit.
- Database: run the matching `supabase/rollbacks/*.down.sql` (newest first); if data was damaged, restore the pre-migration dump to staging, verify, then to production.
- Source backup: `yalla-app-source-2026-12-14.zip` (state before Phase 1) and Git history.
