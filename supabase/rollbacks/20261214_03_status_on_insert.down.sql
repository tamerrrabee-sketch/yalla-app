do $$ declare t text; begin
  foreach t in array array['reports','sos_events','care_requests','provider_applications'] loop
    execute format('drop trigger if exists force_initial_status on public.%I', t);
  end loop;
end $$;
drop function if exists public.force_initial_status();
delete from public.schema_migrations where version = '20261214_03_status_on_insert';
