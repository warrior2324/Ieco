-- 14 Dec 2026
-- 1. Client portal: only emails on the access list (public.pre_authorized_members) or holding a live
--    invitation can create an account. Everyone else is refused before an account exists.
-- 2. Website forms: a per-address counter so one sender cannot flood the forms.

create or replace function private.enforce_portal_access()
returns trigger
language plpgsql
security definer
set search_path to ''
as $$
begin
  if new.email is null then
    raise exception 'portal_access_denied';
  end if;
  if exists (select 1 from public.pre_authorized_members p where lower(p.email::text) = lower(new.email))
     or exists (select 1 from public.invitations i where lower(i.email::text) = lower(new.email)
                and i.revoked_at is null and i.accepted_at is null and i.expires_at > now()) then
    return new;
  end if;
  raise exception 'portal_access_denied';
end $$;

revoke all on function private.enforce_portal_access() from public, anon, authenticated;

drop trigger if exists enforce_portal_access on auth.users;
create trigger enforce_portal_access
  before insert on auth.users
  for each row execute function private.enforce_portal_access();

create table if not exists public.form_hits (
  id bigint generated always as identity primary key,
  ip_hash text not null,
  kind text not null,
  created_at timestamptz not null default now()
);
create index if not exists form_hits_ip_time on public.form_hits (ip_hash, created_at desc);
alter table public.form_hits enable row level security;
revoke all on public.form_hits from anon, authenticated;
comment on table public.form_hits is 'One row per website form submission, keyed by a salted hash of the sender address. Written and read only by the submit-enquiry function. Safe to empty at any time.';

-- 3. Accounts created before the gate existed whose email is not on the access list are suspended
--    (not deleted). To restore one: add the email to pre_authorized_members and set banned_until to null.
update auth.users u set banned_until = 'infinity'
where not exists (select 1 from public.pre_authorized_members p where lower(p.email::text) = lower(u.email));
