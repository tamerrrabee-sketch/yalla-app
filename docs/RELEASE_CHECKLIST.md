# Release checklist

1. Work on a branch; never on `main`.
2. `cd web && npm ci && npm test && npm run build`.
3. Serve `web/dist` on :8765 and run: `tests/smoke.py`, `tests/golden/snapshot.py check` (re-record only for intended changes and say so in CHANGELOG), `tests/lazy_check.py`, `tests/ui_check.py axe`, `tests/admin_check.py`, `tests/provider_check.py`.
4. Look at screenshots at 390 and 1280 px (light, dark, Arabic) for the screens you changed.
5. Bump `const VERSION` in `sw.js` so phones get the update banner.
6. Database change? Migration + rollback in `supabase/`, SQL tests on staging first, production snapshot, then apply. Never destructive without owner approval.
7. Update `docs/CHANGELOG.md` (and DECISIONS / FEATURE_STATUS_MATRIX if status changed).
8. **Owner approval in chat**, then fast-forward `main` and push.
9. Wait for "Deploy app to GitHub Pages" = success; check the live `sw.js` version and open the live app (no page errors).
10. Rollback: `git revert` the release commit on `main` and push; the previous service worker version takes over on next open.
