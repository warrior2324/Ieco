-- I'ECO backend · 0011 · Explicit Data API table privileges
-- This project does not auto-grant table privileges. Grant them explicitly:
--   service_role: full access (server-side only, bypasses RLS)
--   authenticated: CRUD, always filtered by the row-level-security policies
--   anon: nothing (website forms use the submit_* functions / submit-enquiry Edge Function)
grant select, insert, update, delete on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;
grant select, insert, update, delete on all tables in schema public to authenticated;
grant usage, select on all sequences in schema public to authenticated;
revoke all on all tables in schema public from anon;

-- keep column-level restriction: clients may only revoke invitations
revoke update on public.invitations from authenticated;
grant update (revoked_at) on public.invitations to authenticated;

alter default privileges in schema public grant select, insert, update, delete on tables to service_role, authenticated;
alter default privileges in schema public grant usage, select on sequences to service_role, authenticated;
alter default privileges in schema public revoke all on tables from anon;
