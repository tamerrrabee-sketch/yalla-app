# Architecture

## 1. Current (December 2026)

| Layer | Technology | Where |
|---|---|---|
| Visitor app | Vite 6 + TypeScript build of the app modules (D-001, D-015: `web/` is the source; the old string-patch build and root `index.html` are frozen) | `web/src` → `web/dist` (what Pages serves) |
| Languages | EN + AR inline; FR/DE/RU/ZH in `lang/<code>.json` + `lang/<code>-x.json`, fetched on demand | `lang/` |
| Offline | Service worker: precache shell + thumbnails + 4 hero photos; cache-first photos/icons; network-first app files | `sw.js` |
| Cloud client | `@supabase/supabase-js@2` via esm.sh; outbox for offline writes; realtime on own bookings | `js/cloud.js` |
| Provider app | Standalone HTML + supabase-js; RPC-only writes | `provider.html` |
| Team dashboard | Standalone HTML + supabase-js; `is_admin()` allow-list | `admin.html` |
| Backend | Supabase Free: Postgres 15, RLS, Auth (anonymous + email/password), Realtime, `pg_net` → ntfy.sh | `supabase/*.sql` |
| Bot protection | Cloudflare Turnstile (invisible) on anonymous sign-in, sign-up, sign-in | `cloud.js` |
| Hosting | GitHub Pages (`gh-pages`, deployed by Actions on every push to `main`) | `.github/workflows/pages.yml` |
| Android | Capacitor 7 debug APK built in Actions, published as release `android-latest` | `android.yml` |
| Tests | Playwright smoke test (102 screen states × 6 languages + booking + SOS), cloud disabled | `tests/smoke.py`, `test.yml` |
| Monitoring | Daily uptime ping (GitHub Action); `client_errors` table read by the team dashboard's App errors tab (14-day health view, Phase 7 step 3) | `uptime.yml`, `js/admin-lib.js` `errorStats()` |

Data flow for a booking today: phone builds booking (price, title, code) → saves locally → outbox → `insert into bookings` (RLS: own row, status `confirmed`) → trigger `notify_provider` (ntfy) → provider app reads via RLS → `provider_set_status()` → realtime/poll updates the visitor.

### Weaknesses
1. Business rules (price, code) live on the phone. 2. Build by text patching: fragile ordering, 21 layers. 3. One 462 KB file: slow parse on low-end phones. 4. No server runtime for secrets (payments, AI). 5. No staging.

## 2. Target (incremental, lean)

```
Visitor PWA / APK (Vite + TypeScript modules, same UI)      Partner portal      Ops dashboard
            │                                                    │                    │
            └──────────────── supabase-js (anon key) ────────────┴────────────────────┘
                                         │
                     Supabase: Postgres + RLS (authorization)
                               SQL functions (bookings, codes, reviews, status machine)
                               Edge Functions (Deno): payments + webhooks, AI proxy, email/SMS, scheduled jobs
                               Auth, Realtime, Storage (provider documents, photos)
                                         │
            Payment gateway (Paymob / Stripe-equivalent for Egypt)   AI provider   Email (Resend free tier)
```

Principles: authorization in RLS; money and codes only in server functions; every state change audited; the phone stays offline-capable but never trusted.

## 3. Migration proposal (decision summary — see DECISIONS.md D-001)

| Option | Cost | Benefit | Verdict |
|---|---|---|---|
| A. Rewrite in Next.js + React now | Very high (84 screens, 6 languages, offline, Capacitor), weeks of risk | SSR/SEO, component model | **Not now** |
| B. Keep vanilla, replace string-patch build with Vite + TS modules, step by step | Medium, no user-visible risk if tests stay green | Maintainability, type safety, smaller bundles (code-split per screen) | **Recommended (Phase 3)** |
| C. Keep as is | None | None; debt grows | Only until Phase 3 |

Server-side work does not need Next.js: Supabase Edge Functions (free tier) cover webhooks, AI proxy and scheduled jobs. GitHub Pages stays suitable for the static front end. Partner/Business portals may be built in React later if their complexity justifies it; they would share the same Supabase project and RLS.

## 4. Built on branches, not live yet (Phase 4 `phase-4-market`, Phase 6 `phase-6-eco`)

Migrations 04–13 are tested locally and in CI (Postgres 16, `supabase/tests/run_local.sh`) but **not applied to staging or production** (that needs the Supabase SQL editor through the owner's browser; OWNER_TODO item 10). Until they are, the live app keeps the Phase 3 behaviour.

| Area | Server (migration) | Client |
|---|---|---|
| Services & prices | `provider_services`, `provider_save_service()`, `create_booking(p_service_id)` (04) | provider.html *Services & prices*; checkout picks a service |
| Availability | `availability_slots`, booking only on a free slot (05) | provider.html *Free times*; checkout shows only free times |
| Provider documents | private Storage bucket + `provider_documents` (06), approval/verification functions (07), application kinds (09) | provider.html *Documents/Application*; admin.html review queue with signed links |
| Commission | `provider_private.commission_pct`, `booking_commissions` (`charged` always false) (08) | admin.html commission per provider |
| Loyalty points | `loyalty_ledger` (append-only, earned by trigger when a booking is completed), `my_loyalty()`, `admin_adjust_loyalty()` (10); `admin_find_loyalty()`, `admin_loyalty_history()`, `created_by` hidden (13) | lazy screen `points`; admin.html *Loyalty points* |
| Journal backup | `journal_entries` (own rows, confirmed non-guest accounts only, no team access) (11) | journal screen *Cloud backup* (`YC.journalPush/Pull/Delete`) |
| Community tips | `community_tips`, `submit_tip()`, `delete_my_tip()`, `review_tip()`, `list_tips()` (12) | place pages *Tips from visitors*, lazy screen `mytips`; admin.html *Visitor tips* |

All writes for these go through `security definer` functions or own-row RLS; every team action is written to `audit_log` (without user-typed text). Branch order: `phase-6-eco` is built on `phase-4-market`, so Phase 4 reaches `main` first.
