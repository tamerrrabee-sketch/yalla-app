# Phase 4 log — marketplace (parts that need no payment account)

Branch: `phase-4-market`, rebased on `main`. Merged to `main` only when the full gate passes (smoke, axe, screenshots, Lighthouse, unit + SQL tests, Actions). Database changes: migration + rollback, local SQL tests (`supabase/tests/run_local.sh`), staging first, then production after `supabase/backups/snapshot.sql`. Phase 1 protections stay (hashed start codes, `create_booking` server price, review eligibility, `provider_private`, `audit_log`, anon revokes).

Out of scope until the owner has a payment-provider account (see `PAYMENTS_PLAN.md`): online payments, refunds, settlements, webhooks. Commission is stored, never charged.

## Planned steps
1. **Services & prices** — `provider_services` (provider edits own rows: title in en/ar, duration, price EGP, active); `create_booking` takes a service id and prices from the server row (price snapshot kept); SQL tests.
2. **Availability slots** — `availability_slots` set only by the provider (start, end, capacity); `create_booking` accepts only a free future slot of that provider and locks it in the same transaction; cancel frees it; no slot → not bookable (no invented availability); SQL tests incl. two visitors racing for one slot.
3. **Onboarding documents** — private storage bucket `provider-docs` (RLS: provider uploads/reads own folder, team reads; no public URLs); `provider_documents` table (kind, status pending/accepted/rejected, reviewer, note); audit-logged.
4. **Team approval flow** — application → documents reviewed → approve (creates/activates provider, `verified` only after documents accepted) or reject with reason; every step in `audit_log`.
5. **Commission fields** — `commission_pct` per provider (team-set) and `commission_egp` computed into the booking price snapshot; displayed to team only; nothing charged.
6. **Provider app** (`provider.html`): edit services/prices, set slots, upload documents, see review status (6 languages).
7. **Visitor app**: service + free-slot picker in checkout; "no free times yet" state; 6 languages; unit tests.
8. **Team dashboard** (`admin.html`): document review queue, approve/reject, commission.
9. Staging apply + tests → production snapshot + apply → deploy → Phase 4 report.

| Date | Step | What changed | Tests run (results) | Merged |
|---|---|---|---|---|
| 14 Dec 2026 | 0 Start | Phase 3 complete (main cdfcc70). Branch `phase-4-market` created from main; step plan above. No code change. | — | no (phase branch) |
