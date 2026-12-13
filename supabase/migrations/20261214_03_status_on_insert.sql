-- Yalla Phase 1 (part 3): visitors cannot choose the status of what they send (finding C12).
-- New complaints, SOS alerts, care requests and provider applications always start in their first state,
-- unless the team creates them. Safe to run more than once. Rollback: rollbacks/20261214_03_status_on_insert.down.sql
-- runs with the caller's role (not security definer) so it can tell app users from the database owner and server jobs
create or replace function public.force_initial_status() returns trigger language plpgsql set search_path = public as $$
begin
  if current_user not in ('anon', 'authenticated') or public.is_admin() then return new; end if;
  new.status := case tg_table_name when 'reports' then 'open' else 'new' end;
  if tg_table_name = 'reports' then new.resolved_at := null; end if;
  if tg_table_name = 'sos_events' then new.acknowledged_at := null; new.acknowledged_by := null; new.escalations := 0; new.last_alert_at := now(); end if;
  if tg_table_name in ('provider_applications') then new.notes := null; end if;
  return new;
end $$;
do $$ declare t text; begin
  foreach t in array array['reports','sos_events','care_requests','provider_applications'] loop
    execute format('drop trigger if exists force_initial_status on public.%I', t);
    execute format('create trigger force_initial_status before insert on public.%I for each row execute function public.force_initial_status()', t);
  end loop;
end $$;
insert into public.schema_migrations (version) values ('20261214_03_status_on_insert') on conflict do nothing;
