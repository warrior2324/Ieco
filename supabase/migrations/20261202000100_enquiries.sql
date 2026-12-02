-- I'ECO backend · 0010 · Website enquiries (homepage eligibility check)
-- Structured fields on leads so staff can filter enquiries, plus delivery tracking
-- for the automatic notification email sent by the `submit-enquiry` Edge Function.

alter table public.leads
  add column if not exists job_title          text check (char_length(job_title) <= 150),
  add column if not exists institution_type   text check (char_length(institution_type) <= 120),
  add column if not exists total_assets_band  text check (char_length(total_assets_band) <= 60),
  add column if not exists instruments        text[] not null default '{}',
  add column if not exists amount_band        text check (char_length(amount_band) <= 60),
  add column if not exists fit                text check (fit in ('strong', 'possible', 'review')),
  add column if not exists notified_at        timestamptz,
  add column if not exists notify_error       text;

create index if not exists leads_created_idx on public.leads (created_at desc);

comment on column public.leads.notified_at  is 'When the enquiry email reached the SMTP server (null = not sent).';
comment on column public.leads.notify_error is 'Last SMTP error, if the notification could not be sent.';

-- Server-side code (Edge Functions) runs as service_role and must be able to call the API functions.
grant execute on all functions in schema public to service_role;
alter default privileges in schema public grant execute on functions to service_role;
