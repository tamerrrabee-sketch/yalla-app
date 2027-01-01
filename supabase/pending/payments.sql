-- NOT APPLIED YET (kept ready). Apply only when the Paymob merchant account exists and its keys are in
-- Supabase → Edge Functions → Secrets (PAYMOB_SECRET_KEY, PAYMOB_PUBLIC_KEY, PAYMOB_HMAC_SECRET, PAYMOB_INTEGRATION_IDS).
-- Then move this file to supabase/migrations/ with a new date, add its rollback and tests, and deploy the two Edge Functions
-- in supabase/functions/ (create_payment, paymob_webhook). See docs/PAYMENTS_QR.md.
-- The phone never decides a price or a payment status: create_payment reads the booking's price on the server and
-- only the signed Paymob webhook marks a payment captured.
begin;
create table if not exists public.payments (
  id uuid primary key default gen_random_uuid(),
  booking_id uuid not null references public.bookings (id) on delete restrict,
  attempt int not null default 1,
  provider_ref text unique,
  amount_egp int not null check (amount_egp > 0),
  status text not null default 'pending' check (status in ('pending', 'captured', 'failed', 'refunded')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (booking_id, attempt)
);
alter table public.payments enable row level security;
alter table public.payments force row level security;
revoke all on public.payments from public, anon, authenticated;
drop policy if exists "team reads payments" on public.payments;
create policy "team reads payments" on public.payments for select to authenticated using (public.is_admin());
grant select on public.payments to authenticated;
insert into public.schema_migrations (version) values ('pending_payments') on conflict do nothing;
commit;
notify pgrst, 'reload schema';
