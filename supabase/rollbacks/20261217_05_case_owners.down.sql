-- Apply 20261217_06 rollback first (its delete_my_data refers to case_owners).
drop function if exists public.team_assign_case(text, text, text);
drop table if exists public.case_owners;
delete from public.schema_migrations where version = '20261217_05_case_owners';
