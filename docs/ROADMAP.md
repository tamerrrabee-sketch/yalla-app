# Roadmap

| Phase | Goal | Main deliverables | Exit criteria | Est. cost |
|---|---|---|---|---|
| 0 Audit (done) | Know the real state | 13 documents, backups, `develop` branch | Owner approves | $0 |
| 1 Security & integrity (done, live 14 Dec) | Safe bookings, honest app | P0-01 … P0-17: hashed server codes, server pricing, genuine reviews, demo separation, private provider data, truthful SOS with acknowledgement, audit log, backups, staging, migrations, DB tests | All critical/high findings closed and tested on staging; production migrated with backup + rollback ready | $0 (Supabase Pro $25/mo recommended before real customers) |
| 2 Premium design (done, live 14 Dec: calm layer) | World-class look, calmer UI | Design tokens & components; redesigned Home, Destination, Search, Booking journey; fewer gradients/animations | Design review + a11y 0 violations + perf budget | $0 |
| 3 Architecture modernisation (done, live 14 Dec: Vite build, sw v54; see PHASE3_REPORT.md) | Maintainable code | Vite + TS module build replacing string patches; code-split screens; unit tests | Same features, tests green, bundle smaller | $0 |
| 4 Marketplace (no-payment parts in progress on `phase-4-market`, see PHASE4_LOG.md; payments waiting for owner account, see PAYMENTS_PLAN.md) | Real revenue | Listings & availability, provider onboarding with documents, online payments + webhooks, refunds, commissions, settlements, merchant accounts, sponsored labels | Paid booking E2E on staging with gateway sandbox; reconciliation report | Gateway fees per transaction |
| 5 Yalla AI (waiting for API key; see AI_PLAN.md) | Helpful concierge | Edge-function AI proxy, grounded concierge, itinerary assistant, menu/sign translation, usage limits & cost dashboard | No invented prices/availability in tests; cost per user within budget | AI usage (budget-capped) |
| 6 Ecosystem (no-account parts built on `phase-6-eco`, not live; see PHASE6_REPORT.md) | Loyalty & premium | Yalla Plus, loyalty ledger, VIP concierge, memories cloud backup, community tips | — | Variable |
| 7 Launch readiness (no-account parts built on `phase-7-launch` 15 Dec, not live; see PHASE7_REPORT.md; staging/production apply waits for OWNER_TODO 10, stores for owner accounts) | Go live commercially | Play Store signed build, iOS (Capacitor) build, legal pages, monitoring & on-call, load test, pen test, support rota | Launch checklist signed | Apple dev $99/yr, Google Play $25 one-off |

Each phase follows: inspect dependencies → plan → risks → small tasks → automated tests → review → document defects → **owner acceptance** before the next phase.

| 8 Premium design (done, live: v82 18 Dec, 8b v83 18 Dec) | Premium look on every screen | Side menu, Home, Explore, destination pages, photo headers on 17 screens | Owner approval | $0 |
| 9 Production & business readiness (audit done 18 Dec; see PHASE9_READINESS_REPORT.md) | Safe to take real customers and money | Backups + restore test, MFA, branch protection, provider pilot, Paymob on staging, support rota, legal entity + privacy licence | Owner action plan items P1–P3 done; pilot with 8 real providers | ~$25–35/month + one-off legal and store fees |
