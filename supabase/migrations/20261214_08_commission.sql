-- Yalla Phase 4 step 5: commission fields — STORED, NEVER CHARGED.
-- The team sets a commission rate per provider (0–50 %). Each new booking with a provider that has a rate gets a
-- team-only record of what the commission would be (rate × server price, rounded to whole EGP).
-- Team only: visitors and providers can read their own bookings (incl. bookings.price_snapshot), so the commission
-- is NOT written into the booking row; it lives in provider_private (team-read only, not returned by my_provider())
-- and in booking_commissions (team-read only). No payment, payout, invoice or deduction happens anywhere: online
-- payments wait for the owner's payment-provider account (docs/PAYMENTS_PLAN.md).
-- A provider without a rate gets no record (nothing is invented). Every rate change is audit-logged.
-- Apply AFTER 20261214_01..07. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_08_commission.down.sql

alter table public.provider_private add column if not exists commission_pct numeric(5,2);
alter table public.provider_private add column if not exists commission_set_by text;
alter table public.provider_private add column if not exists commission_set_at timestamptz;
do $$ begin
  alter table public.provider_private add constraint provider_private_commission check (commission_pct is null or commission_pct between 0 and 50);
exception when duplicate_object then null; end $$;

-- ---------- per-booking record (team only) ----------
create table if not exists public.booking_commissions (
  booking_id uuid primary key references public.bookings (id) on delete cascade,
  provider_id text not null references public.providers (id),
  commission_pct numeric(5,2) not null check (commission_pct between 0 and 50),
  base_egp int not null check (base_egp >= 0),
  commission_egp int not null check (commission_egp >= 0),
  charged boolean not null default false check (charged = false),   -- nothing is charged until payments exist
  created_at timestamptz not null default now()
);
create index if not exists booking_commissions_provider on public.booking_commissions (provider_id, created_at desc);
alter table public.booking_commissions enable row level security;
revoke all on public.booking_commissions from anon, authenticated;
grant select on public.booking_commissions to authenticated;
drop policy if exists "team reads commissions" on public.booking_commissions;
create policy "team reads commissions" on public.booking_commissions for select to authenticated using (public.is_admin());

create or replace function public.record_booking_commission() returns trigger language plpgsql security definer set search_path = public as $$
declare v_pct numeric(5,2);
begin
  if new.provider_id is null or new.total_egp is null then return new; end if;
  select pp.commission_pct into v_pct from public.provider_private pp where pp.provider_id = new.provider_id;
  if v_pct is null then return new; end if;
  insert into public.booking_commissions (booking_id, provider_id, commission_pct, base_egp, commission_egp)
    values (new.id, new.provider_id, v_pct, new.total_egp, round(new.total_egp * v_pct / 100)::int)
    on conflict (booking_id) do nothing;
  return new;
end $$;
revoke all on function public.record_booking_commission() from public, anon, authenticated;
drop trigger if exists bookings_record_commission on public.bookings;
create trigger bookings_record_commission after insert on public.bookings
  for each row execute function public.record_booking_commission();

-- ---------- team sets the rate ----------
-- p_pct null clears the rate (new bookings get no record). Existing records keep the rate they were made with.
-- Returns 'ok' or not_team | not_found | demo_provider | bad_pct
create or replace function public.admin_set_commission(p_provider text, p_pct numeric) returns text
language plpgsql security definer set search_path = public as $$
declare p public.providers; old_pct numeric(5,2);
begin
  if not public.is_admin() then return 'not_team'; end if;
  select * into p from public.providers where id = p_provider;
  if not found then return 'not_found'; end if;
  if p.is_demo then return 'demo_provider'; end if;
  if p_pct is not null and (p_pct < 0 or p_pct > 50 or round(p_pct, 2) <> p_pct) then return 'bad_pct'; end if;
  select pp.commission_pct into old_pct from public.provider_private pp where pp.provider_id = p.id;
  insert into public.provider_private (provider_id, commission_pct, commission_set_by, commission_set_at)
    values (p.id, p_pct, coalesce(auth.jwt() ->> 'email', auth.uid()::text), now())
    on conflict (provider_id) do update set commission_pct = excluded.commission_pct,
      commission_set_by = excluded.commission_set_by, commission_set_at = excluded.commission_set_at;
  perform public.audit('team', 'provider.commission', 'providers', p.id, jsonb_build_object('old_pct', old_pct, 'new_pct', p_pct));
  return 'ok';
end $$;
revoke all on function public.admin_set_commission(text, numeric) from public, anon;
grant execute on function public.admin_set_commission(text, numeric) to authenticated;

insert into public.schema_migrations (version) values ('20261214_08_commission') on conflict do nothing;
