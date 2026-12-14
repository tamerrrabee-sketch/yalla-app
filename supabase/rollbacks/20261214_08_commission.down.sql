-- Rollback for 20261214_08_commission.
-- Removes the commission rate, the per-booking commission records and the function. Nothing was ever charged, so no
-- money is affected; rate changes stay readable in audit_log (provider.commission).
drop function if exists public.admin_set_commission(text, numeric);
drop trigger if exists bookings_record_commission on public.bookings;
drop function if exists public.record_booking_commission();
drop table if exists public.booking_commissions;
alter table public.provider_private drop constraint if exists provider_private_commission;
alter table public.provider_private drop column if exists commission_set_at;
alter table public.provider_private drop column if exists commission_set_by;
alter table public.provider_private drop column if exists commission_pct;
delete from public.schema_migrations where version = '20261214_08_commission';
