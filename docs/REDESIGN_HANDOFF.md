# Apply the Yalla Egypt visitor redesign

This ZIP is the full editable source from the `f004a7f` export with the visitor redesign applied. It includes offline Ask Yalla, the Team Chat client, the existing admin/provider portals, database sources, tests, and the prior release runbooks. The public site was not changed.

## Instructions for Claude

> Use this ZIP as a reviewed candidate based on `f004a7fab228b48fcc5ca33b36bf8dc0a7a43faf`. Confirm the current repository tip first. Apply the redesign on a local review branch, preserving newer fixes if the owner’s repository has advanced. Use the source diff and the QA report. Do not overwrite the owner’s real configuration with the ZIP’s empty `config.js`; do not copy credentials or customer data. Keep the existing Git history, GitHub approvals, deployment and rollback gates, backend migrations, and operating controls. Do not push, merge to `main`, deploy, approve an Actions run, or touch a hosted database under this review instruction. Run the build, unit tests, browser suite, disposable SQL suite and worker rollback. Share the exact review SHA, diff, new test logs and any conflicts or unproven live dependencies for owner review.

## Rebuild and test locally

From the project root, use Node 22 and the locked dependency tree:

```sh
npm --prefix web ci
npm --prefix web run build
npm --prefix web test -- --maxWorkers=2
```

Serve `web/dist` on loopback port `8765`. The ZIP is already disconnected; if testing in the owner’s clone, scrub **the disposable build copy** of `config.js` before serving. Do not edit or export the owner's working config.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory web/dist
```

In another shell, with Python Playwright, Chromium, OpenCV, NumPy and PyYAML installed:

```sh
BASE=http://localhost:8765/ python3 tests/redesign_check.py
BASE=http://localhost:8765/ python3 tests/golden/snapshot.py check
```

Run the remaining browser commands in `.github/workflows/test.yml`. The exact historical-worker test requires the original Git objects `4001202` and `a8b1dfb`. Run it from the real Git checkout or a scratch checkout with those objects; the ZIP has no Git history. Use a disposable PostgreSQL database and synthetic chat, booking, Care and SOS fixtures only. See `docs/RELEASE_RUNBOOK.md` for the separate owner-approved staging and release steps. Keep `YALLA_BOOTSTRAP_POLICY` unset on the already-serving production site.

## Changed and retained routes

- Welcome and Home use credited supplied photography. Home keeps planner, search, map and tailored Visit actions; trip services and today’s details are grouped.
- Travel Tools is a primary mobile destination. All 76 tool entries remain. Desktop rail, Explore filters and localized place search have been refreshed.
- Ask Yalla stays on-device and works without AI, SMS or paid integrations. Restaurant and Stay replies open the corresponding routes. Keep human Team Chat separate and test it with fixtures.
- Stay disables all three external searches until the visible dates and guest count are valid. Care does not ask for personal details unless its existing cloud path is available. Getting Around identifies what each external link actually receives.
- SOS still uses the existing hold, explicit recording and focus flow. Staff availability and live alert delivery need a separate rehearsal. The current export has an iOS shell, but no `android/` tree or signed native build.
