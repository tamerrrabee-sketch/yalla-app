-- Rollback for 20261214_10_loyalty_ledger.
-- Removes the points ledger and its functions. Points never had cash value and were never redeemable, so no money is
-- affected; every earn and correction stays readable in audit_log (loyalty.earn, loyalty.adjust).
drop function if exists public.admin_adjust_loyalty(uuid, int, text);
drop function if exists public.my_loyalty();
drop trigger if exists bookings_loyalty_earn on public.bookings;
drop function if exists public.loyalty_earn_on_complete();
drop function if exists public.loyalty_points_for(int);
drop table if exists public.loyalty_ledger;
delete from public.schema_migrations where version = '20261214_10_loyalty_ledger';
