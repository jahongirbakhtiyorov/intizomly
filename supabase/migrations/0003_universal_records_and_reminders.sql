-- Universal activity stream powers cross-device timeline and bot-driven logging.
create table if not exists public.activity_records (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  kind text not null check (kind in ('income','expense','debt_lent','debt_borrowed','food','water','prayer','prayer_missed','prayer_qaza','quran','study','activity','sleep','task','habit','goal','note')),
  title text not null,
  amount numeric(18,3),
  unit text,
  category text,
  occurred_at timestamptz not null default now(),
  payload jsonb not null default '{}'::jsonb,
  source text not null default 'miniapp' check (source in ('miniapp','telegram','system')),
  source_ref text,
  created_at timestamptz not null default now(),
  unique(source_ref)
);
create index if not exists activity_records_user_time on public.activity_records(user_id, occurred_at desc);
alter table public.activity_records enable row level security;
revoke all on public.activity_records from anon, authenticated;

-- Notification queue. A scheduled Edge Function/pg_cron job delivers due rows via Telegram.
create table if not exists public.reminder_jobs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  title text not null,
  message text not null,
  fire_at timestamptz not null,
  status text not null default 'pending' check(status in ('pending','sent','cancelled','failed')),
  source_ref text,
  sent_at timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists reminder_jobs_due on public.reminder_jobs(fire_at) where status='pending';
alter table public.reminder_jobs enable row level security;
revoke all on public.reminder_jobs from anon, authenticated;

-- Optional cron extension. Configure pg_cron + pg_net in Supabase dashboard and schedule
-- the `reminder-worker` Edge Function using the deployment guide.
