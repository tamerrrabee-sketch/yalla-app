# Phase 6 report — ecosystem (no-account parts) — DRAFT, NOT COMPLETE

**Status (15 Dec 2026):** everything below is built and tested on branch `phase-6-eco` (locally and in GitHub Actions). It is **not on staging, not on production and not merged to `main`**. Phase 6 is not complete until migrations 10–13 (after Phase 4's 04–09) are applied to staging, tested there, applied to production with a fresh backup snapshot, and the branch passes the merge gate. That needs the Supabase SQL editor through the owner's browser (docs/OWNER_TODO.md item 10). Paid membership (Yalla Plus) is out of scope: no charging without a payment account.

## What was built (see PHASE6_LOG.md for every run)

| Step | Change | Decision |
|---|---|---|
| 1 | `loyalty_ledger` (append-only through the API), points earned by a trigger only when a booking becomes `completed` (1 point per full EGP 10, once per booking, samples none), team corrections with reason, never below 0, all audit-logged — migration 10 | D-018 |
| 2 | `journal_entries` cloud backup: own rows only, confirmed non-guest accounts only, no team access, text never audited — migration 11 | D-019 |
| 3 | Journal screen *Cloud backup*: back up, restore (fills empty days only), delete cloud copy; 6 languages | — |
| 4 | `community_tips` with moderation: submit always `pending`, 10–500 characters, no links, rate limits, team approve / not approve / hide with reason, public list without author — migration 12 | D-020 |
| 5a/5b | Tips on place pages, *My tips* screen, team moderation tab in admin.html | — |
| 6a/6b | *My points* screen (balance, history, honest rules: points cannot be exchanged yet); team exact look-up (audit-logged) and corrections in admin.html; `created_by` no longer readable through the table — migration 13 | D-021 |
| 7 | Privacy page: new paragraph on loyalty points (what is stored, team look-up recorded, no value yet) in 6 languages; ARCHITECTURE.md section 4 lists the Phase 4/6 server and client parts; this draft | — |

## Evidence (runs on the branch; latest in PHASE6_LOG.md)

- SQL: `supabase/tests/run_local.sh` on Postgres 16 → 38 × "TESTS PASSED" (step 6b, CI run 49467799625), including mutation checks per suite recorded in the log.
- App: `npm test` 132 passed; `npm run build` OK; on `web/dist` served at 8765: `smoke.py` "All screens and flows OK in 6 languages.", golden identical (624 screens), `lazy_check.py`, `provider_check.py`, `admin_check.py` OK; `ui_check.py axe` 0 violations on 84 checks (light, dark, Arabic) including journal backup, tips, points and privacy states.
- Not yet run for Phase 6: Lighthouse comparison against `main`, and anything on staging/production.

## Known limits

- Not live (above). Phase 4 must reach `main` first because this branch is built on it.
- A journal day emptied on the phone stays in the cloud backup until *Delete cloud copy* (backup never deletes single days, by design, so a new empty phone cannot wipe it).
- Points have no value and cannot be redeemed; any redemption is a future decision.
- Privacy review gaps found for Phase 7: the privacy page does not yet mention provider document uploads (kept in a private bucket, read by the team through short signed links) or the `client_errors` crash log. To be handled in the Phase 7 privacy/terms review against what the app really does.
