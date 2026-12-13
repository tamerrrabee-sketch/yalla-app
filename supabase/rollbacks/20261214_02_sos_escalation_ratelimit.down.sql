-- Rollback for 20261214_02. Keeps the added columns (harmless) and the migration history table.
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname in ('yalla-escalate-sos', 'yalla-trim-errors');
  end if;
end $$;
drop function if exists public.escalate_sos();
drop trigger if exists client_errors_limit on public.client_errors;
drop function if exists public.client_errors_limit();
delete from public.schema_migrations where version = '20261214_02_sos_escalation_ratelimit';
