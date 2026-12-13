-- Yalla Phase 1 (part 2): SOS escalation, error-log rate limit, migration history.
-- Apply after 20261214_01. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_02_sos_escalation_ratelimit.down.sql

-- ===== which migrations have been applied (P0-16) =====
create table if not exists public.schema_migrations (version text primary key, applied_at timestamptz not null default now());
alter table public.schema_migrations enable row level security;
revoke all on public.schema_migrations from anon, authenticated;
insert into public.schema_migrations (version) values ('20261214_01_phase1_security') on conflict do nothing;

-- ===== SOS escalation (P0-07): if nobody acknowledges, alert the team again, louder =====
alter table public.sos_events add column if not exists escalations int not null default 0;
alter table public.sos_events add column if not exists last_alert_at timestamptz default now();

-- Re-alerts unacknowledged SOS events: after 3, 8 and 15 minutes (3 extra alerts at most). Returns how many were re-sent.
create or replace function public.escalate_sos() returns int language plpgsql security definer set search_path = public, extensions as $$
declare topic text; e record; n int := 0;
begin
  select value into topic from public.app_settings where key = 'ntfy_topic';
  for e in
    select * from public.sos_events
    where acknowledged_at is null and status = 'new' and escalations < 3
      and created_at > now() - interval '2 hours'
      and now() - created_at >= (array[interval '3 minutes', interval '8 minutes', interval '15 minutes'])[escalations + 1]
    for update skip locked
  loop
    if topic is not null and topic <> '' then
      begin
        perform net.http_post(url := 'https://ntfy.sh', body := jsonb_build_object('topic', topic,
          'title', 'Yalla · SOS NOT ACKNOWLEDGED (' || (e.escalations + 1) || '/3)',
          'message', 'A visitor pressed SOS ' || extract(minute from now() - e.created_at)::int || ' min ago and nobody has acknowledged it. Open the dashboard now.',
          'priority', 5, 'tags', jsonb_build_array('rotating_light', 'warning'),
          'click', 'https://tamerrrabee-sketch.github.io/yalla-app/admin.html'), headers := '{"Content-Type":"application/json"}'::jsonb);
      exception when others then null;
      end;
    end if;
    update public.sos_events set escalations = escalations + 1, last_alert_at = now() where id = e.id;
    insert into public.audit_log (actor_kind, action, entity, entity_id, detail)
      values ('system', 'sos.escalate', 'sos_events', e.id::text, jsonb_build_object('level', e.escalations + 1, 'alert_sent', topic is not null and topic <> ''));
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.escalate_sos() from public, anon, authenticated;

-- Run every minute with pg_cron where available (Supabase: included on all plans)
do $$ begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: schedule escalate_sos() another way'; return;
  end;
  perform cron.unschedule(jobid) from cron.job where jobname = 'yalla-escalate-sos';
  perform cron.schedule('yalla-escalate-sos', '* * * * *', 'select public.escalate_sos()');
end $$;

-- ===== error-log rate limit (P0-13): at most 60 reports a minute in total; extra ones are dropped =====
create or replace function public.client_errors_limit() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.client_errors where created_at > now() - interval '1 minute') >= 60 then return null; end if;
  return new;
end $$;
drop trigger if exists client_errors_limit on public.client_errors;
create trigger client_errors_limit before insert on public.client_errors for each row execute function public.client_errors_limit();
-- keep 30 days of error reports
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'yalla-trim-errors';
    perform cron.schedule('yalla-trim-errors', '17 3 * * *', $c$delete from public.client_errors where created_at < now() - interval '30 days'$c$);
  end if;
end $$;

insert into public.schema_migrations (version) values ('20261214_02_sos_escalation_ratelimit') on conflict do nothing;
