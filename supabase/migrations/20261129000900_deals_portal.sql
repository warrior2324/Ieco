-- I'ECO backend · 0009 · Deals with milestone timelines, pre-authorised members, client portal feed

create type public.deal_stage as enum
  ('initiation', 'verification', 'nda', 'due_diligence', 'term_sheet', 'documentation', 'closing', 'completed');
create type public.deal_status as enum ('active', 'completed', 'on_hold', 'withdrawn');

create table public.deals (
  id              uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id) on delete cascade,
  mandate_id      uuid references public.mandates (id) on delete set null,
  reference       text not null unique default ('DL-' || to_char(now(), 'YYYY') || '-' || upper(substr(gen_random_uuid()::text, 1, 5))),
  name            text not null check (char_length(name) between 1 and 200),
  deal_type       text not null check (char_length(deal_type) <= 120),   -- e.g. Senior debt, Trade finance, Advisory
  counterparty    text check (char_length(counterparty) <= 200),
  amount          public.money check (amount is null or amount >= 0),
  currency        public.currency_code not null default 'USD',
  stage           public.deal_stage not null default 'initiation',
  status          public.deal_status not null default 'active',
  summary         text check (char_length(summary) <= 4000),
  opened_on       date not null default current_date,
  closed_on       date,
  visible_to_client boolean not null default true,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);
create index on public.deals (organization_id, status);

create table public.deal_milestones (
  deal_id      uuid not null references public.deals (id) on delete cascade,
  stage        public.deal_stage not null,
  title        text not null,
  description  text,
  due_on       date,
  completed_on date,
  note         text check (char_length(note) <= 2000),
  primary key (deal_id, stage)
);

create trigger deals_updated_at before update on public.deals for each row execute function private.set_updated_at();
create trigger deals_audit after insert or update or delete on public.deals for each row execute function audit.capture();

-- Every deal gets the standard eight-step timeline.
create or replace function private.init_deal()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.deal_milestones (deal_id, stage, title, description) values
    (new.id, 'initiation',    'Initiation',          'Mandate scoped and engagement agreed.'),
    (new.id, 'verification',  'Verification',        'KYC, compliance and source-of-funds checks.'),
    (new.id, 'nda',           'NDA',                 'Confidentiality agreements executed with counterparties.'),
    (new.id, 'due_diligence', 'Due diligence',       'Financial, legal and credit review.'),
    (new.id, 'term_sheet',    'Term sheet',          'Indicative terms negotiated and agreed.'),
    (new.id, 'documentation', 'Documentation',       'Facility and security documents finalised.'),
    (new.id, 'closing',       'Closing',             'Conditions precedent satisfied; signing.'),
    (new.id, 'completed',     'Completed',           'Funds disbursed; transaction closed.');
  update public.deal_milestones set completed_on = new.opened_on
   where deal_id = new.id and stage < new.stage;
  return new;
end $$;
create trigger deals_init after insert on public.deals for each row execute function private.init_deal();

-- Moving a deal stamps earlier milestones complete; reaching 'completed' closes it.
create or replace function private.advance_deal()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.stage is distinct from old.stage then
    update public.deal_milestones set completed_on = coalesce(completed_on, current_date)
     where deal_id = new.id and stage < new.stage;
    update public.deal_milestones set completed_on = null
     where deal_id = new.id and stage >= new.stage and new.stage < old.stage;
    if new.stage = 'completed' then
      update public.deal_milestones set completed_on = coalesce(completed_on, current_date)
       where deal_id = new.id and stage = 'completed';
      new.status := 'completed';
      new.closed_on := coalesce(new.closed_on, current_date);
    end if;
    perform private.log_activity(new.organization_id, new.mandate_id, 'deal_stage',
      new.name || ' moved to ' || replace(new.stage::text, '_', ' '), jsonb_build_object('deal_id', new.id, 'stage', new.stage));
  end if;
  return new;
end $$;
create trigger deals_advance before update of stage on public.deals for each row execute function private.advance_deal();

-- Staff pre-authorise an email to join an organisation on first sign-in (no token needed).
create table public.pre_authorized_members (
  email           extensions.citext not null,
  organization_id uuid not null references public.organizations (id) on delete cascade,
  role            public.member_role not null default 'owner',
  title           text,
  created_by      uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at      timestamptz not null default now(),
  primary key (email, organization_id)
);

create or replace function private.claim_pre_authorized()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.organization_members (organization_id, user_id, role, title)
  select organization_id, new.id, role, title from public.pre_authorized_members where email = new.email
  on conflict do nothing;
  return new;
end $$;
create trigger profiles_claim_membership after insert on public.profiles
  for each row execute function private.claim_pre_authorized();

-- If the person already has an account when they are pre-authorised, link them immediately.
create or replace function private.apply_pre_authorized()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.organization_members (organization_id, user_id, role, title)
  select new.organization_id, p.id, new.role, new.title from public.profiles p where p.email = new.email
  on conflict do nothing;
  return new;
end $$;
create trigger pre_authorized_apply after insert on public.pre_authorized_members
  for each row execute function private.apply_pre_authorized();

-- ── RLS ─────────────────────────────────────────────────────────────────
alter table public.deals enable row level security;
alter table public.deal_milestones enable row level security;
alter table public.pre_authorized_members enable row level security;
revoke all on public.deals, public.deal_milestones, public.pre_authorized_members from anon;

create policy deals_select on public.deals for select to authenticated
  using (private.is_staff_for_org(organization_id) or (visible_to_client and private.is_member(organization_id)));
create policy deals_write on public.deals for all to authenticated
  using (private.is_staff_for_org(organization_id)) with check (private.is_staff_for_org(organization_id));

create or replace function private.deal_org(d uuid)
returns uuid language sql stable security definer set search_path = '' as $$
  select organization_id from public.deals where id = d;
$$;
grant execute on function private.deal_org(uuid) to authenticated;

create policy milestones_select on public.deal_milestones for select to authenticated
  using (exists (select 1 from public.deals d where d.id = deal_id));   -- inherits deals RLS
create policy milestones_write on public.deal_milestones for all to authenticated
  using (private.is_staff_for_org(private.deal_org(deal_id))) with check (private.is_staff_for_org(private.deal_org(deal_id)));

create policy pre_auth_staff on public.pre_authorized_members for all to authenticated
  using (private.is_staff_for_org(organization_id)) with check (private.is_staff_for_org(organization_id));

-- ── Portal feed: everything the signed-in client may see, in one call ───
create or replace function public.get_client_portal()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v_uid uuid := auth.uid(); v_org uuid; v jsonb;
begin
  if v_uid is null then raise exception 'sign in first' using errcode = '42501'; end if;

  select organization_id into v_org from public.organization_members
   where user_id = v_uid and status = 'active' order by joined_at limit 1;

  select jsonb_build_object(
    'me', (select jsonb_build_object('id', p.id, 'email', p.email, 'first_name', p.first_name, 'last_name', p.last_name,
                                     'last_seen_at', p.last_seen_at, 'is_staff', p.staff_role is not null)
             from public.profiles p where p.id = v_uid),
    'organization', (select jsonb_build_object('id', o.id, 'legal_name', o.legal_name, 'display_name', o.display_name,
                                               'client_type', o.client_type, 'kyc_status', o.kyc_status,
                                               'role', (select role from public.organization_members where organization_id = o.id and user_id = v_uid))
                       from public.organizations o where o.id = v_org),
    'relationship_manager', (select jsonb_build_object('first_name', p.first_name, 'last_name', p.last_name, 'email', p.email, 'phone', p.phone)
                               from public.organizations o join public.profiles p on p.id = o.relationship_manager_id where o.id = v_org),
    'deals', (select coalesce(jsonb_agg(jsonb_build_object(
                 'id', d.id, 'reference', d.reference, 'name', d.name, 'deal_type', d.deal_type, 'counterparty', d.counterparty,
                 'amount', d.amount, 'currency', d.currency, 'stage', d.stage, 'status', d.status, 'summary', d.summary,
                 'opened_on', d.opened_on, 'closed_on', d.closed_on,
                 'milestones', (select jsonb_agg(jsonb_build_object('stage', m.stage, 'title', m.title, 'description', m.description,
                                                                    'due_on', m.due_on, 'completed_on', m.completed_on, 'note', m.note) order by m.stage)
                                  from public.deal_milestones m where m.deal_id = d.id)
               ) order by (d.status = 'completed'), d.opened_on desc), '[]')
                from public.deals d where d.organization_id = v_org and d.visible_to_client),
    'portfolios', (select coalesce(jsonb_agg(public.get_portfolio_summary(pf.id) order by pf.created_at), '[]')
                     from public.portfolios pf where pf.organization_id = v_org and pf.closed_at is null),
    'valuation_history', (select coalesce(jsonb_agg(jsonb_build_object('as_of', x.as_of, 'nav', x.nav, 'currency', x.currency) order by x.as_of), '[]')
                            from (select pv.as_of, sum(pv.nav) nav, min(pv.currency::text) currency
                                    from public.portfolio_valuations pv join public.portfolios pf on pf.id = pv.portfolio_id
                                   where pf.organization_id = v_org and pv.as_of > current_date - 400
                                   group by pv.as_of) x),
    'mandates', (select coalesce(jsonb_agg(jsonb_build_object('id', m.id, 'reference', m.reference, 'kind', m.kind, 'stage', m.stage)), '[]')
                   from public.mandates m where m.organization_id = v_org),
    'documents', (select coalesce(jsonb_agg(jsonb_build_object('id', d.id, 'file_name', d.file_name, 'type', t.label, 'status', d.status,
                                                               'issued_by_ieco', d.issued_by_ieco, 'created_at', d.created_at) order by d.created_at desc), '[]')
                    from (select * from public.documents where organization_id = v_org and status <> 'superseded' order by created_at desc limit 12) d
                    join public.document_types t on t.code = d.document_type),
    'activity', (select coalesce(jsonb_agg(jsonb_build_object('summary', a.summary, 'kind', a.kind, 'created_at', a.created_at) order by a.created_at desc), '[]')
                   from (select * from public.activity_events where organization_id = v_org and visible_to_client
                          order by created_at desc limit 12) a)
  ) into v;
  return v;
end $$;

revoke execute on function public.get_client_portal() from public, anon;
grant execute on function public.get_client_portal() to authenticated;
