-- I'ECO backend · 0007 · Row level security
-- Principles:
--   • RLS on every table; anon gets nothing (website forms go through RPCs in 0008).
--   • Clients see only their own organisation; staff see only organisations they cover (admins: all).
--   • Writes that change workflow state (stages, reviews, ledger) are staff-only.

-- ── Enable RLS everywhere and strip anon table access ───────────────────
do $$
declare t record;
begin
  for t in select tablename from pg_tables where schemaname = 'public' loop
    execute format('alter table public.%I enable row level security', t.tablename);
    execute format('revoke all on public.%I from anon', t.tablename);
  end loop;
end $$;
revoke all on public.portfolio_positions, public.portfolio_cash_balances from anon;
alter table audit.log enable row level security;

-- ── Extra guards for columns clients must not change ────────────────────
create or replace function private.guard_organization_update()
returns trigger language plpgsql set search_path = '' as $$
begin
  -- Trusted server-side functions (security definer, run as owner) are allowed through.
  if current_user not in ('authenticated', 'anon') then return new; end if;
  if not private.is_staff_for_org(old.id) then
    if new.relationship_manager_id is distinct from old.relationship_manager_id
       or new.kyc_status            is distinct from old.kyc_status
       or new.kyc_reviewed_at       is distinct from old.kyc_reviewed_at
       or new.archived_at           is distinct from old.archived_at
       or new.client_type           is distinct from old.client_type
       or new.prefilled_from_register is distinct from old.prefilled_from_register then
      raise exception 'only I''ECO staff can change these fields' using errcode = '42501';
    end if;
  end if;
  return new;
end $$;
create trigger organizations_guard before update on public.organizations
  for each row execute function private.guard_organization_update();

create or replace function private.guard_member_update()
returns trigger language plpgsql set search_path = '' as $$
begin
  -- Trusted server-side functions (security definer, run as owner) are allowed through.
  if current_user not in ('authenticated', 'anon') then return new; end if;
  if private.is_staff_for_org(old.organization_id) then return new; end if;
  if old.user_id = auth.uid() and new.role is distinct from old.role then
    raise exception 'you cannot change your own role' using errcode = '42501';
  end if;
  if (new.role = 'owner' or old.role = 'owner') and private.member_role(old.organization_id) <> 'owner' then
    raise exception 'only an owner can grant or remove the owner role' using errcode = '42501';
  end if;
  if new.user_id <> old.user_id or new.organization_id <> old.organization_id then
    raise exception 'membership keys are immutable' using errcode = '42501';
  end if;
  return new;
end $$;
create trigger organization_members_guard before update on public.organization_members
  for each row execute function private.guard_member_update();

create or replace function private.guard_section_update()
returns trigger language plpgsql set search_path = '' as $$
declare org uuid := private.mandate_org(old.mandate_id);
begin
  -- Trusted server-side functions (security definer, run as owner) are allowed through.
  if current_user not in ('authenticated', 'anon') then return new; end if;
  if private.is_staff_for_org(org) then return new; end if;
  if new.assignee_id is distinct from old.assignee_id then
    if not private.is_org_admin(org) then
      raise exception 'only organisation admins can reassign sections' using errcode = '42501';
    end if;
    if new.assignee_id is not null and not exists (
      select 1 from public.organization_members
       where organization_id = org and user_id = new.assignee_id and status = 'active') then
      raise exception 'assignee must be an active member of the organisation' using errcode = '23514';
    end if;
  end if;
  return new;
end $$;
create trigger mandate_sections_guard before update on public.mandate_sections
  for each row execute function private.guard_section_update();

-- ── profiles ────────────────────────────────────────────────────────────
create or replace function private.can_see_profile(p uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select p = auth.uid()
      or private.is_staff()
      -- colleagues in a shared organisation
      or exists (select 1 from public.organization_members a
                   join public.organization_members b on b.organization_id = a.organization_id
                  where a.user_id = auth.uid() and a.status = 'active' and b.user_id = p)
      -- I'ECO staff covering one of my organisations (RM card)
      or exists (select 1 from public.organization_members m
                   join public.organizations o on o.id = m.organization_id
                  where m.user_id = auth.uid() and m.status = 'active'
                    and (o.relationship_manager_id = p
                         or exists (select 1 from public.staff_assignments s
                                     where s.organization_id = o.id and s.staff_id = p)));
$$;
grant execute on function private.can_see_profile(uuid) to authenticated;

create policy profiles_select on public.profiles for select to authenticated
  using (private.can_see_profile(id));
create policy profiles_update_self on public.profiles for update to authenticated
  using (id = (select auth.uid()) or private.is_admin_staff())
  with check (id = (select auth.uid()) or private.is_admin_staff());

-- ── organizations ───────────────────────────────────────────────────────
create policy organizations_select on public.organizations for select to authenticated
  using (private.can_view_org(id));
create policy organizations_insert on public.organizations for insert to authenticated
  with check (private.is_staff());
create policy organizations_update on public.organizations for update to authenticated
  using (private.can_edit_overview(id)) with check (private.can_edit_overview(id));
create policy organizations_delete on public.organizations for delete to authenticated
  using (private.is_admin_staff());

-- ── organization_members ────────────────────────────────────────────────
create policy members_select on public.organization_members for select to authenticated
  using (private.can_view_org(organization_id));
create policy members_insert on public.organization_members for insert to authenticated
  with check (private.is_staff_for_org(organization_id));
create policy members_update on public.organization_members for update to authenticated
  using (private.is_org_admin(organization_id) or private.is_staff_for_org(organization_id))
  with check (private.is_org_admin(organization_id) or private.is_staff_for_org(organization_id));
create policy members_delete on public.organization_members for delete to authenticated
  using (private.is_staff_for_org(organization_id)
         or (private.is_org_admin(organization_id) and role <> 'owner')
         or (user_id = (select auth.uid()) and role <> 'owner'));

-- ── staff_assignments / staff_notes ─────────────────────────────────────
create policy staff_assignments_select on public.staff_assignments for select to authenticated
  using (private.can_view_org(organization_id));
create policy staff_assignments_write on public.staff_assignments for all to authenticated
  using (private.is_admin_staff()) with check (private.is_admin_staff());

create policy staff_notes_all on public.staff_notes for all to authenticated
  using (private.is_staff_for_org(organization_id))
  with check (private.is_staff_for_org(organization_id));

-- ── invitations (created/accepted via RPC) ──────────────────────────────
create policy invitations_select on public.invitations for select to authenticated
  using (private.is_org_admin(organization_id) or private.is_staff_for_org(organization_id));
create policy invitations_update on public.invitations for update to authenticated
  using (private.is_org_admin(organization_id) or private.is_staff_for_org(organization_id))
  with check (private.is_org_admin(organization_id) or private.is_staff_for_org(organization_id));
revoke update on public.invitations from authenticated;
grant update (revoked_at) on public.invitations to authenticated;   -- clients can only revoke

-- ── mandates & workflow ─────────────────────────────────────────────────
create policy mandates_select on public.mandates for select to authenticated
  using (private.can_view_org(organization_id));
create policy mandates_insert on public.mandates for insert to authenticated
  with check (private.is_staff_for_org(organization_id));
create policy mandates_update on public.mandates for update to authenticated
  using (private.is_staff_for_org(organization_id)) with check (private.is_staff_for_org(organization_id));
create policy mandates_delete on public.mandates for delete to authenticated
  using (private.is_admin_staff());

create policy stage_history_select on public.mandate_stage_history for select to authenticated
  using (private.can_view_mandate(mandate_id));

create policy sections_select on public.mandate_sections for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy sections_update on public.mandate_sections for update to authenticated
  using (private.can_edit_section(mandate_id, section)
         or private.is_org_admin(private.mandate_org(mandate_id)))
  with check (private.can_edit_section(mandate_id, section)
         or private.is_org_admin(private.mandate_org(mandate_id)));

-- Section 01 · shareholders
create policy shareholders_select on public.shareholders for select to authenticated
  using (private.can_view_org(organization_id));
create policy shareholders_write on public.shareholders for all to authenticated
  using (private.can_edit_overview(organization_id)) with check (private.can_edit_overview(organization_id));

-- Section 02 · financing request (row created by trigger)
create policy financing_requests_select on public.financing_requests for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy financing_requests_update on public.financing_requests for update to authenticated
  using (private.can_edit_section(mandate_id, '02')) with check (private.can_edit_section(mandate_id, '02'));

-- Section 03 · lenders
create policy lenders_select on public.lender_relationships for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy lenders_write on public.lender_relationships for all to authenticated
  using (private.can_edit_section(mandate_id, '03')) with check (private.can_edit_section(mandate_id, '03'));

-- Section 04 · discussions
create policy discussions_select on public.financing_discussions for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy discussions_write on public.financing_discussions for all to authenticated
  using (private.can_edit_section(mandate_id, '04')) with check (private.can_edit_section(mandate_id, '04'));

-- Tasks: clients read; staff write (clients complete theirs via complete_task RPC)
create policy tasks_select on public.tasks for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy tasks_write on public.tasks for all to authenticated
  using (private.is_staff_for_org(private.mandate_org(mandate_id)))
  with check (private.is_staff_for_org(private.mandate_org(mandate_id)));

-- Investors: staff only; matches visible to client only when released
create policy investors_staff on public.investors for all to authenticated
  using (private.is_staff()) with check (private.is_staff());
create policy matches_select on public.mandate_investor_matches for select to authenticated
  using (private.is_staff_for_org(private.mandate_org(mandate_id))
         or (visible_to_client and private.is_member(private.mandate_org(mandate_id))));
create policy matches_write on public.mandate_investor_matches for all to authenticated
  using (private.is_staff_for_org(private.mandate_org(mandate_id)))
  with check (private.is_staff_for_org(private.mandate_org(mandate_id)));

-- ── documents ───────────────────────────────────────────────────────────
create policy document_types_select on public.document_types for select to authenticated using (true);
create policy document_types_write  on public.document_types for all to authenticated
  using (private.is_admin_staff()) with check (private.is_admin_staff());

create policy document_requests_select on public.document_requests for select to authenticated
  using (private.can_view_mandate(mandate_id));
create policy document_requests_write on public.document_requests for all to authenticated
  using (private.is_staff_for_org(private.mandate_org(mandate_id)))
  with check (private.is_staff_for_org(private.mandate_org(mandate_id)));

create policy documents_select on public.documents for select to authenticated
  using (private.can_view_org(organization_id));
create policy documents_insert on public.documents for insert to authenticated
  with check (
    (mandate_id is null or private.mandate_org(mandate_id) = organization_id)
    and (
      private.is_staff_for_org(organization_id)
      or (private.member_role(organization_id) in ('owner', 'admin', 'contributor')
          and uploaded_by = (select auth.uid())
          and status = 'uploaded' and not issued_by_ieco)
    ));
create policy documents_update on public.documents for update to authenticated
  using (private.is_staff_for_org(organization_id)) with check (private.is_staff_for_org(organization_id));
create policy documents_delete on public.documents for delete to authenticated
  using (private.is_admin_staff());

-- ── wealth ──────────────────────────────────────────────────────────────
create policy instruments_select on public.instruments for select to authenticated using (true);
create policy instruments_write  on public.instruments for all to authenticated
  using (private.is_staff()) with check (private.is_staff());
create policy prices_select on public.instrument_prices for select to authenticated using (true);
create policy prices_write  on public.instrument_prices for all to authenticated
  using (private.is_staff()) with check (private.is_staff());
create policy fx_select on public.fx_rates for select to authenticated using (true);
create policy fx_write  on public.fx_rates for all to authenticated
  using (private.is_staff()) with check (private.is_staff());

create policy portfolios_select on public.portfolios for select to authenticated
  using (private.can_view_org(organization_id));
create policy portfolios_write on public.portfolios for all to authenticated
  using (private.is_staff_for_org(organization_id)) with check (private.is_staff_for_org(organization_id));

create policy ptx_select on public.portfolio_transactions for select to authenticated
  using (private.can_view_org(private.portfolio_org(portfolio_id)));
create policy ptx_insert on public.portfolio_transactions for insert to authenticated
  with check (private.is_staff_for_org(private.portfolio_org(portfolio_id)));

create policy valuations_select on public.portfolio_valuations for select to authenticated
  using (private.can_view_org(private.portfolio_org(portfolio_id)));
create policy valuations_write on public.portfolio_valuations for all to authenticated
  using (private.is_staff_for_org(private.portfolio_org(portfolio_id)))
  with check (private.is_staff_for_org(private.portfolio_org(portfolio_id)));

-- ── intake & activity ───────────────────────────────────────────────────
create policy leads_staff on public.leads for all to authenticated
  using (private.is_staff()) with check (private.is_staff());
create policy eligibility_staff on public.eligibility_checks for select to authenticated
  using (private.is_staff());
create policy newsletter_staff on public.newsletter_subscribers for all to authenticated
  using (private.is_admin_staff()) with check (private.is_admin_staff());

create policy activity_select on public.activity_events for select to authenticated
  using (private.is_staff_for_org(organization_id)
         or (visible_to_client and private.is_member(organization_id)));
