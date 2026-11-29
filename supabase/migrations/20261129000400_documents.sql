-- I'ECO backend · 0004 · Documents (section 05) and private file storage

-- Catalogue of document types I'ECO can request.
create table public.document_types (
  code         text primary key check (code ~ '^[a-z0-9_]+$'),
  label        text not null,
  description  text,
  section      text check (section in ('01', '02', '03', '04', '05')),
  sort_order   int not null default 0
);

insert into public.document_types (code, label, description, section, sort_order) values
  ('investor_deck',        'Institutional investor deck / presentation', 'Covers most of sections 01–02 if available.', '05', 10),
  ('audited_financials',   'Audited IFRS financial statements', 'Latest two financial years, including full notes. PDF preferred.', '05', 20),
  ('ownership_chart',      'Ownership structure chart', 'Optional if included in the investor deck.', '05', 30),
  ('management_accounts',  'Interim management accounts', null, '05', 40),
  ('regulatory_license',   'Regulatory licence', null, '01', 50),
  ('kyc_certificate_incorporation', 'Certificate of incorporation', null, null, 60),
  ('kyc_articles',         'Articles / memorandum of association', null, null, 70),
  ('kyc_director_id',      'Director identification', null, null, 80),
  ('lender_schedule',      'Lender schedule (Excel import)', 'Source for section 03 import.', '03', 90),
  ('portfolio_statement',  'Portfolio statement', 'Issued by I''ECO for money-management clients.', null, 100),
  ('engagement_letter',    'Engagement letter', 'Issued by I''ECO.', null, 110),
  ('other',                'Other document', null, null, 999);

-- Which documents a mandate requires (drives the "1 of 3" counter and "Missing" badges).
create table public.document_requests (
  id            uuid primary key default gen_random_uuid(),
  mandate_id    uuid not null references public.mandates (id) on delete cascade,
  document_type text not null references public.document_types (code),
  is_required   boolean not null default true,
  note          text check (char_length(note) <= 500),
  waived_at     timestamptz,
  waived_by     uuid references public.profiles (id) on delete set null,
  created_at    timestamptz not null default now(),
  unique (mandate_id, document_type)
);

-- Every uploaded file. Versions: a replacement supersedes the previous row.
create table public.documents (
  id              uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id) on delete cascade,
  mandate_id      uuid references public.mandates (id) on delete set null,
  document_type   text not null references public.document_types (code) default 'other',
  storage_bucket  text not null default 'client-documents',
  storage_path    text not null unique,
  file_name       text not null check (char_length(file_name) between 1 and 255),
  mime_type       text,
  size_bytes      bigint check (size_bytes >= 0),
  sha256          text check (sha256 ~ '^[0-9a-f]{64}$'),
  status          public.document_status not null default 'uploaded',
  review_note     text,
  reviewed_by     uuid references public.profiles (id) on delete set null,
  reviewed_at     timestamptz,
  supersedes_id   uuid references public.documents (id) on delete set null,
  issued_by_ieco  boolean not null default false,
  uploaded_by     uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at      timestamptz not null default now(),
  -- path must start with the organisation folder so storage policies line up
  check (storage_path like organization_id::text || '/%')
);
create index on public.documents (organization_id, created_at desc);
create index on public.documents (mandate_id, document_type);

-- When a new version is uploaded, mark the previous one superseded.
create or replace function private.supersede_previous_document()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.supersedes_id is not null then
    update public.documents set status = 'superseded'
     where id = new.supersedes_id and organization_id = new.organization_id;
  end if;
  return new;
end $$;
create trigger documents_supersede after insert on public.documents
  for each row execute function private.supersede_previous_document();

-- Clients cannot change review fields.
create or replace function private.guard_document_update()
returns trigger language plpgsql set search_path = '' as $$
begin
  if current_user in ('authenticated', 'anon') and not private.is_staff_for_org(old.organization_id) then
    raise exception 'documents are immutable for clients; upload a new version instead' using errcode = '42501';
  end if;
  if new.status is distinct from old.status and new.status in ('accepted', 'rejected') then
    new.reviewed_by := auth.uid();
    new.reviewed_at := now();
  end if;
  return new;
end $$;
create trigger documents_guard before update on public.documents
  for each row execute function private.guard_document_update();

-- ── Storage bucket ──────────────────────────────────────────────────────
-- Private bucket; files are only ever served via short-lived signed URLs.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'client-documents', 'client-documents', false, 52428800,  -- 50 MB
  array[
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'text/csv',
    'image/png', 'image/jpeg'
  ]
)
on conflict (id) do nothing;

-- Object path convention: {organization_id}/{mandate_id or 'general'}/{uuid}-{file name}
create or replace function private.storage_org(object_name text)
returns uuid language plpgsql immutable set search_path = '' as $$
declare first_folder text := split_part(object_name, '/', 1);
begin
  return first_folder::uuid;
exception when others then
  return null;
end $$;
grant execute on function private.storage_org(text) to authenticated, service_role;

create policy "client documents: read own organisation"
  on storage.objects for select to authenticated
  using (bucket_id = 'client-documents' and private.can_view_org(private.storage_org(name)));

create policy "client documents: upload to own organisation"
  on storage.objects for insert to authenticated
  with check (
    bucket_id = 'client-documents'
    and (
      private.member_role(private.storage_org(name)) in ('owner', 'admin', 'contributor')
      or private.is_staff_for_org(private.storage_org(name))
    )
  );

-- Only staff may delete or overwrite stored files (keeps an immutable record for compliance).
create policy "client documents: staff update"
  on storage.objects for update to authenticated
  using (bucket_id = 'client-documents' and private.is_staff_for_org(private.storage_org(name)));

create policy "client documents: staff delete"
  on storage.objects for delete to authenticated
  using (bucket_id = 'client-documents' and private.is_staff_for_org(private.storage_org(name)));
