-- I'ECO backend · 0002 · Identity: people, client organisations, memberships, staff, invitations

-- One row per auth user (clients and I'ECO staff).
create table public.profiles (
  id            uuid primary key references auth.users (id) on delete cascade,
  email         extensions.citext not null unique,
  first_name    text check (char_length(first_name) <= 100),
  last_name     text check (char_length(last_name)  <= 100),
  job_title     text check (char_length(job_title)  <= 120),
  phone         text check (char_length(phone)      <= 40),
  locale        text not null default 'en' check (locale in ('en', 'ru')),
  staff_role    public.staff_role,              -- null = client user; set only by service role
  last_seen_at  timestamptz,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);
comment on column public.profiles.staff_role is 'Non-null marks an I''ECO staff member. Never writable by clients.';

-- A client: a financial institution, corporate, family office, individual or investor.
create table public.organizations (
  id                         uuid primary key default gen_random_uuid(),
  client_type                public.client_type not null default 'financial_institution',
  legal_name                 text not null check (char_length(legal_name) between 1 and 300),
  display_name               text check (char_length(display_name) <= 200),
  -- Section 01 · Institutional overview
  country_of_incorporation   char(2) check (country_of_incorporation ~ '^[A-Z]{2}$'),
  principal_place_of_business char(2) check (principal_place_of_business ~ '^[A-Z]{2}$'),
  institution_type           public.institution_type,
  institution_type_other     text check (char_length(institution_type_other) <= 200),
  regulatory_license_number  text check (char_length(regulatory_license_number) <= 120),
  supervising_authority      text check (char_length(supervising_authority) <= 200),
  is_rated                   boolean,
  credit_rating_agency       text check (char_length(credit_rating_agency) <= 120),
  credit_rating              text check (char_length(credit_rating) <= 20),
  credit_rating_date         date,
  website                    text check (char_length(website) <= 300),
  -- Section 01 field confirmations by the client (keys "1".."6" → timestamp)
  overview_confirmations     jsonb not null default '{}'::jsonb check (jsonb_typeof(overview_confirmations) = 'object'),
  prefilled_from_register    boolean not null default false,
  -- Internal
  relationship_manager_id    uuid references public.profiles (id) on delete set null,
  kyc_status                 text not null default 'pending' check (kyc_status in ('pending', 'in_review', 'approved', 'rejected', 'expired')),
  kyc_reviewed_at            timestamptz,
  archived_at                timestamptz,
  created_at                 timestamptz not null default now(),
  updated_at                 timestamptz not null default now()
);
create index on public.organizations (relationship_manager_id);

-- Client users ↔ organisations.
create table public.organization_members (
  organization_id uuid not null references public.organizations (id) on delete cascade,
  user_id         uuid not null references public.profiles (id) on delete cascade,
  role            public.member_role not null default 'contributor',
  status          public.member_status not null default 'active',
  title           text check (char_length(title) <= 120),   -- e.g. "CFO", "Treasury"
  invited_by      uuid references public.profiles (id) on delete set null,
  joined_at       timestamptz not null default now(),
  primary key (organization_id, user_id)
);
create index on public.organization_members (user_id);

-- I'ECO staff covering an organisation besides the lead RM (analysts, compliance).
create table public.staff_assignments (
  organization_id uuid not null references public.organizations (id) on delete cascade,
  staff_id        uuid not null references public.profiles (id) on delete cascade,
  responsibility  text check (char_length(responsibility) <= 120),
  created_at      timestamptz not null default now(),
  primary key (organization_id, staff_id)
);
create index on public.staff_assignments (staff_id);

-- Pending invitations (from an RM, or a client admin inviting a colleague to sections).
create table public.invitations (
  id              uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id) on delete cascade,
  email           extensions.citext not null,
  role            public.member_role not null default 'contributor',
  title           text check (char_length(title) <= 120),
  sections        text[] not null default '{}' check (sections <@ array['01','02','03','04','05']),
  mandate_id      uuid,  -- FK added in 0003
  token_hash      text not null unique,  -- sha256 of the token sent by email; the raw token is never stored
  invited_by      uuid references public.profiles (id) on delete set null,
  expires_at      timestamptz not null default now() + interval '14 days',
  accepted_at     timestamptz,
  accepted_by     uuid references public.profiles (id) on delete set null,
  revoked_at      timestamptz,
  created_at      timestamptz not null default now()
);
create index on public.invitations (organization_id);
create index on public.invitations (email) where accepted_at is null and revoked_at is null;

-- ── Triggers ────────────────────────────────────────────────────────────
create trigger profiles_updated_at      before update on public.profiles      for each row execute function private.set_updated_at();
create trigger organizations_updated_at before update on public.organizations for each row execute function private.set_updated_at();

-- Create a profile row when a user signs up (magic link / OTP / Microsoft 365).
create or replace function private.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, email, first_name, last_name)
  values (
    new.id,
    new.email,
    nullif(new.raw_user_meta_data ->> 'first_name', ''),
    nullif(new.raw_user_meta_data ->> 'last_name', '')
  )
  on conflict (id) do nothing;
  return new;
end $$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function private.handle_new_user();

-- Keep profile email in sync if the auth email changes.
create or replace function private.sync_user_email()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.email is distinct from old.email then
    update public.profiles set email = new.email where id = new.id;
  end if;
  return new;
end $$;

create trigger on_auth_user_email_changed
  after update of email on auth.users
  for each row execute function private.sync_user_email();

-- Clients may not grant themselves staff status or change their email directly.
create or replace function private.guard_profile_update()
returns trigger language plpgsql set search_path = '' as $$
begin
  if current_user in ('authenticated', 'anon') then
    if new.staff_role is distinct from old.staff_role then
      raise exception 'staff_role can only be changed by I''ECO administrators' using errcode = '42501';
    end if;
    if new.email is distinct from old.email then
      raise exception 'email is managed by authentication' using errcode = '42501';
    end if;
  end if;
  return new;
end $$;

create trigger profiles_guard before update on public.profiles
  for each row execute function private.guard_profile_update();

-- ── Access helpers (security definer → no RLS recursion) ────────────────
create or replace function private.is_staff()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = auth.uid() and staff_role is not null);
$$;

create or replace function private.is_admin_staff()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = auth.uid() and staff_role = 'admin');
$$;

-- Staff who cover this organisation (admins cover everything).
create or replace function private.is_staff_for_org(org uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.is_admin_staff()
      or exists (select 1 from public.organizations o
                  where o.id = org and o.relationship_manager_id = auth.uid())
      or exists (select 1 from public.staff_assignments s
                  where s.organization_id = org and s.staff_id = auth.uid());
$$;

create or replace function private.member_role(org uuid)
returns public.member_role language sql stable security definer set search_path = '' as $$
  select role from public.organization_members
   where organization_id = org and user_id = auth.uid() and status = 'active';
$$;

create or replace function private.is_member(org uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.member_role(org) is not null;
$$;

create or replace function private.is_org_admin(org uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.member_role(org) in ('owner', 'admin');
$$;

-- Can read anything belonging to this organisation.
create or replace function private.can_view_org(org uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.is_member(org) or private.is_staff_for_org(org);
$$;

grant execute on all functions in schema private to authenticated, service_role;
