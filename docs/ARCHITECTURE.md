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
| Monitoring | Daily uptime ping (GitHub Action); `client_errors` table | `uptime.yml` |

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
