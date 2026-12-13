# Decisions log

| ID | Date | Decision | Why | Status |
|---|---|---|---|---|
| D-001 | 14 Dec 2026 | Do **not** migrate to Next.js now; modernise the build to Vite + TypeScript modules in Phase 3; server logic in Postgres functions + Supabase Edge Functions | Rewrite cost high, no security gain; Edge Functions give server runtime for free; GitHub Pages can stay for static hosting | Proposed |
| D-002 | 14 Dec 2026 | Security & data integrity (Phase 1) before redesign or new features | 4 critical findings (C1–C4) | Proposed |
| D-003 | 14 Dec 2026 | Staging = second free Supabase project + separate static host for `develop` | $0, isolates production | Proposed |
| D-004 | 14 Dec 2026 | Paused the hourly automatic improvement task | It deployed straight to production, conflicting with "never deploy untested code / phase acceptance" | Done |
| D-005 | 14 Dec 2026 | Sample providers to be flagged `is_demo` and made non-bookable (or removed) | Fake ratings and bookable non-existent people break trust | Proposed |
| D-006 | 14 Dec 2026 | Remove "24/7 support" and rewrite the refund guarantee until real coverage/payments exist | Brief: never advertise what does not exist | Proposed |
| D-007 | 13 Dec 2026 | Free-only infrastructure so far (GitHub Pages, Supabase Free, free APIs) | Lean model | In force; Supabase Pro ($25/month) recommended before real customers for daily backups |
| D-008 | 13 Dec 2026 | Content Security Policy via meta tag | GitHub Pages cannot set headers | In force; move to headers when hosting allows |
