-- STAGING ONLY: test slot for the k6 load test (tests/load/k6_staging.js). Paste in the yalla-staging SQL editor.
-- Refuses to run where the test provider t_real does not exist (it exists only on staging / local test databases).
-- Part 1 (before the run): opens one free time for t_real, 120 days ahead, 5 places, and shows its id → SLOT_ID.
do $$ begin
  if not exists (select 1 from public.providers where id = 't_real' and not is_demo) then
    raise exception 'not staging: test provider t_real missing — load tests run on staging only';
  end if;
end $$;
update public.providers set active = true where id = 't_real';
insert into public.availability_slots (provider_id, starts_at, ends_at, capacity, open)
values ('t_real', date_trunc('day', now()) + interval '120 days' + interval '7 hours', date_trunc('day', now()) + interval '120 days' + interval '11 hours', 5, true)
on conflict (provider_id, starts_at) do update set capacity = 5, open = true;
select s.id as slot_id, s.capacity, public.slot_taken(s.id) as taken,
  (select id from public.provider_services where provider_id = 't_real' and active order by sort limit 1) as service_id_if_needed
from public.availability_slots s
where s.provider_id = 't_real' and s.starts_at = date_trunc('day', now()) + interval '120 days' + interval '7 hours';

-- Part 2 (after the run — run it on its own, same day): the result, then removal of the load-test bookings,
-- the test slot and the guest accounts the test created. The security log (audit_log) is kept on purpose.
-- select count(*) filter (where status not in ('cancelled','declined')) as live_bookings, count(*) as all_rows
--   from public.bookings where client_ref like 'k6-%';            -- must be <= 5 live bookings
-- delete from public.bookings where client_ref like 'k6-%';
-- delete from public.availability_slots where provider_id = 't_real'
--   and starts_at = date_trunc('day', now()) + interval '120 days' + interval '7 hours';
-- delete from auth.users where is_anonymous and raw_user_meta_data ->> 'load_test' = 'true';
