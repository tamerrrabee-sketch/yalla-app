-- Rollback of 20270101_01_admin_mfa.sql (no data involved): team access no longer needs the second factor.
-- The dashboard keeps working: it falls back to is_admin when is_admin_account is missing.
begin;
create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.admins a join auth.users u on lower(u.email) = lower(a.email)
    where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.is_anonymous, false) = false)
$$;
grant execute on function public.is_admin() to authenticated;
drop function if exists public.is_admin_account();
delete from public.schema_migrations where version = '20270101_01_admin_mfa';
commit;
notify pgrst, 'reload schema';
