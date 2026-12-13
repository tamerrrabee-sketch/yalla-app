# Yalla – Phase 0 Audit Report

Date: 14 December 2026 · Auditor: Claude (acting CTO) · Scope: repository `tamerrrabee-sketch/yalla-app` at commit `9a49097` (production `main`), the live site, and the live Supabase project `mvpwzobxuijvntcgvdru` (read-only checks only).

**Nothing was changed in production during this audit.** The hourly automatic improvement task was paused before the audit started.

---

## 1. Executive summary

Yalla today is a **feature-rich, well-tested static web app (PWA + Android APK) with a thin, partly-finished backend**. The visitor-side experience is broad and polished (84 screens, 6 languages, offline, accessible). The marketplace side — real providers, pricing, payments, reviews, emergency handling — is **not production-safe yet**.

| Area | Verdict |
|---|---|
| Visitor app (discovery, planning, tools) | Works; most data is on the phone; a lot of content is real and sourced, some is sample |
| Accounts | Works (Supabase Auth, anonymous guest → email account, Cloudflare Turnstile captcha) |
| Bookings | Works end-to-end with the provider app, **but has 3 critical security flaws** (start code readable by the provider, price set by the phone, sample providers bookable) |
| Payments / refunds | **Not implemented** (cash to the provider on the day; "refund within 48 h" promise has no process behind it) |
| Reviews | Works technically, **but anyone can post unlimited reviews for any provider** and move the rating |
| SOS | Records location and alerts the team phone (if configured) — **no acknowledgement, escalation or ownership**; the app tells the visitor the alert was "sent to the Yalla team" even when it is only queued offline |
| Provider app, team dashboard | Work for the basic flow; no audit history |
| Database backups | **None** (Supabase Free plan has no automatic backups) |
| Code maintainability | Weak: one 462 KB HTML file produced by 21 layered string-patch scripts |
| Tests | Good UI smoke test in 6 languages; **no backend, security or database tests** |

**Recommendation:** do Phase 1 (security and data integrity) before any further visual or feature work. The five Phase-1 items in §7 are small, server-side and reversible.

---

## 2. How this audit was done (evidence)

Executed during the audit:
- Read every tracked file except photos/icons: `prototype/src.html`, 21 `tools/enhance_v*.py` build scripts, `index.html` (built), `admin.html`, `provider.html`, `js/cloud.js`, `sw.js`, `manifest.webmanifest`, `capacitor.config.json`, `package.json`, `supabase/schema.sql`, `supabase/v7_providers.sql`, 4 GitHub workflows, `tests/smoke.py`.
- Live read-only REST requests to Supabase with the **public** anon key (the same key every visitor's phone has) to see what an unauthenticated person can read (§5.2).
- Ran the existing smoke test (102 screen states and 2 key flows in 6 languages, cloud disabled): passes. Ran axe-core WCAG A/AA on 15 screens in light, dark and Arabic: 0 violations. Lighthouse (mobile, live site): Performance 63–72, Accessibility 100, Best practices 96–100, SEO 100.

Not executed (cannot be, or would touch production):
- Supabase dashboard settings (Auth email-confirmation setting, captcha enforcement, rate limits, the `ntfy_topic` row) — need the owner's dashboard access.
- Any write to the production database, any provider sign-in, any SOS to the real team topic.
- Android APK install on a device. iOS: no build exists.
- Database restore (there is no backup to restore — §6).

Where this report says "confirmed live" it was observed; "from code" means read in source but not exercised against production.

---

## 3. Architecture as built

```
GitHub repo (main)
  ├─ prototype/src.html ─┐
  ├─ tools/enhance_v2…v22.py (string patches) ─► tools/build_index.py ─► index.html (462 KB, inline JS+CSS)
  ├─ lang/*.json, lang/*-x.json (fr/de/ru/zh texts, loaded on demand)
  ├─ js/cloud.js (Supabase client, ES module from esm.sh)
  ├─ admin.html (team dashboard)   provider.html (provider app)
  ├─ sw.js (service worker, offline)   manifest.webmanifest (PWA)
  └─ .github/workflows: pages.yml (deploy), android.yml (APK), test.yml (smoke), uptime.yml (daily ping)
        │ push to main
        ▼
GitHub Pages (gh-pages branch)  ◄── visitors, providers, team (browsers / installed PWA)
GitHub Releases "android-latest" ◄── Yalla.apk (Capacitor 7, debug-signed)
        │
        ▼
Supabase (Free plan): Postgres + RLS, Auth (anonymous + email), Realtime, pg_net → ntfy.sh push alerts
Third-party free APIs called from the phone: Open-Meteo, Aladhan, Nager.Date, Overpass/OSM tiles, open.er-api.com, api.qrserver.com, Cloudflare Turnstile
```

Key facts:
- **No server code of our own.** All business logic is in the browser or in Postgres functions/policies.
- **State lives on the phone** (`localStorage`, key `yalla-v1`); cloud sync is an outbox that retries.
- **Build = text patching.** Each `enhance_vN.py` does exact-string replacements on the previous output and asserts the anchor exists. It works and is tested, but any refactor of an earlier layer can break later layers; `enhance_v19.py` must run last.
- **Android APK is a debug build** (`assembleDebug`), not signed for Play Store; iOS only as PWA.
- **Deployment:** every push to `main` deploys to production immediately. There is no staging environment and `main` is not protected. (A `develop` branch was created during this audit; see §8.)

---

## 4. Feature inventory — real state

Legend: **Working** = implemented and exercised by tests or manual checks · **Backend** = writes to Supabase · **Sample** = shipped with invented/demo data (labelled or not) · **Simulated** = the UI pretends something happens that does not · **UI-only** = screen exists, no real function · **Planned** = not implemented.

### 4.1 Visitor app (index.html)

| Feature | State | Notes |
|---|---|---|
| Onboarding (name, nationality, dates, purpose, budget, step-free) | Working | Stored on phone; synced to `profiles` |
| 6 languages incl. full Arabic RTL | Working | EN/AR built in; FR/DE/RU/ZH loaded on demand |
| Explore 26 places, 5 cities, photo cards, filters, map (Leaflet/OSM) | Working | Photos from Wikimedia with credits |
| Opening hours / entry prices | Partly real | 14 places + Pyramids, Citadel, GEM have official prices with source links; Egyptian Museum, Coptic Cairo, Al-Azhar Park etc. still **Sample** (labelled) |
| City pages, best-time strip, golden hour, live weather | Working | Weather from Open-Meteo (free, rate-limited per IP) |
| Smart trip planner | Working | Rule-based (not AI); can pair far-apart sights (Abu Simbel + Philae) |
| My Trip itinerary, day picker, travel times, saved trips, print, calendar export, share link/QR | Working | On phone; share link encodes plan in URL |
| Right-now suggestions | Working | From time, hours, sunset, plan |
| Hospitals (Care) | Real data | 3 JCI hospitals with sources; "Request quote" → `care_requests` (**Backend**, manual handling by team) |
| Guides list + booking | **Sample + Backend** | 5 sample providers in production DB, marked `verified=true` with invented ratings (e.g. 4.9 from 212). Bookings to them are real DB rows nobody fulfils |
| Ride booking (Move) and ride tracking | **Simulated** | Prices are sample ranges; driver progress screen is animated; "chat" message is a demo toast; no driver receives anything |
| Airport pickup | **Simulated** | Creates a booking with no provider |
| Stay (hotels), Eat (restaurants) | **Sample** | Labelled "Sample" |
| Fair-price list | **Sample** ranges | Labelled |
| Visa guide | Static guidance | Labelled "sample guidance, confirm on official portal" |
| Flight update card | **Sample** | Labelled |
| Payments | **Not implemented** | "Confirm booking" = pay cash on the day; "Online payment is coming soon" |
| Refunds | **UI-only / promise** | "Yalla Guarantee … refund you within 48 hours" — no refund process, no money flow |
| Reviews / rating a provider | **Backend**, insecure | See §5 C3 |
| Reports / complaints | **Backend** | → `reports`, team dashboard, ntfy alert |
| SOS (hold 3 s) | **Backend**, partial | See §5 C9 |
| Emergency numbers, cards, fake call, safe-ride check-in (WhatsApp to own contact), embassy finder, nearby pharmacies/ATMs | Working | Embassy/nearby via Overpass (free, can be slow) |
| Money: converter, budget, spending, tipping, bill split | Working | Rates from open.er-api.com (free) |
| Phrasebook (TTS), quiz, signs, numbers, big text | Working | |
| Passport stamps, journal, postcard maker | Working (phone only) | |
| Offline | Working | Service worker: app shell, thumbnails, hero photos cached; network-first for app files |
| Accounts (guest → email) | **Backend** | Anonymous sign-in with Turnstile captcha; upgrade keeps bookings |
| "24/7 support" claim | **Not true yet** | Text "SOS and 24/7 support, wherever you are" on welcome/home |

### 4.2 Provider app (provider.html)

| Feature | State |
|---|---|
| Sign in (email + password, Turnstile) | Backend, working |
| Link provider ↔ account | Team types the provider's email in the dashboard (`providers.login_email`) |
| See own bookings, accept/decline with note, start with code, complete | Working (tested earlier against live DB in a rolled-back transaction) |
| Earnings KPI | Sum of `total_egp` (client-supplied, see C2) |
| Phone alerts (ntfy topic per provider) | Working; topic readable by anyone (see C5) |
| Self-registration, listings, availability, pricing, payouts | **Planned** (only an application form in the visitor app) |

### 4.3 Team dashboard (admin.html)

| Feature | State |
|---|---|
| Sign-in, `is_admin()` email allow-list | Working |
| SOS map + list, complaints, bookings, applications, reviews, care requests, providers, app errors | Working (read/update) |
| Approve application → create provider | Working |
| Audit history of team actions | **Planned** |
| Incident ownership / acknowledgement / escalation | **Planned** |

### 4.4 Platform

| Item | State |
|---|---|
| PWA install, shortcuts, deep links (`?go=place&id=…`) | Working |
| Android APK (Capacitor 7, debug build) | Builds in CI; not Play-signed; not installed/tested on a device during this audit |
| iOS | PWA only |
| CSP, referrer policy | Present (meta tag; `unsafe-inline` required by the single-file app) |
| Uptime check | Daily GitHub Action |
| Error log | `client_errors` table (anyone can insert) |
| Analytics, monitoring/alerting | **Planned** |

---

## 5. Security findings

Severity: **Critical** = abuse possible today with real impact · **High** = serious once real providers/money exist · **Medium** · **Low**.

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| C1 | **Critical** | **Booking start code is readable by the provider.** `bookings.start_code` is stored in plain text; the policy "provider reads own bookings" lets the provider `select` every column (the provider app does not request it, but the provider's own token can). Realtime also streams full rows. The code is 4 digits from `Math.random()` on the phone, and `provider_set_status` has **no attempt limit** → 10,000 guesses at most. The code therefore proves nothing. | From code: `v7_providers.sql` policy + function; `index.html` `newCode()` |
| C2 | **Critical** | **Price and description are set by the phone.** `insertBooking` sends `total_egp`, `title`, `subtitle` from the client; nothing checks them against `providers.price_egp`. A visitor can create a booking at any price; the provider sees and earns that figure. | From code: `js/cloud.js insertBooking`; no server check in SQL |
| C3 | **Critical** | **Reviews are not tied to real bookings.** Policy "own reviews" allows any signed-in user — including unlimited anonymous guests — to insert reviews for any provider with any stars (and edit or delete them); every insert re-computes the public rating through the `refresh_provider_rating` trigger. | From code: `schema.sql` policy + `refresh_provider_rating` |
| C4 | **Critical** | **Sample providers are live and bookable**, marked `verified=true` with invented ratings/review counts. Visitors can book people who do not exist. This also contradicts "no fake reviews/statistics". | **Confirmed live**: 5 providers (mona, salma, ahmed, hassan, youssef) returned by the public API with ratings 4.7–4.9 and 98–301 reviews |
| C5 | **High** | **Provider private fields are public.** `providers` select policy is per-row only, so anyone (not signed in) can read `login_email` and `ntfy_topic`; knowing a topic lets anyone read that provider's booking alerts. | **Confirmed live**: columns returned to an anonymous request (values currently empty because no provider is linked yet) |
| C6 | **High** | **No backups.** Supabase Free plan does not include automatic backups; no export job exists. | Supabase pricing/docs (see §6) |
| C7 | **High** | **SOS overstates delivery.** "Your SOS and location have been sent to the Yalla team" is shown even when the request failed and is waiting in the offline outbox. No acknowledgement back to the visitor, no escalation if nobody responds, no incident owner. Visitors can also insert an SOS with `status='closed'`. The app advertises "24/7 support" without a staffed rota. | From code: `index.html` SOS overlay, `cloud.js enqueue`, `schema.sql sos_events` |
| C8 | **High** | **Refund promise without process.** "If anything goes wrong, we fix it or refund you within 48 hours" — no payments exist, so no refund mechanism exists. Consumer-protection risk. | From code: `guaranteeD` text |
| C9 | Medium | **Provider/admin identity relies on email in the token.** Must be backed by "Confirm email" being ON in Supabase Auth, otherwise someone could sign up with a provider's or admin's email. Not verifiable without dashboard access. `my_provider_id()` excludes anonymous users; `is_admin()` does not check `email_confirmed_at`. | From code; dashboard setting unverified |
| C10 | Medium | **Duplicate bookings.** The outbox retries an insert if the response is lost; `local_id` is not unique, so the same booking can be created twice. | From code |
| C11 | Medium | **Visitor can cancel at any stage** (even started/completed), and the cancel policy allows changing other columns at the same time. | From code: policy "own bookings cancel" |
| C12 | Medium | **Status fields settable on insert**: `reports.status` (e.g. 'refunded'), `sos_events.status`, `care_requests.status`, `provider_applications.status`. | From code |
| C13 | Medium | **No audit history** of team or provider actions (who changed a booking, closed an SOS, approved a provider). | From code |
| C14 | Low | Default Supabase grants give `anon` table privileges on private tables (RLS still blocks rows). Defence in depth: revoke. | **Confirmed live**: anonymous `select` on `bookings` returns `[]` rather than a permission error |
| C15 | Low | `client_errors` accepts unlimited anonymous inserts (storage spam). | From code |
| C16 | Low | CSP needs `'unsafe-inline'` because the app is one inline script; CSP is a meta tag (no `frame-ancestors`). | From code |
| C17 | Info | Secrets: only the publishable anon key and the Turnstile **site** key are in the repo (both public by design). No `service_role` key, DB password or team ntfy topic found in any tracked file. | Searched all tracked files |
| C18 | Info | Payments, payment webhooks, idempotency, settlements: **not applicable yet** (no online payments). Must be designed before any payment work. | — |

---

## 6. Database assessment

Tables (11): `profiles`, `providers`, `provider_vetting` (private), `bookings`, `reports`, `sos_events`, `reviews`, `provider_applications`, `care_requests`, `admins`, `app_settings`, `client_errors`.

Strengths: RLS enabled on every table; security-definer functions use `set search_path`; provider status changes go through one checked function; length/format constraints added (marked `NOT VALID`, i.e. not yet validated against old rows).

Gaps:
- **Migrations:** two hand-run SQL files, no migration history table, no rollback scripts, no record of what has been applied to production (v7 was applied on 13 Dec 2026).
- **Data model:** `providers.id` is a text slug; bookings store free-text title/subtitle/price instead of a price snapshot linked to a listing; no listings/services, availability, payments, payouts, commissions, audit or notifications tables; `scheduled_for` is text, not a timestamp.
- **Indexes:** none beyond primary keys and `providers_login_email_key`. Bookings by `provider_id`, `user_id`, `status` will need indexes as volume grows.
- **Integrity:** reviews not linked to completed bookings; `reports.booking_id` optional; demo rows mixed with real data.
- **Backups:** Supabase states that daily backups are for Pro, Team and Enterprise projects; the Free plan does not include automatic backups. Restore has therefore **not** been verified and cannot be until a backup exists. Interim free option: a scheduled `pg_dump` (needs the DB connection string as a GitHub secret — owner action).
- **Retention:** no policy for SOS locations, error logs, guest accounts.

---

## 7. Phase 1 proposal (security, data integrity, stability) — needs your approval

All server-side, each with a migration and a rollback script, tested first on a **separate free Supabase staging project**:

1. **Booking code**: generate on the server, store only a hash, verify in `provider_set_status` with 5-attempt lock and expiry, hide the column from providers and realtime; show the code only to the visitor. (C1)
2. **Server-side booking creation**: new `create_booking()` function takes provider + date + people, reads the price from `providers` (later: listings), writes a price snapshot; direct inserts blocked. Unique `(user_id, local_id)` for idempotency. (C2, C10)
3. **Reviews**: only for the visitor's own **completed** booking, one per booking, no edits after 7 days, moderation flag; rating recomputed from approved reviews. (C3)
4. **Demo separation**: `is_demo` flag; sample providers hidden from booking (shown as clearly labelled examples, or removed), fake ratings reset. App copy: remove "24/7", rewrite the guarantee and the SOS confirmation to tell the truth. (C4, C7, C8)
5. **Privacy & hardening**: move `login_email`/`ntfy_topic` to a private table; revoke anon grants; lock status columns on insert; cancel only before start; `email_confirmed_at` check in `is_admin()`/`my_provider_id()`; audit-log table + triggers for bookings/SOS/providers. (C5, C9, C11–C14)
6. **Backups**: weekly `pg_dump` GitHub Action to a private repo/artifact (needs one secret from you), plus a documented, tested restore into the staging project. (C6)
7. **Tests**: database tests for every policy/function above (pgTAP or SQL test script run in CI against staging) + extend the browser test with a signed-in booking → provider accept → code → complete journey on staging.

Estimated infrastructure cost: **$0** (second free Supabase project for staging, GitHub Actions free minutes). Owner actions needed: create the staging Supabase project (or let me guide you), confirm Auth settings, add one GitHub secret for backups, approve the production migration window.

---

## 8. Protection status (requested in §4 of the brief)

| Item | Status |
|---|---|
| Complete source backup | Done: `yalla-app-source-2026-12-14.zip` (git archive of `main`, 4.2 MB) delivered with this report; full history is also in Git |
| Backup tag | Created locally (`backup/2026-12-14-pre-phase1`); **pushing tags is blocked by this environment's network policy** — please create a release/tag from GitHub, or keep the zip |
| Development branch | Done: `develop` pushed (same commit as `main`) |
| Audit branch | `phase-0-audit` holds these documents; not merged to `main`, so nothing is deployed |
| Protected production branch | **Not done — needs your approval** (GitHub → Settings → Branches → protect `main`: require pull request + passing "Test app"). Changing repository settings is your call |
| Staging environment | **Not yet** — proposal: second free Supabase project + deploy `develop` to a GitHub Pages preview path or a free Cloudflare Pages project |
| Existing deployments documented | Yes: see DEPLOYMENT_GUIDE.md |
| Database backup and restore verified | **No** — no backup exists on the Free plan (C6) |
| Working functionality recorded | Yes: §4 and the smoke test |
| Automatic improvement task | **Paused** (it deployed straight to production, which conflicts with the new rules) |

---

## 9. Architecture recommendation (summary; details in ARCHITECTURE.md)

Do **not** migrate to Next.js now. The cost would be a rewrite of 84 screens and 6 languages, with no security benefit — the security fixes are database-side. Instead:

1. Phase 1: server logic in **Postgres functions + Supabase Edge Functions** (free tier) — no new hosting needed.
2. Phase 3: replace the string-patch build with a **Vite + TypeScript module build** of the same vanilla app (screen by screen, tests green at every step). Introduce a component library and design tokens there.
3. Consider React/Next.js only for the Partner/Business portals or SEO content pages, when there is a concrete need; host those on Vercel/Cloudflare Pages free tiers.

---

## 10. Things I could not find

- The **"200-feature Yalla catalogue"** referenced in the brief is not in the repository, the Claude project files, or past chats I can search. FEATURE_BACKLOG.md is seeded from what exists plus the brief's domains; please share the catalogue and I will map it item by item.
