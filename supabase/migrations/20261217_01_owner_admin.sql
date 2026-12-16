-- Owner request (17 Dec 2026): make the owner's account a full team admin.
-- is_admin() also requires a confirmed, non-guest account with this email (migration 01).
insert into public.admins (email) values ('tamerrrabee@gmail.com') on conflict (email) do nothing;
insert into public.schema_migrations (version) values ('20261217_01_owner_admin') on conflict do nothing;
-- Check: does the account exist and is it confirmed?
select a.email, u.id is not null as account_exists, u.email_confirmed_at is not null as confirmed, coalesce(u.is_anonymous,false) as guest
from public.admins a left join auth.users u on lower(u.email) = lower(a.email) where lower(a.email) = 'tamerrrabee@gmail.com';
