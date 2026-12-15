-- Rollback for 20261214_14_delete_my_data. Removes the three functions. Data already deleted or anonymised by
-- delete_my_data() cannot be brought back (by design); audit_log rows 'account.delete_data' are kept.
drop function if exists public.delete_my_data(text);
drop function if exists public.my_data_summary();
drop function if exists public.my_data_blockers(uuid);
delete from public.schema_migrations where version = '20261214_14_delete_my_data';
