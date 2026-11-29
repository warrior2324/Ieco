-- I'ECO backend · 0008 · API functions (called via supabase.rpc)
-- Workflow actions that must be atomic or must bypass table-level permissions in a controlled way.

-- ── Website (anon) ──────────────────────────────────────────────────────
create or replace function public.submit_lead(
  p_persona public.lead_persona, p_first_name text, p_last_name text, p_company_name text,
  p_email text, p_message text default null, p_source_page text default null,
  p_locale text default 'en', p_utm jsonb default '{}'::jsonb, p_phone text default null, p_country text default null)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v_id uuid;
begin
  if (select count(*) from public.leads
       where email = p_email::extensions.citext and created_at > now() - interval '1 hour') >= 5 then
    raise exception 'too many submissions, please try again later' using errcode = 'P0001';
  end if;
  insert into public.leads (persona, first_name, last_name, company_name, email, message,
                            source_page, locale, utm, phone, country)
  values (p_persona, trim(p_first_name), trim(p_last_name), trim(p_company_name), lower(trim(p_email)),
          nullif(trim(p_message), ''), p_source_page, coalesce(p_locale, 'en'),
          case when jsonb_typeof(p_utm) = 'object' and pg_column_size(p_utm) < 2000 then p_utm else '{}'::jsonb end,
          nullif(trim(p_phone), ''), upper(nullif(trim(p_country), '')))
  returning id into v_id;
  return v_id;
end $$;

create or replace function public.submit_eligibility_check(p_answers jsonb, p_email text default null, p_locale text default 'en')
returns uuid language plpgsql security definer set search_path = '' as $$
declare v_id uuid;
begin
  if p_email is not null and (select count(*) from public.eligibility_checks
       where email = p_email::extensions.citext and created_at > now() - interval '1 hour') >= 5 then
    raise exception 'too many submissions, please try again later' using errcode = 'P0001';
  end if;
  insert into public.eligibility_checks (email, answers, locale)
  values (lower(nullif(trim(p_email), '')), p_answers, coalesce(p_locale, 'en'))
  returning id into v_id;
  return v_id;
end $$;

create or replace function public.subscribe_newsletter(p_email text, p_locale text default 'en', p_topics text[] default '{}')
returns void language sql security definer set search_path = '' as $$
  insert into public.newsletter_subscribers (email, locale, topics)
  values (lower(trim(p_email)), coalesce(p_locale, 'en'), coalesce(p_topics, '{}'))
  on conflict (email) do update
     set locale = excluded.locale, topics = excluded.topics, unsubscribed_at = null;
$$;

-- ── Session ─────────────────────────────────────────────────────────────
-- Call once per portal visit; returns the previous visit time for "Since your last visit".
create or replace function public.touch_last_seen()
returns timestamptz language plpgsql security definer set search_path = '' as $$
declare v_prev timestamptz;
begin
  select last_seen_at into v_prev from public.profiles where id = auth.uid();
  update public.profiles set last_seen_at = now() where id = auth.uid();
  return v_prev;
end $$;

-- ── Onboarding (staff) ──────────────────────────────────────────────────
-- Creates a client organisation, its first mandate with standard document requests,
-- and an owner invitation. Returns the raw invitation token (email it; it is stored hashed).
create or replace function public.staff_onboard_client(
  p_legal_name text, p_owner_email text,
  p_client_type public.client_type default 'financial_institution',
  p_mandate_kind public.mandate_kind default 'financing_advisory',
  p_relationship_manager uuid default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_org uuid; v_mandate uuid; v_token text; v_rm uuid := coalesce(p_relationship_manager, auth.uid());
begin
  if not private.is_staff() then
    raise exception 'staff only' using errcode = '42501';
  end if;
  if not exists (select 1 from public.profiles where id = v_rm and staff_role is not null) then
    raise exception 'relationship manager must be a staff member' using errcode = '23514';
  end if;

  insert into public.organizations (legal_name, client_type, relationship_manager_id)
  values (p_legal_name, p_client_type, v_rm) returning id into v_org;

  insert into public.mandates (organization_id, kind, relationship_manager_id)
  values (v_org, p_mandate_kind, v_rm) returning id into v_mandate;

  if p_mandate_kind in ('financing_advisory', 'transaction_advisory') then
    insert into public.document_requests (mandate_id, document_type, is_required)
    values (v_mandate, 'investor_deck', true),
           (v_mandate, 'audited_financials', true),
           (v_mandate, 'ownership_chart', false);
  end if;

  v_token := encode(extensions.gen_random_bytes(32), 'hex');
  insert into public.invitations (organization_id, email, role, sections, mandate_id, token_hash, invited_by)
  values (v_org, lower(trim(p_owner_email)), 'owner', array['01','02','03','04','05'], v_mandate,
          encode(extensions.digest(v_token, 'sha256'), 'hex'), auth.uid());

  return jsonb_build_object('organization_id', v_org, 'mandate_id', v_mandate, 'invitation_token', v_token);
end $$;

-- Org admins invite colleagues ("Invite a colleague to a section"); staff may invite too.
create or replace function public.create_invitation(
  p_organization_id uuid, p_email text, p_role public.member_role default 'contributor',
  p_title text default null, p_sections text[] default '{}', p_mandate_id uuid default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_token text; v_id uuid;
begin
  if not (private.is_org_admin(p_organization_id) or private.is_staff_for_org(p_organization_id)) then
    raise exception 'only organisation admins can invite colleagues' using errcode = '42501';
  end if;
  if p_role = 'owner' and not (private.member_role(p_organization_id) = 'owner' or private.is_staff_for_org(p_organization_id)) then
    raise exception 'only an owner can invite another owner' using errcode = '42501';
  end if;
  if p_mandate_id is not null and private.mandate_org(p_mandate_id) <> p_organization_id then
    raise exception 'mandate does not belong to this organisation' using errcode = '23514';
  end if;

  -- one live invitation per email per organisation
  update public.invitations set revoked_at = now()
   where organization_id = p_organization_id and email = lower(trim(p_email))::extensions.citext
     and accepted_at is null and revoked_at is null;

  v_token := encode(extensions.gen_random_bytes(32), 'hex');
  insert into public.invitations (organization_id, email, role, title, sections, mandate_id, token_hash, invited_by)
  values (p_organization_id, lower(trim(p_email)), p_role, p_title, coalesce(p_sections, '{}'), p_mandate_id,
          encode(extensions.digest(v_token, 'sha256'), 'hex'), auth.uid())
  returning id into v_id;

  return jsonb_build_object('invitation_id', v_id, 'invitation_token', v_token);
end $$;

-- Signed-in user redeems an invitation token. Email must match the invitation.
create or replace function public.accept_invitation(p_token text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare inv public.invitations; v_email extensions.citext; s text;
begin
  if auth.uid() is null then raise exception 'sign in first' using errcode = '42501'; end if;

  select * into inv from public.invitations
   where token_hash = encode(extensions.digest(p_token, 'sha256'), 'hex')
   for update;
  if not found or inv.revoked_at is not null then
    raise exception 'invitation not found or revoked' using errcode = 'P0002';
  end if;
  if inv.accepted_at is not null then raise exception 'invitation already used' using errcode = 'P0001'; end if;
  if inv.expires_at < now() then raise exception 'invitation expired' using errcode = 'P0001'; end if;

  select email into v_email from public.profiles where id = auth.uid();
  if v_email is distinct from inv.email then
    raise exception 'this invitation was sent to a different email address' using errcode = '42501';
  end if;

  insert into public.organization_members (organization_id, user_id, role, title, invited_by)
  values (inv.organization_id, auth.uid(), inv.role, inv.title, inv.invited_by)
  on conflict (organization_id, user_id) do update
     set status = 'active', role = excluded.role, title = coalesce(excluded.title, public.organization_members.title);

  if inv.mandate_id is not null then
    foreach s in array inv.sections loop
      update public.mandate_sections set assignee_id = auth.uid()
       where mandate_id = inv.mandate_id and section = s;
    end loop;
  end if;

  update public.invitations set accepted_at = now(), accepted_by = auth.uid() where id = inv.id;

  perform private.log_activity(inv.organization_id, inv.mandate_id, 'member_joined',
    coalesce((select nullif(trim(coalesce(first_name, '') || ' ' || coalesce(last_name, '')), '')
                from public.profiles where id = auth.uid()), v_email::text)
    || ' accepted the invitation'
    || case when cardinality(inv.sections) > 0 then ' to complete Section ' || array_to_string(inv.sections, ', ') else '' end,
    jsonb_build_object('sections', inv.sections));

  return inv.organization_id;
end $$;

-- ── Profile workflow ────────────────────────────────────────────────────
-- Per-section progress for the dashboard ("4 of 6", "2 of 7", "1 of 3").
create or replace function public.section_progress(p_mandate_id uuid)
returns table (section text, answered int, total int, status public.section_status, assignee_id uuid, no_items_declared boolean)
language plpgsql stable security definer set search_path = '' as $$
declare o public.organizations; f public.financing_requests;
begin
  if not private.can_view_mandate(p_mandate_id) then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  select org.* into o from public.organizations org where org.id = private.mandate_org(p_mandate_id);
  select fr.* into f from public.financing_requests fr where fr.mandate_id = p_mandate_id;

  return query
  select s.section,
    case s.section
      when '01' then
        coalesce(o.legal_name is not null, false)::int
      + coalesce(o.country_of_incorporation is not null and o.principal_place_of_business is not null, false)::int
      + coalesce(o.institution_type is not null, false)::int
      + coalesce(o.regulatory_license_number is not null and o.supervising_authority is not null, false)::int
      + coalesce(exists (select 1 from public.shareholders sh where sh.organization_id = o.id)
         and not exists (select 1 from public.shareholders sh where sh.organization_id = o.id and sh.confirmed_at is null), false)::int
      + coalesce(o.is_rated = false or (o.is_rated and o.credit_rating is not null), false)::int
      when '02' then
        coalesce((f.amount is not null)::int + (f.instrument_type is not null)::int + (f.preferred_currency is not null)::int
      + (f.tenor_years is not null)::int + (f.target_pricing is not null)::int
      + (cardinality(f.use_of_proceeds) > 0)::int + (f.target_disbursement is not null)::int, 0)
      when '03' then (select count(*)::int from public.lender_relationships l where l.mandate_id = p_mandate_id)
      when '04' then (select count(*)::int from public.financing_discussions d where d.mandate_id = p_mandate_id)
      when '05' then (select count(distinct r.document_type)::int from public.document_requests r
                        join public.documents d on d.mandate_id = r.mandate_id and d.document_type = r.document_type
                                               and d.status in ('uploaded', 'under_review', 'accepted')
                       where r.mandate_id = p_mandate_id and r.waived_at is null)
    end,
    case s.section
      when '01' then 6 when '02' then 7
      when '05' then (select count(*)::int from public.document_requests r where r.mandate_id = p_mandate_id and r.waived_at is null)
      else null
    end,
    s.status, s.assignee_id, s.no_items_declared
  from public.mandate_sections s
  where s.mandate_id = p_mandate_id
  order by s.section;
end $$;

-- Everything the dashboard needs in one call.
create or replace function public.get_mandate_dashboard(p_mandate_id uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v jsonb; m public.mandates; is_staff boolean;
begin
  if not private.can_view_mandate(p_mandate_id) then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  select * into m from public.mandates where id = p_mandate_id;
  is_staff := private.is_staff_for_org(m.organization_id);

  select jsonb_build_object(
    'mandate', jsonb_build_object('id', m.id, 'reference', m.reference, 'kind', m.kind, 'stage', m.stage,
                                  'stage_changed_at', m.stage_changed_at, 'submitted_at', m.submitted_at),
    'organization', (select jsonb_build_object('id', o.id, 'legal_name', o.legal_name, 'display_name', o.display_name)
                       from public.organizations o where o.id = m.organization_id),
    'relationship_manager', (select jsonb_build_object('id', p.id, 'first_name', p.first_name, 'last_name', p.last_name,
                                                       'email', p.email, 'phone', p.phone)
                               from public.profiles p where p.id = m.relationship_manager_id),
    'sections', (select coalesce(jsonb_agg(to_jsonb(sp)), '[]') from public.section_progress(p_mandate_id) sp),
    'waiting_on_client', (select coalesce(jsonb_agg(to_jsonb(t) order by t.due_on nulls last, t.created_at), '[]')
                            from public.tasks t where t.mandate_id = m.id and t.side = 'client' and t.status = 'open'),
    'waiting_on_ieco',   (select coalesce(jsonb_agg(to_jsonb(t) order by t.due_on nulls last, t.created_at), '[]')
                            from public.tasks t where t.mandate_id = m.id and t.side = 'ieco' and t.status = 'open'),
    'team', (select coalesce(jsonb_agg(jsonb_build_object(
                'user_id', om.user_id, 'first_name', p.first_name, 'last_name', p.last_name, 'title', om.title,
                'role', om.role, 'status', om.status,
                'sections', (select coalesce(array_agg(ms.section order by ms.section), '{}')
                               from public.mandate_sections ms where ms.mandate_id = m.id and ms.assignee_id = om.user_id))), '[]')
               from public.organization_members om join public.profiles p on p.id = om.user_id
              where om.organization_id = m.organization_id),
    'pending_invitations', (select coalesce(jsonb_agg(jsonb_build_object('email', i.email, 'title', i.title,
                               'sections', i.sections, 'expires_at', i.expires_at)), '[]')
                              from public.invitations i
                             where i.organization_id = m.organization_id and i.accepted_at is null
                               and i.revoked_at is null and i.expires_at > now()
                               and (is_staff or private.is_org_admin(m.organization_id))),
    'recent_activity', (select coalesce(jsonb_agg(to_jsonb(a) order by a.created_at desc), '[]')
                          from (select id, kind, summary, created_at, actor_id from public.activity_events
                                 where organization_id = m.organization_id
                                   and (mandate_id is null or mandate_id = m.id)
                                   and (visible_to_client or is_staff)
                                 order by created_at desc limit 20) a)
  ) into v;
  return v;
end $$;

-- Client completes a task assigned to their side.
create or replace function public.complete_task(p_task_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare t public.tasks; org uuid;
begin
  select * into t from public.tasks where id = p_task_id for update;
  if not found then raise exception 'task not found' using errcode = 'P0002'; end if;
  org := private.mandate_org(t.mandate_id);
  if not (private.is_staff_for_org(org)
          or (t.side = 'client' and private.member_role(org) in ('owner', 'admin', 'contributor'))) then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  update public.tasks set status = 'done' where id = p_task_id;
end $$;

-- "Submit profile to I'ECO": locks client editing and opens the I'ECO review stage.
create or replace function public.submit_mandate(p_mandate_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.mandates;
begin
  select * into m from public.mandates where id = p_mandate_id for update;
  if not found then raise exception 'mandate not found' using errcode = 'P0002'; end if;
  if not (private.is_org_admin(m.organization_id) or private.is_staff_for_org(m.organization_id)) then
    raise exception 'only organisation admins can submit the profile' using errcode = '42501';
  end if;
  if m.stage <> 'profile_documents' then
    raise exception 'profile has already been submitted' using errcode = 'P0001';
  end if;

  update public.mandates
     set stage = 'ieco_review', submitted_at = now(), submitted_by = auth.uid()
   where id = p_mandate_id;

  insert into public.tasks (mandate_id, side, title, detail, assignee_id, created_by)
  values (p_mandate_id, 'ieco', 'Review submitted institutional profile',
          'Profile submitted by the client; review sections 01–05 and documents.', m.relationship_manager_id, auth.uid());

  perform private.log_activity(m.organization_id, m.id, 'mandate_submitted', 'Institutional profile submitted to I''ECO');
end $$;

-- Staff move a mandate between stages with an optional note.
create or replace function public.staff_set_mandate_stage(p_mandate_id uuid, p_stage public.mandate_stage, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_staff_for_org(private.mandate_org(p_mandate_id)) then
    raise exception 'staff only' using errcode = '42501';
  end if;
  update public.mandates set stage = p_stage where id = p_mandate_id;
  if p_note is not null then
    update public.mandate_stage_history set note = p_note
     where id = (select max(id) from public.mandate_stage_history where mandate_id = p_mandate_id);
  end if;
end $$;

-- ── Wealth ──────────────────────────────────────────────────────────────
-- Portfolio summary: latest NAV, positions valued at latest prices, cash, allocation by asset class.
create or replace function public.get_portfolio_summary(p_portfolio_id uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p public.portfolios; v jsonb;
begin
  select * into p from public.portfolios where id = p_portfolio_id;
  if not found or not private.can_view_org(p.organization_id) then
    raise exception 'not allowed' using errcode = '42501';
  end if;

  with pos as (
    select pp.*, lp.price as last_price, lp.price_date,
           pp.quantity * lp.price as market_value
      from public.portfolio_positions pp
      left join lateral (select price, price_date from public.instrument_prices ip
                          where ip.instrument_id = pp.instrument_id
                          order by price_date desc limit 1) lp on true
     where pp.portfolio_id = p.id)
  select jsonb_build_object(
    'portfolio', jsonb_build_object('id', p.id, 'name', p.name, 'base_currency', p.base_currency,
                                    'strategy', p.strategy, 'risk_profile', p.risk_profile, 'inception_date', p.inception_date,
                                    'custodian', p.custodian, 'benchmark', p.benchmark, 'account_number', p.account_number),
    'latest_valuation', (select to_jsonb(v2) from public.portfolio_valuations v2
                          where v2.portfolio_id = p.id order by as_of desc limit 1),
    'positions', (select coalesce(jsonb_agg(to_jsonb(pos) order by market_value desc nulls last), '[]') from pos),
    'cash', (select coalesce(jsonb_agg(to_jsonb(c)), '[]') from public.portfolio_cash_balances c where c.portfolio_id = p.id),
    'allocation', (select coalesce(jsonb_object_agg(asset_class, mv), '{}')
                     from (select asset_class, sum(market_value) mv from pos group by asset_class) a)
  ) into v;
  return v;
end $$;

-- ── Audit (staff: admin / compliance) ───────────────────────────────────
create or replace function public.get_audit_log(p_table text default null, p_record_id text default null, p_limit int default 200)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.profiles where id = auth.uid() and staff_role in ('admin', 'compliance')) then
    raise exception 'admin or compliance staff only' using errcode = '42501';
  end if;
  return (select coalesce(jsonb_agg(to_jsonb(l) order by l.occurred_at desc), '[]')
            from (select * from audit.log
                   where (p_table is null or table_name = p_table)
                     and (p_record_id is null or record_id = p_record_id)
                   order by occurred_at desc
                   limit least(greatest(p_limit, 1), 1000)) l);
end $$;

-- ── Grants ──────────────────────────────────────────────────────────────
revoke execute on all functions in schema public from public, anon;
grant execute on function public.submit_lead(public.lead_persona, text, text, text, text, text, text, text, jsonb, text, text) to anon, authenticated;
grant execute on function public.submit_eligibility_check(jsonb, text, text) to anon, authenticated;
grant execute on function public.subscribe_newsletter(text, text, text[]) to anon, authenticated;
grant execute on function
  public.touch_last_seen(),
  public.staff_onboard_client(text, text, public.client_type, public.mandate_kind, uuid),
  public.create_invitation(uuid, text, public.member_role, text, text[], uuid),
  public.accept_invitation(text),
  public.section_progress(uuid),
  public.get_mandate_dashboard(uuid),
  public.complete_task(uuid),
  public.submit_mandate(uuid),
  public.staff_set_mandate_stage(uuid, public.mandate_stage, text),
  public.get_portfolio_summary(uuid),
  public.get_audit_log(text, text, int)
to authenticated;

-- Future functions in public are not executable by anon unless granted explicitly.
alter default privileges in schema public revoke execute on functions from public, anon;
