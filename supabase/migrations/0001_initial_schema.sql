-- INTIZOMLY: initial Supabase schema (single-owner personal installation)
create extension if not exists pgcrypto;

create table if not exists public.users (
  id uuid primary key default gen_random_uuid(),
  telegram_id bigint not null unique,
  first_name text not null default '',
  username text,
  language text not null default 'uz',
  timezone text not null default 'Asia/Tashkent',
  created_at timestamptz not null default now()
);

create table if not exists public.transactions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  kind text not null check (kind in ('income','expense')),
  amount numeric(18,2) not null check (amount > 0),
  currency varchar(3) not null default 'UZS',
  category text,
  description text not null default '',
  occurred_on date not null default (now() at time zone 'Asia/Tashkent')::date,
  source text not null default 'manual' check (source in ('manual','bot')),
  raw_text text,
  source_ref text unique,
  created_at timestamptz not null default now(),
  deleted_at timestamptz,
  constraint transactions_category_check check (category is null or category in ('food','transport','education','shopping','health','entertainment','family','other'))
);
create index if not exists ix_transactions_user_date on public.transactions(user_id, occurred_on desc) where deleted_at is null;
create index if not exists ix_transactions_user_created on public.transactions(user_id, created_at desc);

-- All client roles are denied direct table access. Edge Functions use service-role
-- credentials only after verifying Telegram initData and the configured owner ID.
alter table public.users enable row level security;
alter table public.transactions enable row level security;
revoke all on public.users, public.transactions from anon, authenticated;
