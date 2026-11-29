-- I'ECO backend · 0003 · Mandates and the institutional profile (sections 01–05)

create table public.mandates (
  id                      uuid primary key default gen_random_uuid(),
  organization_id         uuid not null references public.organizations (id) on delete cascade,
  reference               text not null unique default ('IECO-' || to_char(now(), 'YYYY') || '-' || upper(substr(gen_random_uuid()::text, 1, 6))),
  kind                    public.mandate_kind not null default 'financing_advisory',
  title                   text check (char_length(title) <= 200),
  stage                   public.mandate_stage not null default 'profile_documents',
  stage_changed_at        timestamptz not null default now(),
  relationship_manager_id uuid references public.profiles (id) on delete set null,
  submitted_at            timestamptz,
  submitted_by            uuid references public.profiles (id) on delete set null,
  expected_close_date     date,
  created_at              timestamptz not null default now(),
  updated_at              timestamptz not null default now()
);
create index on public.mandates (organization_id);
create index on public.mandates (relationship_manager_id);

alter table public.invitations
  add constraint invitations_mandate_fk foreign key (mandate_id) references public.mandates (id) on delete set null;

-- Internal I'ECO notes on a client or mandate. Never visible to clients.
create table public.staff_notes (
  id              uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id) on delete cascade,
  mandate_id      uuid references public.mandates (id) on delete cascade,
  body            text not null check (char_length(body) between 1 and 20000),
  author_id       uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at      timestamptz not null default now()
);
create index on public.staff_notes (organization_id, created_at desc);

-- Full stage history (drives the dashboard timeline).
create table public.mandate_stage_history (
  id          bigint generated always as identity primary key,
  mandate_id  uuid not null references public.mandates (id) on delete cascade,
  from_stage  public.mandate_stage,
  to_stage    public.mandate_stage not null,
  changed_by  uuid references public.profiles (id) on delete set null,
  note        text,
  changed_at  timestamptz not null default now()
);
create index on public.mandate_stage_history (mandate_id, changed_at desc);

-- Which client user owns which profile section, and progress per section.
create table public.mandate_sections (
  mandate_id   uuid not null references public.mandates (id) on delete cascade,
  section      text not null check (section in ('01', '02', '03', '04', '05')),
  assignee_id  uuid references public.profiles (id) on delete set null,
  status       public.section_status not null default 'not_started',
  completed_at timestamptz,
  updated_at   timestamptz not null default now(),
  primary key (mandate_id, section)
);
create index on public.mandate_sections (assignee_id);

-- Section 01 · Q5 ownership structure (5%+ holders).
create table public.shareholders (
  id              uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id) on delete cascade,
  name            text not null check (char_length(name) between 1 and 300),
  stake_percent   public.percentage,
  is_state_owned  boolean not null default false,
  country         char(2) check (country ~ '^[A-Z]{2}$'),
  prefilled       boolean not null default false,
  confirmed_at    timestamptz,
  confirmed_by    uuid references public.profiles (id) on delete set null,
  sort_order      int not null default 0,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);
create index on public.shareholders (organization_id);

-- Section 02 · Financing request (one per mandate).
create table public.financing_requests (
  mandate_id          uuid primary key references public.mandates (id) on delete cascade,
  amount              public.money check (amount is null or amount > 0),
  amount_currency     public.currency_code check (amount_currency in ('USD', 'EUR')),
  instrument_type     public.instrument_type,
  instrument_other    text check (char_length(instrument_other) <= 200),
  preferred_currency  text check (preferred_currency in ('USD', 'EUR', 'local', 'flexible')),
  local_currency      public.currency_code,
  tenor_years         numeric(4, 1) check (tenor_years is null or tenor_years between 0 and 50),
  target_pricing      text check (char_length(target_pricing) <= 300),
  use_of_proceeds     text[] not null default '{}',   -- e.g. sme_lending, trade_finance, agricultural, green_climate, women_led, general
  use_of_proceeds_notes text check (char_length(use_of_proceeds_notes) <= 2000),
  target_disbursement text check (char_length(target_disbursement) <= 200),
  updated_by          uuid references public.profiles (id) on delete set null,
  updated_at          timestamptz not null default now()
);

-- Section 03 · Existing international lender relationships (outstanding + repaid within 24 months).
create table public.lender_relationships (
  id                 uuid primary key default gen_random_uuid(),
  mandate_id         uuid not null references public.mandates (id) on delete cascade,
  lender_name        text not null check (char_length(lender_name) between 1 and 300),
  instrument_type    public.instrument_type,
  outstanding_usd    public.money check (outstanding_usd is null or outstanding_usd >= 0),
  maturity_date      date,
  status_note        text check (char_length(status_note) <= 300),
  is_repaid          boolean not null default false,
  repaid_on          date,
  sort_order         int not null default 0,
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  check (is_repaid or repaid_on is null)
);
create index on public.lender_relationships (mandate_id);

-- Section 04 · Active financing discussions.
create table public.financing_discussions (
  id              uuid primary key default gen_random_uuid(),
  mandate_id      uuid not null references public.mandates (id) on delete cascade,
  institution     text not null check (char_length(institution) between 1 and 300),
  instrument_type public.instrument_type,
  stage           text check (char_length(stage) <= 200),
  sort_order      int not null default 0,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);
create index on public.financing_discussions (mandate_id);
-- Section 04 "No active discussions at present" lives on the mandate section row:
alter table public.mandate_sections add column no_items_declared boolean not null default false;

-- "Waiting on you" / "Waiting on I'ECO".
create table public.tasks (
  id           uuid primary key default gen_random_uuid(),
  mandate_id   uuid not null references public.mandates (id) on delete cascade,
  side         public.task_side not null,
  title        text not null check (char_length(title) between 1 and 300),
  detail       text check (char_length(detail) <= 2000),
  section      text check (section in ('01', '02', '03', '04', '05')),
  assignee_id  uuid references public.profiles (id) on delete set null,
  due_on       date,
  status       public.task_status not null default 'open',
  completed_at timestamptz,
  created_by   uuid references public.profiles (id) on delete set null,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now()
);
create index on public.tasks (mandate_id, status);
create index on public.tasks (assignee_id) where status = 'open';

-- Investor / lender universe (staff only) and matching against mandates.
create table public.investors (
  id               uuid primary key default gen_random_uuid(),
  organization_id  uuid references public.organizations (id) on delete set null, -- if they also use the portal
  name             text not null check (char_length(name) between 1 and 300),
  investor_type    text check (investor_type in ('dfi', 'commercial_bank', 'fund', 'impact_investor', 'family_office', 'other')),
  countries_focus  char(2)[] not null default '{}',
  instruments      public.instrument_type[] not null default '{}',
  ticket_min_usd   public.money,
  ticket_max_usd   public.money,
  contact_name     text,
  contact_email    extensions.citext,
  notes            text,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now(),
  check (ticket_min_usd is null or ticket_max_usd is null or ticket_min_usd <= ticket_max_usd)
);

create table public.mandate_investor_matches (
  mandate_id        uuid not null references public.mandates (id) on delete cascade,
  investor_id       uuid not null references public.investors (id) on delete cascade,
  status            text not null default 'shortlisted'
                    check (status in ('shortlisted', 'approached', 'nda_signed', 'reviewing', 'term_sheet', 'declined', 'closed')),
  visible_to_client boolean not null default false,
  indicative_terms  jsonb,
  notes             text,
  updated_at        timestamptz not null default now(),
  primary key (mandate_id, investor_id)
);

-- ── Triggers ────────────────────────────────────────────────────────────
create trigger mandates_updated_at        before update on public.mandates              for each row execute function private.set_updated_at();
create trigger mandate_sections_updated   before update on public.mandate_sections      for each row execute function private.set_updated_at();
create trigger shareholders_updated_at    before update on public.shareholders          for each row execute function private.set_updated_at();
create trigger financing_requests_updated before update on public.financing_requests    for each row execute function private.set_updated_at();
create trigger lender_rel_updated_at      before update on public.lender_relationships  for each row execute function private.set_updated_at();
create trigger discussions_updated_at     before update on public.financing_discussions for each row execute function private.set_updated_at();
create trigger tasks_updated_at           before update on public.tasks                 for each row execute function private.set_updated_at();
create trigger investors_updated_at       before update on public.investors             for each row execute function private.set_updated_at();
create trigger matches_updated_at         before update on public.mandate_investor_matches for each row execute function private.set_updated_at();

-- New mandate → five section rows + first history entry.
create or replace function private.init_mandate()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.mandate_sections (mandate_id, section)
  select new.id, s from unnest(array['01','02','03','04','05']) s;
  insert into public.financing_requests (mandate_id) values (new.id);
  insert into public.mandate_stage_history (mandate_id, from_stage, to_stage, changed_by)
  values (new.id, null, new.stage, auth.uid());
  return new;
end $$;
create trigger mandates_init after insert on public.mandates for each row execute function private.init_mandate();

-- Stage changes: only staff, logged to history.
create or replace function private.track_mandate_stage()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.stage is distinct from old.stage then
    new.stage_changed_at := now();
    insert into public.mandate_stage_history (mandate_id, from_stage, to_stage, changed_by)
    values (new.id, old.stage, new.stage, auth.uid());
  end if;
  return new;
end $$;
create trigger mandates_stage before update of stage on public.mandates for each row execute function private.track_mandate_stage();

create or replace function private.stamp_completion()
returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_table_name = 'tasks' then
    new.completed_at := case when new.status = 'done' then coalesce(new.completed_at, now()) else null end;
  else
    new.completed_at := case when new.status = 'completed' then coalesce(new.completed_at, now()) else null end;
  end if;
  return new;
end $$;
create trigger tasks_completion    before insert or update of status on public.tasks            for each row execute function private.stamp_completion();
create trigger sections_completion before insert or update of status on public.mandate_sections for each row execute function private.stamp_completion();

-- ── Access helpers ──────────────────────────────────────────────────────
create or replace function private.mandate_org(m uuid)
returns uuid language sql stable security definer set search_path = '' as $$
  select organization_id from public.mandates where id = m;
$$;

create or replace function private.can_view_mandate(m uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.can_view_org(private.mandate_org(m));
$$;

-- Owners/admins edit every section; contributors edit only sections assigned to them;
-- viewers edit nothing. Staff covering the org can always edit. Locked once submitted
-- (stage past profile_documents) unless staff.
create or replace function private.can_edit_section(m uuid, sec text)
returns boolean language sql stable security definer set search_path = '' as $$
  select case
    when private.is_staff_for_org(private.mandate_org(m)) then true
    when not exists (select 1 from public.mandates where id = m and stage = 'profile_documents') then false
    when private.is_org_admin(private.mandate_org(m)) then true
    when private.member_role(private.mandate_org(m)) = 'contributor' then
      exists (select 1 from public.mandate_sections
               where mandate_id = m and section = sec and assignee_id = auth.uid())
    else false
  end;
$$;

-- Section 01 lives on the organisation; editable by org admins or anyone assigned 01 on an open mandate.
create or replace function private.can_edit_overview(org uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.is_staff_for_org(org)
      or private.is_org_admin(org)
      or exists (select 1 from public.mandate_sections s join public.mandates m on m.id = s.mandate_id
                  where m.organization_id = org and m.stage = 'profile_documents'
                    and s.section = '01' and s.assignee_id = auth.uid()
                    and private.member_role(org) = 'contributor');
$$;

grant execute on all functions in schema private to authenticated, service_role;
