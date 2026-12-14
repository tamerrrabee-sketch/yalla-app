-- Rollback for 20261214_07_provider_approval.
-- Removes the approval functions and guards: the team dashboard can again set application status and the provider
-- "verified" flag directly (the step 3 behaviour). Providers created by the flow stay, with their verified flag
-- and documents. Decisions already taken stay readable in audit_log (application.approve / application.reject,
-- with the rejection reason); the decision columns on provider_applications are removed.
drop function if exists public.my_provider_application();
drop function if exists public.admin_set_provider_verified(text, boolean, text);
drop function if exists public.reject_provider_application(uuid, text);
drop function if exists public.approve_provider_application(uuid, text, int, text, text);
drop trigger if exists applications_clean_insert on public.provider_applications;
drop function if exists public.applications_clean_insert();
drop trigger if exists applications_decision_guard on public.provider_applications;
drop function if exists public.applications_decision_guard();
drop trigger if exists providers_verified_guard on public.providers;
drop function if exists public.providers_verified_guard();
drop function if exists public.provider_user_id(text);
drop function if exists public.missing_documents(uuid, text, text);
drop function if exists public.required_document_kinds(text);
drop function if exists public.application_provider_kind(text);  -- added by 09, left by its rollback
alter table public.provider_applications drop constraint if exists provider_applications_decision_note;
alter table public.provider_applications drop column if exists reviewed_at;
alter table public.provider_applications drop column if exists reviewed_by;
alter table public.provider_applications drop column if exists decision_note;
alter table public.provider_applications drop column if exists provider_id;
delete from public.schema_migrations where version = '20261214_07_provider_approval';
