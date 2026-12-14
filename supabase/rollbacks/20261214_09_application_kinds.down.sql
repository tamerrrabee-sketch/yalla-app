-- Rollback for 20261214_09_application_kinds.
-- Puts back the 07 behaviour (every kind other than driver / camel / felucca is treated as 'guide'; no medical
-- licence rule for clinics) and removes the listing guard. Providers already approved as hotel / clinic / other keep
-- their kind; nothing else changes.
drop trigger if exists providers_listable_guard on public.providers;
drop function if exists public.providers_listable_guard();

create or replace function public.required_document_kinds(p_kind text) returns text[] language sql immutable as $$
  select case p_kind when 'guide' then array['guide_licence'] when 'driver' then array['driving_licence'] else array[]::text[] end
$$;

create or replace function public.application_provider_kind(p_kind text) returns text language sql immutable as $$
  select case lower(coalesce(p_kind, '')) when 'driver' then 'driver' when 'camel' then 'camel' when 'felucca' then 'felucca' else 'guide' end
$$;
-- approve_provider_application() and my_provider_application() call the helper above, so they behave as in 07 again;
-- the helper stays (harmless, same mapping as 07) so those functions keep working.

delete from public.schema_migrations where version = '20261214_09_application_kinds';
