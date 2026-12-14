# Feature backlog

Status values: **Done** (working, tested) · **Partial** · **Sample** (demo data) · **Simulated** · **Planned**.
Priorities: P0 security/stability · P1 core UX & commerce · P2 AI/advanced planning · P3 community/loyalty/premium · P4 experimental.

> The "200-feature Yalla catalogue" named in the master instruction was not found in the repo, the project files or searchable chats. This backlog is seeded from the audit and the brief's domains. When the catalogue is shared, each item will be mapped to an ID below or added.

Each item below carries the required fields in short form: **Story** (user story), **Biz** (business purpose), **Deps**, **BE** (backend), **FE** (frontend), **Sec** (security), **AC** (acceptance criteria), **Tests**.

## P0 — Security, stability, essentials

| ID | Feature | Status | Story / Biz | Deps | BE | FE | Sec | AC | Tests |
|---|---|---|---|---|---|---|---|---|---|
| P0-01 | Server-generated hashed start code | Done (live) | Traveller proves service started; provider cannot fake it / trust | — | `create_booking` makes code, stores hash; `verify_start` with 5 tries, expiry | Show code once + in booking detail | C1 | Provider cannot read code; 6th wrong try locked | SQL tests + E2E on staging |
| P0-02 | Server-side pricing & price snapshot | Done (live) | Price shown = price charged / disputes | P0-01 | `create_booking` reads price | Checkout reads quote from server | C2 | Forged total rejected | SQL |
| P0-03 | Idempotent booking creation | Done (live) | No double bookings | P0-02 | unique client_ref | send client_ref | C10 | 2 calls → 1 row | SQL |
| P0-04 | Genuine reviews only | Done (live) | Trustworthy ratings | P0-02 | policy + function | rate only completed | C3 | review w/o completed booking rejected | SQL |
| P0-05 | Demo/real separation | Done (live) | No booking of fake people | — | `is_demo` | badge, block | C4 | demo not bookable | SQL + E2E |
| P0-06 | Provider private data | Done (live) | Privacy | — | `provider_private` | provider app reads via RPC | C5 | anon cannot read | API test |
| P0-07 | Truthful SOS status + acknowledgement + escalation | Done (live): honest states, team acknowledge, 3-step re-alert. No phone call/SMS escalation yet | Real emergency workflow | — | ack/owner columns, escalation cron | sending/delivered/seen states | C7 | offline SOS never says "sent" | E2E |
| P0-08 | Honest copy (24/7, guarantee) | Done (live) | Legal/trust | — | — | text | C8 | no unbacked claim | review |
| P0-09 | Confirmed-email check for admin/provider | Done (live) | Prevent impersonation | Auth setting | functions | — | C9 | unconfirmed ≠ admin | SQL |
| P0-10 | Cancellation rules | Done (live) | Fairness | P0-02 | `cancel_booking` | button state | C11 | cancel after start rejected | SQL |
| P0-11 | Locked status columns on insert | Done (live): bookings/reviews via functions only; reports, SOS, care, applications forced to first status | Integrity | — | privileges | — | C12 | status forced | SQL |
| P0-12 | Audit log | Done (live) | Accountability | — | table + triggers | admin view | C13 | each change logged | SQL |
| P0-13 | Revoke anon grants; error-log rate limit | Done (live) | Defence in depth | — | grants | — | C14, C15 | anon permission error | API |
| P0-14 | Backups + restore drill | Partly: in-database snapshot + restore drill done; weekly encrypted pg_dump workflow ready, needs 2 secrets from owner | Recover from loss | owner secret | pg_dump Action | — | C6 | restore succeeds on staging | drill log |
| P0-15 | Staging env + protected main | Partly: staging project live; main protection waiting for owner email code; no staging web host yet | Safe releases | owner | 2nd Supabase project | preview deploy | — | PR-only main | CI |
| P0-16 | Migration framework | Done | Repeatable DB changes | P0-15 | migrations/rollback dirs | — | — | applied list recorded | CI |
| P0-17 | Backend test suite in CI | Done (CI green) | No regressions | P0-15 | SQL tests | signed-in E2E | — | CI red on failure | CI |

## P1 — Core UX and commerce

| ID | Feature | Status | Notes |
|---|---|---|---|
| P1-01 | Discovery: 26 places, 5 cities, photo cards, map, filters | Done | Expand to more cities/places with sourced data |
| P1-02 | Official prices/hours with sources for every place | Partial | 17 sourced; Cairo museums still sample |
| P1-03 | Trip planning (itinerary, planner, day picker, travel times) | Done | Planner rule-based |
| P1-04 | Accounts (guest → email), profile sync | Done | Add Google/Apple sign-in later |
| P1-05 | Provider onboarding & verification workflow | Partial | Application form + manual approval; needs documents upload, checklist, verified badge from verifications table |
| P1-06 | Listings & availability (guides, experiences) | Planned | Replaces free-text bookings |
| P1-07 | Online payments (gateway-hosted), webhooks, receipts | Planned | Needs gateway account (cost: % per transaction) |
| P1-08 | Refunds via gateway with audit | Planned | After P1-07 |
| P1-09 | Commission rules & provider earnings statements | Planned | After P1-07 |
| P1-10 | Notifications (in-app inbox, email; push via web push) | Partial | ntfy for team/providers only |
| P1-11 | Support tickets with owner & SLA | Partial | Reports exist, no owner/SLA |
| P1-12 | Hotels & restaurants with real partners | Sample | Needs merchants (P1-13) |
| P1-13 | Merchant accounts & listings (Yalla Business) | Planned | Shares listings model |
| P1-14 | Ride/transfer booking with real partners | Simulated | Remove simulation until a transport partner exists |
| P1-15 | Search across places, tools, guides | Done (client) | Server search later |
| P1-16 | Offline + sync | Done | Conflict rules to document |
| P1-17 | Accessibility (WCAG AA), RTL, 6 languages | Done | Keep in CI |
| P1-18 | Design system + premium redesign | Planned (Phase 2) | See DESIGN_SYSTEM.md |

## P2 — AI, advanced planning, personalisation
| ID | Feature | Status | Notes |
|---|---|---|---|
| P2-01 | AI concierge (chat) via Edge Function | Planned | Grounded on Yalla data; never invents prices/availability; rate & budget limits |
| P2-02 | AI itinerary generation | Planned | Uses deterministic planner for times/distances |
| P2-03 | Menu/sign translation from photo | Planned | Vision model via backend |
| P2-04 | Landmark recognition | Planned (P4 candidate) | |
| P2-05 | Personalised recommendations | Partial | "Right now" rules; add preference model |
| P2-06 | Voice | Partial | Browser speech search + TTS |
| P2-07 | Disruption assistance (closures, weather, strikes) | Planned | Needs trusted feeds |

## P3 — Community, loyalty, premium
| ID | Feature | Status |
|---|---|---|
| P3-01 | Yalla Plus subscription | Planned |
| P3-02 | Loyalty points ledger | Planned |
| P3-03 | Memories: passport stamps, journal, postcards | Done (phone only) — add cloud backup |
| P3-04 | VIP concierge | Planned |
| P3-05 | Sponsored listings (clearly labelled) | Planned |
| P3-06 | Traveller community tips (moderated) | Planned |

## P4 — Experimental
| ID | Feature | Status |
|---|---|---|
| P4-01 | AR landmark overlays | Planned |
| P4-02 | Fraud detection on bookings/reviews | Planned |
| P4-03 | Offline AI phrase assistant | Planned |
- Team dashboard (admin.html) in Arabic for the Egypt team (D-016).
