-- I'ECO backend · 0001 · Foundation
-- Extensions, private schema for internal helpers, enums and shared utilities.

create extension if not exists pgcrypto with schema extensions;
create extension if not exists citext with schema extensions;

-- Internal helpers live here; this schema is NOT exposed through the Data API.
create schema if not exists private;
revoke all on schema private from public;
grant usage on schema private to authenticated, service_role;

-- Audit trail lives in its own schema, also not exposed.
create schema if not exists audit;
revoke all on schema audit from public;

-- ── Enums ────────────────────────────────────────────────────────────────
create type public.client_type as enum
  ('financial_institution', 'corporate', 'family_office', 'individual', 'investor');

create type public.institution_type as enum
  ('commercial_bank', 'microfinance_institution', 'leasing_company', 'non_bank_financial_institution', 'other');

create type public.member_role   as enum ('owner', 'admin', 'contributor', 'viewer');
create type public.member_status as enum ('invited', 'active', 'suspended');
create type public.staff_role    as enum ('relationship_manager', 'analyst', 'compliance', 'admin');

create type public.mandate_kind  as enum ('financing_advisory', 'transaction_advisory', 'money_management');
create type public.mandate_stage as enum
  ('profile_documents', 'ieco_review', 'investor_matching', 'indicative_terms', 'closing',
   'completed', 'on_hold', 'withdrawn');

create type public.section_status as enum ('not_started', 'in_progress', 'completed');

create type public.instrument_type as enum
  ('senior_loan', 'subordinated_debt', 'trade_finance_line', 'guarantee_facility', 'equity', 'other');

create type public.document_status as enum ('uploaded', 'under_review', 'accepted', 'rejected', 'superseded');
create type public.task_side       as enum ('client', 'ieco');
create type public.task_status     as enum ('open', 'done', 'cancelled');

create type public.lead_persona as enum ('financial_institution', 'lender_investor', 'existing_client', 'other');
create type public.lead_status  as enum ('new', 'contacted', 'qualified', 'converted', 'disqualified');

create type public.asset_class as enum
  ('cash', 'fixed_income', 'equity', 'fund', 'commodity', 'private_debt', 'private_equity',
   'real_estate', 'derivative', 'other');
create type public.transaction_type as enum
  ('buy', 'sell', 'deposit', 'withdrawal', 'dividend', 'interest', 'fee', 'tax', 'fx', 'transfer_in', 'transfer_out');

-- ── Domains ──────────────────────────────────────────────────────────────
create domain public.currency_code as char(3) check (value ~ '^[A-Z]{3}$');
create domain public.money         as numeric(20, 2);
create domain public.percentage    as numeric(7, 4) check (value >= 0 and value <= 100);

-- ── Utilities ────────────────────────────────────────────────────────────
create or replace function private.set_updated_at()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;
