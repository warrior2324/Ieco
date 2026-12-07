-- Introductory calls booked from the website. One active booking per 30-minute slot.
create table if not exists public.call_bookings (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid references public.leads(id) on delete set null,
  slot_start timestamptz not null,
  slot_minutes smallint not null default 30 check (slot_minutes between 15 and 120),
  status text not null default 'booked' check (status in ('booked', 'confirmed', 'cancelled', 'completed')),
  name text not null,
  email citext not null,
  company text,
  phone text,
  topic text,
  locale text not null default 'en',
  notified_at timestamptz,
  notify_error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists call_bookings_one_per_slot on public.call_bookings (slot_start) where status <> 'cancelled';
create index if not exists call_bookings_slot_idx on public.call_bookings (slot_start);
alter table public.call_bookings enable row level security;
revoke all on public.call_bookings from anon, authenticated;
grant all on public.call_bookings to service_role;
comment on table public.call_bookings is 'Introductory calls booked from the public website (written only by the submit-enquiry edge function).';
