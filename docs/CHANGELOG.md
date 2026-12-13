# Changelog

## 14 Dec 2026 — Phase 0 (audit, no production changes)
- Added AUDIT_REPORT, YALLA_MASTER_PLAN, ARCHITECTURE, FEATURE_BACKLOG, DATABASE_DESIGN, SECURITY_PLAN, DESIGN_SYSTEM, API_SPECIFICATION, TESTING_STRATEGY, DEPLOYMENT_GUIDE, CHANGELOG, DECISIONS, ROADMAP (branch `phase-0-audit`).
- Created `develop` branch and source backup archive; paused the hourly automatic improvement task.

## 13–14 Dec 2026 — UI iterations 1–38 (production)
Logged in `docs/ITERATIONS.md`: visual redesign layers (hero, photo cards, city pages, stories, planner, map, stamp book, dark mode, RTL fixes), performance (lazy map library, per-language text files), CSP, deep links, day picker, converter, holidays, etc.

## 13 Dec 2026 — v7/v8 (production)
- Provider app, booking status flow with start code, realtime status, meeting point, terms page, error log, DB length/format limits (`supabase/v7_providers.sql` applied).
- Real content beyond Cairo: Luxor, Aswan, Abu Simbel, Alexandria, Saqqara, Sinai with sourced hours/prices; JCI hospitals.

## Earlier (Nov–Dec 2026)
- Prototype → PWA on GitHub Pages, Supabase backend (accounts, bookings, reports, SOS, reviews, care requests, provider applications), team dashboard with ntfy alerts, Android APK via Capacitor, 6 languages, offline service worker.
