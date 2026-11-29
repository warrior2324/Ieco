-- I'ECO backend · 0005 · Wealth / money management
-- Portfolios, instruments, an immutable transaction ledger, positions and valuations.
-- Clients read; only I'ECO staff (or the service role, e.g. custodian feeds) write.

create table public.instruments (
  id            uuid primary key default gen_random_uuid(),
  isin          text unique check (isin ~ '^[A-Z]{2}[A-Z0-9]{9}[0-9]$'),
  ticker        text,
  name          text not null check (char_length(name) between 1 and 300),
  asset_class   public.asset_class not null,
  currency      public.currency_code not null,
  country       char(2) check (country ~ '^[A-Z]{2}$'),
  issuer        text,
  maturity_date date,
  coupon_rate   numeric(9, 6),
  is_active     boolean not null default true,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);
create index on public.instruments (asset_class);

create table public.instrument_prices (
  instrument_id uuid not null references public.instruments (id) on delete cascade,
  price_date    date not null,
  price         numeric(24, 8) not null check (price >= 0),
  currency      public.currency_code not null,
  source        text not null default 'manual',
  primary key (instrument_id, price_date)
);

create table public.fx_rates (
  rate_date      date not null,
  base_currency  public.currency_code not null,
  quote_currency public.currency_code not null,
  rate           numeric(24, 10) not null check (rate > 0),
  source         text not null default 'manual',
  primary key (rate_date, base_currency, quote_currency)
);

create table public.portfolios (
  id               uuid primary key default gen_random_uuid(),
  organization_id  uuid not null references public.organizations (id) on delete restrict,
  mandate_id       uuid references public.mandates (id) on delete set null,
  name             text not null check (char_length(name) between 1 and 200),
  account_number   text unique,
  base_currency    public.currency_code not null default 'USD',
  strategy         text check (char_length(strategy) <= 200),
  risk_profile     text check (risk_profile in ('conservative', 'moderate', 'balanced', 'growth', 'aggressive')),
  custodian        text,
  benchmark        text,
  inception_date   date,
  closed_at        timestamptz,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now()
);
create index on public.portfolios (organization_id);

-- Ledger: append-only. Corrections are new rows that reverse the original.
create table public.portfolio_transactions (
  id              uuid primary key default gen_random_uuid(),
  portfolio_id    uuid not null references public.portfolios (id) on delete restrict,
  type            public.transaction_type not null,
  instrument_id   uuid references public.instruments (id) on delete restrict,
  trade_date      date not null,
  settle_date     date,
  quantity        numeric(28, 8),
  price           numeric(24, 8),
  gross_amount    public.money not null,              -- signed, in currency: + inflow to cash, − outflow
  fees            public.money not null default 0,
  taxes           public.money not null default 0,
  currency        public.currency_code not null,
  fx_rate_to_base numeric(24, 10) not null default 1 check (fx_rate_to_base > 0),
  description     text,
  external_ref    text,
  reverses_id     uuid references public.portfolio_transactions (id) on delete restrict,
  created_by      uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at      timestamptz not null default now(),
  check (settle_date is null or settle_date >= trade_date),
  check (type not in ('buy', 'sell') or (instrument_id is not null and quantity is not null and quantity > 0 and price is not null)),
  unique (portfolio_id, external_ref)
);
create index on public.portfolio_transactions (portfolio_id, trade_date desc);
create index on public.portfolio_transactions (instrument_id);

create or replace function private.ledger_is_append_only()
returns trigger language plpgsql set search_path = '' as $$
begin
  raise exception 'portfolio_transactions is append-only; post a reversing entry instead' using errcode = '42501';
end $$;
create trigger portfolio_transactions_append_only
  before update or delete on public.portfolio_transactions
  for each row execute function private.ledger_is_append_only();

-- Daily NAV snapshots (from custodian feed or nightly job).
create table public.portfolio_valuations (
  portfolio_id   uuid not null references public.portfolios (id) on delete cascade,
  as_of          date not null,
  nav            public.money not null,
  cash           public.money not null default 0,
  currency       public.currency_code not null,
  net_flows      public.money not null default 0,
  return_day     numeric(12, 8),
  return_ytd     numeric(12, 8),
  return_itd     numeric(12, 8),
  source         text not null default 'calculated',
  created_at     timestamptz not null default now(),
  primary key (portfolio_id, as_of)
);

-- Current positions derived from the ledger (signed quantities; cost in transaction currency).
create view public.portfolio_positions
with (security_invoker = true) as
select
  t.portfolio_id,
  t.instrument_id,
  i.name            as instrument_name,
  i.asset_class,
  i.currency,
  sum(case t.type when 'buy' then t.quantity when 'transfer_in' then coalesce(t.quantity, 0)
                  when 'sell' then -t.quantity when 'transfer_out' then -coalesce(t.quantity, 0) else 0 end) as quantity,
  sum(case when t.type = 'buy' then t.quantity * t.price + t.fees else 0 end)
    / nullif(sum(case when t.type = 'buy' then t.quantity else 0 end), 0) as average_cost,
  max(t.trade_date) as last_trade_date
from public.portfolio_transactions t
join public.instruments i on i.id = t.instrument_id
where t.instrument_id is not null
group by t.portfolio_id, t.instrument_id, i.name, i.asset_class, i.currency
having sum(case t.type when 'buy' then t.quantity when 'transfer_in' then coalesce(t.quantity, 0)
                       when 'sell' then -t.quantity when 'transfer_out' then -coalesce(t.quantity, 0) else 0 end) <> 0;

-- Cash balance per portfolio and currency.
create view public.portfolio_cash_balances
with (security_invoker = true) as
select portfolio_id, currency, sum(gross_amount - fees - taxes) as balance
from public.portfolio_transactions
group by portfolio_id, currency;

create trigger instruments_updated_at before update on public.instruments for each row execute function private.set_updated_at();
create trigger portfolios_updated_at  before update on public.portfolios  for each row execute function private.set_updated_at();

create or replace function private.portfolio_org(p uuid)
returns uuid language sql stable security definer set search_path = '' as $$
  select organization_id from public.portfolios where id = p;
$$;
grant execute on function private.portfolio_org(uuid) to authenticated, service_role;
