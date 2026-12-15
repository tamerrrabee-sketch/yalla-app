# Database design

## 1. Current schema (production, from `supabase/schema.sql` + `supabase/v7_providers.sql`)

| Table | Purpose | Key columns | RLS summary |
|---|---|---|---|
| profiles | Visitor profile | id → auth.users | own row; admins read |
| providers | Guides/drivers (incl. 5 sample rows) | id text, price_egp, rating, verified, active, login_email, ntfy_topic | **anyone reads active rows (all columns)**; admins manage |
| provider_vetting | Licence/ID checks | provider_id | no policy (dashboard only) |
| bookings | Bookings | user_id, provider_id, total_egp, start_code, status, scheduled_for (text) | own read/insert/cancel; provider reads own; admins read/update |
| reports | Complaints | case_no, booking_id, type, status | own read/insert; admins |
| sos_events | SOS | lat, lng, accuracy_m, status | own insert/read; admins; realtime |
| reviews | Ratings | provider_id, booking_id (optional), stars | **own all (no booking check)**; trigger updates provider rating |
| provider_applications | Join requests | name, phone, status | insert own; admins |
| care_requests | Hospital quotes | treatment, contact, status | insert own; admins |
| admins | Team allow-list | email | none (function only) |
| app_settings | Team ntfy topic | key, value | none |
| client_errors | App error log | msg, src, view | anyone inserts; admins read |

Functions: `is_admin`, `my_provider_id`, `my_provider`, `provider_set_status`, `provider_set_topic`, `refresh_provider_rating` (trigger), `notify_team` (trigger), `notify_provider` (trigger).

## 2. Target domain model (built up phase by phase; no duplicate entities)

```
identity:      auth.users ─1:1─ profiles ─ preferences, language
               user_roles(user_id, role: traveler|provider|merchant|support|admin)
catalogue:     destinations ─< attractions (opening_hours, prices, source_url, checked_at)
               merchants (hotel|restaurant|experience) ─< listings (title, description i18n, base_price, currency, capacity, is_demo, status)
               providers (people) ─ provider_private (login link, alert topic) ─ provider_verifications (doc refs, checked_by, at)
               availability(listing_id, starts_at, ends_at, capacity, booked)
commerce:      bookings(id, client_ref unique per user, traveler_id, listing_id, provider_id, scheduled_at timestamptz, people,
                        unit_price, total, currency, fees, taxes, price_snapshot jsonb, status, code_hash, code_attempts, code_locked_until)
               booking_events(booking_id, actor, from_status, to_status, at, meta)   ← state machine log
               payments(booking_id, gateway, gateway_ref unique, amount, status, raw_webhook, verified_at)
               refunds(payment_id, amount, reason, status, gateway_ref, approved_by)
               commission_rules(scope, percent, fixed, valid_from/to) · commissions(booking_id, amount) · settlements(provider_id, period, amount, status)
               subscriptions(subject_type user|provider|merchant, plan, status, period) · promotions(listing_id, label 'Sponsored', starts/ends)
trust:         reviews(booking_id unique, author_id, stars, text, status published|hidden, moderated_by)
               reports/support_tickets(…, owner_id, status, sla_due_at) · audit_log(actor, action, entity, entity_id, before, after, at)
trip:          itineraries ─< itinerary_items · expenses
safety:        emergency_contacts · sos_events(+acknowledged_by/at, owner_id, escalated_at, resolution) · sos_updates
engagement:    notifications(user_id, channel, template, status) · loyalty_ledger(user_id, points, reason, booking_id)
ai:            ai_interactions(user_id, purpose, tokens_in/out, cost, created_at) (content retention per policy)
```

Rules: foreign keys with explicit `on delete`; `timestamptz` for all times; money as `numeric(12,2)` + currency; indexes on every foreign key and on `(provider_id, status, scheduled_at)`, `(traveler_id, created_at)`; status columns with CHECK constraints; RLS on every table; security-definer functions for multi-table writes.

## 3. Migrations
- From Phase 1, every change is a numbered file `supabase/migrations/NNN_name.sql` with a matching `supabase/rollback/NNN_name.sql`, applied first to staging, then production; applied versions recorded in `schema_migrations`.
- Existing `schema.sql` and `v7_providers.sql` become migration 000 (baseline) — already applied in production.

## 4. Retention (proposal)
SOS locations 12 months then anonymise; client_errors 90 days; anonymous guest accounts with no bookings deleted after 90 days inactive; audit_log 5 years.

## 5. Phase 4 additions (as built)
- `20261214_04_provider_services`: table `provider_services` (provider_id → providers on delete cascade, title_en/title_ar, duration_min 15–1440, price_egp 1–1,000,000, active, sort; RLS read-only for API roles, writes via `provider_save_service`), column `bookings.service_id` (on delete set null). `create_booking` gained `p_service_id`; the five-argument version is dropped (one entry point). Rollback restores the Phase 1 function and drops the table/column; bookings keep their price snapshot.
- `20261214_05_availability_slots`: table `availability_slots` (provider_id → providers on delete cascade, starts_at, ends_at ≤24 h after, capacity 1–50, open; unique (provider_id, starts_at); RLS: provider own + team read, no API writes; visitors use `list_free_slots`), column `bookings.slot_id` (on delete set null) with a partial index on live bookings. Places taken are counted from live bookings (`slot_taken`, not callable by API roles), so cancel/decline need no extra bookkeeping. `create_booking` gained `p_slot_id` and requires it. Rollback restores the step 1 function and drops the table/column/functions; bookings keep the slot times in their price snapshot.
- `20261214_06_provider_documents`: private storage bucket `provider-docs` (10 MB, PDF/JPEG/PNG/WebP) with three policies on `storage.objects` limited to that bucket (insert into own `<uid>/` folder when `can_upload_provider_docs()`; owner reads own; team reads all; no update/delete). Table `provider_documents` (user_id → auth.users, application_id → provider_applications, provider_id → providers, kind, unique storage_path, mime_type and size_bytes copied from the stored object, status pending/accepted/rejected/withdrawn, review_note, reviewed_by, reviewed_at; RLS: owner + team read, no API writes). Functions `register_provider_document`, `withdraw_provider_document`, `review_provider_document` (all audit-logged). Rollback drops the table, functions and storage policies but keeps the bucket and its files (evidence); deleting them is a manual dashboard step.
- `20261214_07_provider_approval`: `provider_applications` gains `provider_id`, `decision_note` (rejection reason, ≤500), `reviewed_by`, `reviewed_at`. Guards: trigger `providers_verified_guard` (insert → `verified = false`; update to `true` refused) and `applications_decision_guard` (`approved`/`rejected` and decision fields only through the flow; decided applications are final), `applications_clean_insert` (no decision fields on insert); bypass only with `set_config('yalla.approval_flow','on', true)` inside the flow functions. Helpers `required_document_kinds(kind)`, `missing_documents(user, provider, kind)` (internal), `provider_user_id(provider)` (internal). Functions `approve_provider_application`, `reject_provider_application`, `admin_set_provider_verified`, `my_provider_application` (all decisions audit-logged). Rollback removes functions, triggers and the decision columns (decisions stay in `audit_log`); providers created by the flow stay.
- `20261214_08_commission`: `provider_private` gains `commission_pct` (0–50, null = no rate), `commission_set_by`, `commission_set_at`. Table `booking_commissions` (booking_id PK → bookings, provider_id, commission_pct, base_egp, commission_egp, `charged` constrained to false; RLS: team read only, no API writes) filled by trigger `bookings_record_commission` after insert on bookings. Function `admin_set_commission` (audit-logged). Kept out of `bookings.price_snapshot` because visitors and providers read their own bookings. Rollback drops the table, trigger, function and columns (rate history stays in `audit_log`).
- `20261214_09_application_kinds` (D-017): helper `application_provider_kind(kind)` keeps `guide`/`driver`/`camel`/`felucca`/`hotel`/`clinic`/`other` (trimmed, lower-case) and treats any other or empty kind as `guide`; `approve_provider_application` and `my_provider_application` use it (before, hotel/clinic/other became `guide` and were asked for a guide licence). `required_document_kinds('clinic')` = medical licence. Trigger `providers_listable_guard`: a `hotel`/`clinic`/`other` provider cannot become `active` (insert, update of `active` or `kind`) → `kind_not_listable`, because the visitor app lists every active provider as a bookable guide. Rollback restores the 07 mapping and removes the guard (07's rollback drops the helper).

## 6. Phase 6 additions (as built, branch `phase-6-eco`)

- `loyalty_ledger` (migration 10): `id`, `user_id` → auth.users, `booking_id` → bookings (set null on delete), `points` (≠ 0), `reason` (`booking_completed` | `team_adjust`), `note` (required ≥ 3 chars for corrections), `created_by`, `created_at`. Unique earn row per booking. RLS: own rows (visitor) or all (team) — read only; no insert/update/delete grants.
- Trigger `bookings_loyalty_earn` (after update of status): `completed` from any other status, non-sample provider → `loyalty_points_for(total_egp)` = total / 10 (integer), audit `loyalty.earn`.
- Rollback: `supabase/rollbacks/20261214_10_loyalty_ledger.down.sql` (audit rows stay).
- `journal_entries` (migration 11): `user_id` → auth.users (cascade delete, default `auth.uid()`), `day_index` 0–199, `body` 1–2000 characters, `updated_at` (always server time, trigger `journal_entries_touch`). Primary key (`user_id`, `day_index`). RLS forced; select/insert/update/delete only `user_id = auth.uid()` and `is_full_account()` (confirmed, non-guest). No team policy, no audit of the text. Rollback: `supabase/rollbacks/20261214_11_journal_backup.down.sql` (deletes the cloud copies; phones keep theirs).
- `community_tips` (migration 12, D-020): `id`, `user_id` → auth.users (cascade delete), `place_id` (null or app place id `[a-z0-9_-]{1,60}`), `lang` (en/ar/fr/de/ru/zh), `body` 10–500 characters, `status` pending/approved/rejected/hidden (rejected/hidden need `review_note` ≥3 characters), `reviewed_by`, `reviewed_at`, `created_at`. RLS forced; `authenticated` may only `select` (own rows, team all); no insert/update/delete grants — writes go through `submit_tip`, `delete_my_tip`, `review_tip` (security definer). Public reads through `list_tips()` (approved only, no author columns). Rollback: `supabase/rollbacks/20261214_12_community_tips.down.sql` (deletes all tips; audit rows kept).
- Delete my data (migration 14, D-023): no new table. `my_data_blockers(uid)` (internal, no grants) → array of `team_account` / `provider_data` / `open_booking` / `open_report` / `open_sos`. `my_data_summary()` (signed in) → counts of own rows per table + blockers. `delete_my_data(p_confirm)` (signed in, `p_confirm` must be exactly `DELETE`; advisory lock per account, own bookings locked) deletes own `profiles`, `journal_entries`, `community_tips`, `reviews`, `care_requests`, `sos_events`, `loyalty_ledger` rows and anonymises own `bookings` (`visitor_name`, `meeting_point`, `local_id`, `client_ref` → null) and `reports` (`details` → null); `audit_log` row `account.delete_data` with counts. `auth.users` untouched. Rollback: `supabase/rollbacks/20261214_14_delete_my_data.down.sql` (drops the functions; deleted data cannot come back).
