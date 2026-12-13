# Testing strategy

## What exists (executed in this audit)
| Test | Tool | Covers | Runs in CI |
|---|---|---|---|
| `tests/smoke.py` | Playwright | 102 screen states (84 screens incl. 20 guides and 5 city pages) × 6 languages render without errors; guide booking (local); SOS hold opens the SOS sheet | Yes (`test.yml`, push to main) |
| Accessibility | axe-core (WCAG 2 A/AA) via Playwright | 15 main screens, light + dark + Arabic: 0 violations | No (manual) |
| Performance | Lighthouse 12 mobile | Live site: Perf 63–72, A11y 100, BP 96–100, SEO 100 | No (manual) |
| CSP | Playwright console listener | 21 screens, 0 policy violations | No (manual) |
| DB function check | SQL `DO` block with rollback | provider status flow (13 Dec) | No (manual) |

**Gap:** the smoke test runs with the cloud disabled, so **no automated test touches Supabase**: no registration, login, booking sync, provider acceptance, review, SOS delivery, RLS or offline-sync tests.

## Target
| Level | Tool | Where it runs |
|---|---|---|
| Unit (pure functions: planner, sun times, price bars, distance) | Vitest (after Phase 3 module build) | CI |
| Database / security (every policy & function) | pgTAP or plain SQL assertions | CI against a fresh local Supabase (supabase CLI in Docker) |
| Integration (cloud.js ↔ Supabase) | Playwright with real staging project | CI on `develop` |
| End-to-end journeys | Playwright | CI on `develop`; smoke on `main` |
| Accessibility | axe-core in Playwright | CI, fail on any violation |
| Performance budget | Lighthouse CI (LCP < 4 s, TBT < 300 ms on simulated mobile) | CI warn → fail later |
| Mobile responsiveness | Playwright at 360, 390, 820, 1366 px, screenshots diffed | CI |

## Journeys to automate (minimum, per the brief)
Registration · Login · Language selection · Search · Destination discovery · Trip creation · Booking · Provider acceptance · Secure booking verification (code, lockout) · Payment (when built) · Refund (when built) · Cancellation · Review submission (only after completion) · Provider onboarding · Administrative access (admin vs non-admin) · SOS delivery + acknowledgement · Offline queue → sync without duplicates.

## Rules
- A failing critical test blocks merge to `main`. No skipped tests without an issue link.
- Every bug fix adds a test that would have caught it.
- Security tests are written before the fix (they must fail on the current production schema).
