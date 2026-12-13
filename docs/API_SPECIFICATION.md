# API specification

The app talks to Supabase through the auto-generated REST API (PostgREST), RPC (Postgres functions) and Realtime. Authorization is enforced by RLS. Below: what exists today, then what Phase 1 adds.

## Existing (production)
| Call | Who | Description | Notes |
|---|---|---|---|
| `auth.signInAnonymously` (+captcha) | visitor | guest account | Turnstile token |
| `auth.signUp / updateUser / signInWithPassword / signOut` | visitor, provider, team | email accounts | |
| `GET /providers?active=true` | anyone | provider list | **returns private columns (C5)** |
| `POST /bookings` | visitor | create booking | **client sets price & code (C1, C2)** |
| `PATCH /bookings?id=… {status:'cancelled'}` | visitor | cancel | any stage (C11) |
| `GET /bookings` | visitor (own), provider (own provider_id), admin | list | provider can read `start_code` (C1) |
| Realtime `bookings` UPDATE filter `user_id=eq.<uid>` | visitor | live status | |
| `POST /reports`, `/sos_events`, `/care_requests`, `/provider_applications`, `/reviews`, `/client_errors` | visitor (anon for errors) | inserts | statuses settable (C12); reviews unrestricted (C3) |
| `rpc is_admin()` | any signed-in | team check | |
| `rpc my_provider()` | provider | own provider row | |
| `rpc provider_set_status(p_booking, p_status, p_code, p_note)` | provider | accept / decline / start (code) / complete | returns ok, wrong_code, not_allowed, not_found, not_provider; no attempt limit |
| `rpc provider_set_topic(p_topic)` | provider | set ntfy topic | |
| Admin `GET/PATCH` on sos_events, reports, bookings, provider_applications, reviews, care_requests, providers, client_errors | team | dashboard | no audit log |

## Phase 1 (proposed contracts)
| RPC | Caller | Input | Output | Rules |
|---|---|---|---|---|
| `quote_booking(provider_id, scheduled_at, people)` | visitor | | `{unit_price, people, total, currency, fees}` | provider active, not demo, price from DB |
| `create_booking(provider_id, scheduled_at, people, meeting_point, client_ref)` | visitor | | `{booking_id, code}` (code returned once) | idempotent on client_ref; stores hash + price snapshot |
| `cancel_booking(booking_id)` | visitor | | ok / not_allowed | only own, before start |
| `verify_start(booking_id, code)` | provider | | ok / wrong_code / locked / expired | 5 tries → 30 min lock; logs event |
| `provider_set_status(...)` | provider | accept/decline/complete only | | start only via `verify_start` |
| `submit_review(booking_id, stars, text)` | visitor | | ok / not_eligible / duplicate | own completed booking, once |
| `ack_sos(sos_id)` / `resolve_sos(sos_id, note)` | team | | ok | records owner/time in audit |
| `my_provider_settings()` / `set_provider_alerts(topic)` | provider | | | reads `provider_private` |

Error format: text status codes from functions (as today) → move to `{ok:boolean, code:string}` JSON in Phase 3.

Later (Edge Functions): `POST /payments/checkout`, `POST /payments/webhook` (signature verified, idempotent), `POST /ai/chat` (rate/budget limited), `POST /notify`.
