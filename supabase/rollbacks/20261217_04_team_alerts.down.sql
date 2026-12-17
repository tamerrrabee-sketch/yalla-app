drop function if exists public.team_alerts_list();
drop function if exists public.team_withdraw_alert(bigint);
drop function if exists public.team_post_alert(text, text, text, int, text, text, text, text);
drop function if exists public.active_alerts();
drop table if exists public.team_alerts;
delete from public.schema_migrations where version = '20261217_04_team_alerts';
