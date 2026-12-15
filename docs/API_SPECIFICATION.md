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

## Phase 4 (marketplace, no payments) — as built
| RPC / table | Caller | Input | Output | Rules |
|---|---|---|---|---|
| `provider_services` (select) | anyone | | rows | anon/visitors see only `active` services of active, non-sample providers; a provider sees all own rows; team sees all. No direct insert/update/delete for any API role. |
| `provider_save_service(p_id, p_title_en, p_title_ar, p_duration_min, p_price_egp, p_active, p_sort)` | provider | `p_id` null = new | `ok:<id>` / `not_provider` / `not_found` / `bad_title` / `bad_duration` / `bad_price` / `too_many` | own rows only; 15–1440 min; 1–1,000,000 EGP; ≤20 services; every create/edit audit-logged with old→new price |
| `create_booking(p_client_ref, p_provider_id, p_scheduled_for, p_visitor_name, p_meeting_point, p_service_id)` | visitor | `p_service_id` optional | as Phase 1 | Phase 1 rules kept; if the provider lists active services, a service is required (`service_required`), it must be the provider's and active (`service_unavailable`); price and snapshot (title, duration, price) come from that row; later price edits never change existing bookings |
| `list_free_slots(p_provider_id, p_from, p_days)` | anyone (anon too) | `p_days` 1–60, default 30 | `slot_id, starts_at, ends_at, places_left` (≤200, by time) | only open, future slots of active non-sample providers with places left; the slot table itself is not readable by anon/visitors |
| `availability_slots` (select) | provider, team | | rows | a provider sees own slots; team sees all; no direct insert/update/delete for any API role |
| `provider_save_slot(p_id, p_starts_at, p_ends_at, p_capacity, p_open)` | provider | `p_id` null = new | `ok:<id>` / `not_provider` / `not_found` / `bad_time` / `bad_capacity` / `overlap` / `has_bookings` / `too_many` | own slots only; future, ≤180 days ahead, ≤24 h long; 1–50 places; no overlap with own slots; a slot with live bookings keeps its times and cannot drop below the places taken (it can be closed); ≤500 future slots; audit-logged |
| `provider_delete_slot(p_id)` | provider | | `ok` / `not_provider` / `not_found` / `has_bookings` | only own slots with no live bookings; audit-logged |
| `create_booking(…, p_service_id, p_slot_id)` (step 2) | visitor | `p_slot_id` required | as Phase 1 | all rules above kept; then `slot_required`, `slot_unavailable` (not this provider's, closed, or started), `slot_full`, `slot_too_short` (service longer than the slot); the slot row is locked in the same transaction (a second visitor waits, then gets `slot_full`); `scheduled_for` is written by the server from the slot time (Cairo), `p_scheduled_for` from the app is ignored; cancelled/declined bookings free their place |
| Storage bucket `provider-docs` (step 3) | applicant, provider, team | path `<own user id>/<file>` | — | **private** (no public URLs; files opened with a signed URL the storage server issues only to the owner or the team); ≤10 MB; PDF, JPEG, PNG, WebP. Upload only into the caller's own folder and only by a provider or someone with an open (not rejected) provider application; no update/delete policy (files are kept as evidence) |
| `provider_documents` (select) | owner, team | | rows (kind, status, review_note, reviewed_at, …) | owner sees own rows incl. the team's reason for a rejection; team sees all; no direct writes for any API role |
| `register_provider_document(p_kind, p_path, p_file_name)` | applicant, provider | kind: `national_id`, `passport`, `guide_licence`, `tourism_permit`, `driving_licence`, `vehicle_licence`, `medical_licence`, `insurance`, `other` | `ok:<id>` / `sign_in_required` / `not_applicant` / `bad_kind` / `bad_path` / `no_file` / `bad_type` / `too_big` / `duplicate` / `too_many` | the file must already be uploaded by the caller in their own folder; size and type are read from the stored file, not the app; ≤20 pending/accepted documents; status starts `pending`; audit-logged (`document.submit`) |
| `withdraw_provider_document(p_id)` | owner | | `ok` / `not_found` / `not_pending` | only own pending documents → `withdrawn`; audit-logged |
| `review_provider_document(p_id, p_decision, p_note)` | team | `accepted` / `rejected` | `ok` / `not_team` / `bad_decision` / `note_required` / `not_found` / `not_pending` | pending only, decision final; a rejection needs a reason (≥3 chars) the owner can read; reviewer email and time stored; audit-logged (`document.accept` / `document.reject`) |
| `approve_provider_application(p_app, p_provider_id, p_price_egp, p_service_en, p_service_ar)` | team | provider id `^[a-z0-9][a-z0-9_-]{1,39}$`, price 1–1,000,000 EGP, service 2–120 chars | `ok:<provider id>` / `not_team` / `not_found` / `closed` / `no_account` / `account_unconfirmed` / `email_in_use` / `bad_id` / `id_taken` / `bad_price` / `bad_service` / `documents_incomplete:<missing,…>` | needs the required documents **accepted**: identity (national ID or passport) + `guide_licence` for a guide, `driving_licence` for a driver; creates the provider linked to the applicant's own confirmed sign-in email, `verified = true`, `active = false` (team lists it later), rating 0, not a sample; links the applicant's documents; application → `approved` (final); audit-logged (`application.approve`, `provider.verify` with the accepted document kinds) |
| `reject_provider_application(p_app, p_reason)` | team | reason ≥3 chars, shown to the applicant | `ok` / `not_team` / `note_required` / `not_found` / `closed` | application → `rejected` (final; the applicant can no longer upload); audit-logged (`application.reject`) |
| `admin_set_provider_verified(p_provider, p_verified, p_note)` | team | | `ok` / `not_team` / `not_found` / `bad_decision` / `demo_provider` / `note_required` / `documents_incomplete:<…>` | verify only with the required documents accepted (linked to the provider or its sign-in user); never a sample provider; unverify needs a reason; audit-logged (`provider.verify` / `provider.unverify`) |
| `my_provider_application()` | signed-in | | jsonb or null: `id`, `status`, `kind` (as applied: guide, driver, camel, felucca, hotel, clinic, other; unknown → guide), `created_at`, `reason` (rejections only), `provider_id`, `decided_at`, `required`, `missing`, `documents[]` | own latest application only |
| direct table writes | team | | error `use_approval_flow` / `application_closed` / `use_verification_flow` / `kind_not_listable` (hotel/clinic/other provider set `active`, migration 09) | the dashboard can still set `new`/`called`/`vetting` and `active`; `approved`/`rejected`, decision fields and `verified = true` only through the functions above; a direct insert with `verified = true` is stored as `false` |
| `admin_set_commission(p_provider, p_pct)` | team | 0–50 %, ≤2 decimals; `null` clears | `ok` / `not_team` / `not_found` / `demo_provider` / `bad_pct` | rate stored in `provider_private` (team-read only; not in `my_provider()`); audit-logged (`provider.commission`, old → new) |
| `booking_commissions` (select) | team | | `booking_id`, `provider_id`, `commission_pct`, `base_egp`, `commission_egp`, `charged` (always false), `created_at` | written by a trigger on each new booking whose provider has a rate (rate × server price, rounded); no row when no rate; old rows keep their rate; visitors, providers and anon cannot read it; **nothing is charged** |

## Phase 6 (ecosystem, no paid membership) — as built

| RPC | Who | Returns |
|---|---|---|
| `my_loyalty()` | signed-in visitor | one row: `balance`, `earned` (from completed bookings), `rows_count` — own rows only |
| `admin_adjust_loyalty(p_user uuid, p_points int, p_note text)` | team (`is_admin()`) | `ok` · `not_team` · `not_found` · `bad_points` (0 or \|n\| > 100000) · `note_required` (< 3 chars) · `below_zero` |
| `admin_find_loyalty(p_query text)` | team (`is_admin()`); others get no rows | Exact account id or email (case-insensitive, trimmed) → at most one row `user_id, email, balance, earned, rows_count`; partial text → no rows. Each hit audit-logged (`loyalty.lookup`). Migration 13 |
| `admin_loyalty_history(p_user uuid)` | team; others get no rows | Ledger rows newest first (≤ 200) incl. `created_by` (team email or `system`). Migration 13. `loyalty_ledger.created_by` is not selectable through the table (column grants) |

Ledger rows are read with `select` on `loyalty_ledger` (RLS: own rows; team all). Points are never written by the client. App side (Phase 6 step 6a, `js/cloud.js`): `YC.myPoints()` → `my_loyalty()` + own rows of `loyalty_ledger` (`id, points, reason, note, booking_id, created_at`; `eq user_id`, newest first, ≤100; `created_by` deliberately not read) → `{ok, sum:{balance, earned}, rows}`. Screen `points` (linked from My bookings when the cloud is connected); read only. Known gap: RLS still lets a visitor select `created_by` on own team-correction rows (a team member's email) — to be closed with a column grant in the next database migration.

Journal backup (migration 11): table `journal_entries` through PostgREST — `select` own rows; upsert `{user_id, day_index, body}` with `on_conflict=user_id,day_index` (RLS requires `user_id = auth.uid()`; the server sets `updated_at`); `delete` all own rows ("Delete cloud copy"). The app (`js/cloud.js` `YC.journalPush/journalPull/journalDelete`, Phase 6 step 3) only uploads non-empty days and never deletes single days, so backing up from a new, empty phone cannot wipe the backup; restoring fills only days that are empty on the phone. Only confirmed, non-guest accounts; anyone else gets no rows / a row-level-security refusal. The team has no access.

Community tips (migration 12, D-020): `rpc/list_tips {p_place?, p_lang?, p_limit? ≤100}` — anyone, approved tips only, returns `id, place_id, lang, body, created_at` (never the author). `rpc/submit_tip {p_body, p_lang, p_place?}` — confirmed non-guest account; returns `ok:<id>` (stored `pending`) or `sign_in_required` / `too_short` / `too_long` / `bad_lang` / `bad_place` / `no_links` / `rate_limited` (5 per 24 h) / `too_many_pending` (10). `rpc/delete_my_tip {p_id}` — own tip, any status → `ok` / `not_found`. `rpc/review_tip {p_id, p_decision: approve|reject|hide, p_note?}` — team only → `ok` / `not_team` / `bad_decision` / `not_found` / `not_pending` / `not_approved` / `note_required`. The author reads own tips (status, `review_note`) from table `community_tips`; the team reads all. Every step audit-logged (`tip.submit/approve/reject/hide/delete`, without the text). App side (Phase 6 step 5a, `js/cloud.js`): `YC.tipsFor(place)` → `list_tips` (20 newest for the place, all languages); `YC.tipSubmit(body, lang, place)` → `submit_tip` → `{ok, id}` or `{ok:false, code}`; `YC.myTips()` → own rows of `community_tips` (`eq user_id`, newest first, ≤100); `YC.tipDelete(id)` → `delete_my_tip`. Tips appear on place pages only when the cloud is configured; "My tips" screen `mytips`.

Delete my data (migration 14, D-023): `rpc/my_data_summary {}` — signed in → `{result:'ok', profile, journal, tips, reviews, care_requests, sos, points_rows, bookings, reports, blockers:[…]}` or `{result:'not_signed_in'}`. `rpc/delete_my_data {p_confirm:'DELETE'}` — signed in → `{result:'ok', profile, journal, tips, reviews, care_requests, sos, points_rows, bookings_anonymised, reports_anonymised}` (counts) or `{result:'confirm_required'}` / `{result:'not_signed_in'}` / `{result:'refused', blockers:[team_account | provider_data | open_booking | open_report | open_sos]}`. Running it again is safe (`ok` with zero counts). anon: no access. App side: Phase 7 step 2b.
