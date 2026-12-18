# Production readiness report — Phase 8 (17 Dec 2026)

> **Superseded on 18 Dec 2026 by `docs/PHASE9_READINESS_REPORT.md`** (live version yalla-v83, migrations 01–14 and 17_02–17_06 in production). Kept for history.

**Verdict: ready as a free travel-information app; not ready for paid bookings or emergency response.**

| Area | State | Notes |
|---|---|---|
| Visitor app (information, planning, safety tools, 6 languages, offline) | Live, tested | sw yalla-v69+; smoke, golden (630 screens), axe 0 |
| Database security (RLS, RPCs, audit log, hashed start codes) | Live, tested | migrations 01–14 on staging and production; 11 SQL test files pass on staging |
| Provider portal and team dashboard | Live, tested with stand-in data | 0 real providers |
| Bookings | Built, not in use | every guide is an example; the app says so |
| Payments | Not implemented | needs Paymob account |
| SOS | Stores location + alerts team via ntfy | no staffed rota; app says it does not call the police |
| AI concierge | Not implemented | needs key + budget |
| Backups | Not running | needs two GitHub secrets (owner) |
| Branch protection | Not set | GitHub proxy refuses the API call; owner sets it (OWNER_TODO 1) |
| Hosting headers | Limited | GitHub Pages: CSP by meta tag only |

Before real customers: OWNER_TODO items 1–3 (protect `main`, backups, Supabase Pro), vetted providers and an SOS rota, privacy controller + retention decision.
