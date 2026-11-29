-- I'ECO backend · 0006 · Public intake (website forms), client activity feed, audit trail

-- ── Public intake ───────────────────────────────────────────────────────
-- Connect form, "Register as a lender", "Check if we can help" eligibility check, newsletter.
-- Never written directly by the browser: the submit_* RPCs (0008) validate and insert.
create table public.leads (
  id              uuid primary key default gen_random_uuid(),
  persona         public.lead_persona not null,
  first_name      text not null check (char_length(first_name) between 1 and 100),
  last_name       text not null check (char_length(last_name)  between 1 and 100),
  company_name    text not null check (char_length(company_name) between 1 and 300),
  email           extensions.citext not null check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  phone           text check (char_length(phone) <= 40),
  country         char(2) check (country ~ '^[A-Z]{2}$'),
  message         text check (char_length(message) <= 5000),
  source_page     text check (char_length(source_page) <= 300),
  locale          text not null default 'en' check (locale in ('en', 'ru')),
  utm             jsonb not null default '{}'::jsonb,
  consent_at      timestamptz not null default now(),
  status          public.lead_status not null default 'new',
  assigned_to     uuid references public.profiles (id) on delete set null,
  converted_organization_id uuid references public.organizations (id) on delete set null,
  staff_notes     text,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);
create index on public.leads (status, created_at desc);
create index on public.leads (email);

create table public.eligibility_checks (
  id          uuid primary key default gen_random_uuid(),
  lead_id     uuid references public.leads (id) on delete set null,
  email       extensions.citext check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  answers     jsonb not null check (jsonb_typeof(answers) = 'object' and pg_column_size(answers) < 20000),
  outcome     text check (outcome in ('eligible', 'review', 'not_eligible')),
  locale      text not null default 'en' check (locale in ('en', 'ru')),
  created_at  timestamptz not null default now()
);

create table public.newsletter_subscribers (
  email            extensions.citext primary key check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  locale           text not null default 'en' check (locale in ('en', 'ru')),
  topics           text[] not null default '{}',
  subscribed_at    timestamptz not null default now(),
  unsubscribed_at  timestamptz
);

create trigger leads_updated_at before update on public.leads for each row execute function private.set_updated_at();

-- ── Client-facing activity feed ("Since your last visit") ───────────────
create table public.activity_events (
  id              bigint generated always as identity primary key,
  organization_id uuid not null references public.organizations (id) on delete cascade,
  mandate_id      uuid references public.mandates (id) on delete cascade,
  actor_id        uuid references public.profiles (id) on delete set null,
  kind            text not null,   -- document_uploaded, document_reviewed, member_joined, stage_changed, section_completed, mandate_submitted, ...
  summary         text not null,
  metadata        jsonb not null default '{}'::jsonb,
  visible_to_client boolean not null default true,
  created_at      timestamptz not null default now()
);
create index on public.activity_events (organization_id, created_at desc);

create or replace function private.log_activity(
  p_org uuid, p_mandate uuid, p_kind text, p_summary text,
  p_metadata jsonb default '{}'::jsonb, p_visible boolean default true)
returns void language sql security definer set search_path = '' as $$
  insert into public.activity_events (organization_id, mandate_id, actor_id, kind, summary, metadata, visible_to_client)
  values (p_org, p_mandate, auth.uid(), p_kind, p_summary, coalesce(p_metadata, '{}'::jsonb), p_visible);
$$;

create or replace function private.activity_on_document()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then
    perform private.log_activity(new.organization_id, new.mandate_id, 'document_uploaded',
      'Document uploaded: ' || new.file_name, jsonb_build_object('document_id', new.id, 'type', new.document_type));
  elsif new.status is distinct from old.status and new.status in ('accepted', 'rejected') then
    perform private.log_activity(new.organization_id, new.mandate_id, 'document_reviewed',
      new.file_name || ' was ' || new.status::text, jsonb_build_object('document_id', new.id, 'status', new.status));
  end if;
  return new;
end $$;
create trigger documents_activity after insert or update of status on public.documents
  for each row execute function private.activity_on_document();

create or replace function private.activity_on_stage()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.from_stage is not null then
    perform private.log_activity(private.mandate_org(new.mandate_id), new.mandate_id, 'stage_changed',
      'Mandate moved to ' || replace(new.to_stage::text, '_', ' '),
      jsonb_build_object('from', new.from_stage, 'to', new.to_stage));
  end if;
  return new;
end $$;
create trigger stage_history_activity after insert on public.mandate_stage_history
  for each row execute function private.activity_on_stage();

create or replace function private.activity_on_section()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.status = 'completed' and old.status is distinct from 'completed' then
    perform private.log_activity(private.mandate_org(new.mandate_id), new.mandate_id, 'section_completed',
      'Section ' || new.section || ' completed', jsonb_build_object('section', new.section));
  end if;
  return new;
end $$;
create trigger sections_activity after update of status on public.mandate_sections
  for each row execute function private.activity_on_section();

-- ── Audit trail (immutable, staff-readable, never exposed to clients) ───
create table audit.log (
  id          bigint generated always as identity primary key,
  occurred_at timestamptz not null default now(),
  actor_id    uuid,
  actor_role  text,
  table_name  text not null,
  record_id   text,
  action      text not null check (action in ('INSERT', 'UPDATE', 'DELETE')),
  old_data    jsonb,
  new_data    jsonb,
  changed_fields text[]
);
create index on audit.log (table_name, record_id);
create index on audit.log (actor_id, occurred_at desc);

create or replace function audit.capture()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  o jsonb := case when tg_op <> 'INSERT' then to_jsonb(old) end;
  n jsonb := case when tg_op <> 'DELETE' then to_jsonb(new) end;
  changed text[];
begin
  if tg_op = 'UPDATE' then
    select array_agg(k) into changed from jsonb_object_keys(n) k
     where k <> 'updated_at' and (o -> k) is distinct from (n -> k);
    if changed is null then return new; end if;
  end if;
  insert into audit.log (actor_id, actor_role, table_name, record_id, action, old_data, new_data, changed_fields)
  values (auth.uid(), current_setting('role', true), tg_table_name,
          coalesce(n ->> 'id', o ->> 'id', n ->> 'mandate_id', o ->> 'mandate_id'),
          tg_op, o, n, changed);
  return coalesce(new, old);
end $$;

create or replace function audit.block_changes()
returns trigger language plpgsql set search_path = '' as $$
begin
  raise exception 'audit log is immutable' using errcode = '42501';
end $$;
create trigger audit_log_immutable before update or delete on audit.log
  for each row execute function audit.block_changes();

do $$
declare t text;
begin
  foreach t in array array[
    'profiles', 'organizations', 'organization_members', 'staff_assignments', 'invitations',
    'mandates', 'mandate_sections', 'shareholders', 'financing_requests', 'lender_relationships',
    'financing_discussions', 'tasks', 'investors', 'mandate_investor_matches',
    'document_requests', 'documents', 'portfolios', 'portfolio_transactions', 'leads'
  ] loop
    execute format('create trigger %I after insert or update or delete on public.%I
                    for each row execute function audit.capture()', t || '_audit', t);
  end loop;
end $$;

-- Staff read the audit log through public.get_audit_log() (0008); the audit schema is never exposed.
