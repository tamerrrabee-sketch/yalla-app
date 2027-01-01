-- Rollback of 20270102_01_sos_responders.sql. Removes the responder list (their names and numbers) and its functions.
-- SOS recording and team alerts are unchanged; the app hides the WhatsApp button when sos_contact() is missing.
begin;
drop function if exists public.team_set_sos_responder(text, text, int, int, boolean);
drop function if exists public.team_sos_responders();
drop function if exists public.sos_contact();
drop function if exists public.sos_on_duty(timestamptz);
drop table if exists public.sos_responders;
delete from public.schema_migrations where version = '20270102_01_sos_responders';
commit;
notify pgrst, 'reload schema';
