# Decisions log

| ID | Date | Decision | Why | Status |
|---|---|---|---|---|
| D-001 | 14 Dec 2026 | Do **not** migrate to Next.js now; modernise the build to Vite + TypeScript modules in Phase 3; server logic in Postgres functions + Supabase Edge Functions | Rewrite cost high, no security gain; Edge Functions give server runtime for free; GitHub Pages can stay for static hosting | Accepted 14 Dec |
| D-002 | 14 Dec 2026 | Security & data integrity (Phase 1) before redesign or new features | 4 critical findings (C1–C4) | Accepted 14 Dec |
| D-003 | 14 Dec 2026 | Staging = second free Supabase project + separate static host for `develop` | $0, isolates production | Done for the database (`yalla-staging`, xolejfzrlpvqruxwtojc); static staging host not yet |
| D-004 | 14 Dec 2026 | Paused the hourly automatic improvement task | It deployed straight to production, conflicting with "never deploy untested code / phase acceptance" | Done |
| D-005 | 14 Dec 2026 | Sample providers to be flagged `is_demo` and made non-bookable (or removed) | Fake ratings and bookable non-existent people break trust | Done: kept as labelled, non-bookable examples (reversible; owner can delete later) |
| D-006 | 14 Dec 2026 | Remove "24/7 support" and rewrite the refund guarantee until real coverage/payments exist | Brief: never advertise what does not exist | Done |
| D-007 | 13 Dec 2026 | Free-only infrastructure so far (GitHub Pages, Supabase Free, free APIs) | Lean model | In force; Supabase Pro ($25/month) recommended before real customers for daily backups |
| D-008 | 13 Dec 2026 | Content Security Policy via meta tag | GitHub Pages cannot set headers | In force; move to headers when hosting allows |
| D-009 | 14 Dec 2026 | Owner approved all phases in advance ("approve and allow any request… once phase complete start by the next") | Owner instruction | In force; GitHub identity codes and passwords still stay with the owner |
| D-010 | 14 Dec 2026 | Start code: 6 digits from `gen_random_bytes`, stored only as bcrypt hash in `booking_secrets` (no API access), 5 wrong tries → 1 h lock, 30-day expiry, single use; visitor can renew | 4 digits from Math.random was guessable and readable by providers | Done |
| D-011 | 14 Dec 2026 | Bookings only through `create_booking()`; price from provider record; `client_ref` makes retries idempotent | Phone-set prices (C2) and duplicates (C10) | Done |
| D-012 | 14 Dec 2026 | Without DB password access, backups = in-database snapshot schema before each migration + weekly encrypted pg_dump workflow once owner adds secrets | Free plan has no backups; repo is public so dumps must be encrypted | Done / waiting on secrets |
| D-013 | 14 Dec 2026 | Ride bookings stay on the phone only (not sent to providers) until a real ride partner exists | No ride providers or prices exist; sending them would create fake bookings | In force |
| D-014 | 14 Dec 2026 | A provider is `verified` only through the approval functions and only with accepted documents: identity (national ID or passport) for everyone, plus a guide licence for guides and a driving licence for drivers; other kinds (camel, felucca) need identity only for now. Approved providers start hidden (`active = false`) until they have services and free times | "Verified" was a free checkbox in the dashboard; the badge must mean documents were checked. The per-kind list is a starting rule the owner can widen (e.g. tourism permit, vehicle licence) by changing `required_document_kinds()` | In force (Phase 4 step 4) |
