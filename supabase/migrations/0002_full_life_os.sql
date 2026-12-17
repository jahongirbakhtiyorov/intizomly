-- INTIZOMLY full life-management schema. Run after 0001_initial_schema.sql.
create extension if not exists pgcrypto;

create table if not exists public.user_settings (
 user_id uuid primary key references public.users(id) on delete cascade,
 display_name text, language text not null default 'uz', timezone text not null default 'Asia/Tashkent',
 currency text not null default 'UZS', cup_size_ml integer not null default 250 check(cup_size_ml between 50 and 1000),
 city text not null default 'Tashkent', quiet_hours jsonb not null default '{}'::jsonb,
 dashboard_widgets jsonb not null default '[]'::jsonb, preferences jsonb not null default '{}'::jsonb,
 updated_at timestamptz not null default now()
);
create table if not exists public.tasks (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, description text default '', status text not null default 'not_started' check(status in ('not_started','in_progress','completed','postponed','cancelled')),
 priority text not null default 'medium' check(priority in ('urgent','high','medium','low')),
 category text, starts_at timestamptz, ends_at timestamptz, deadline timestamptz, duration_minutes integer,
 recurrence text, reminder_at timestamptz, notes text, completed_at timestamptz, created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create index if not exists tasks_user_deadline on public.tasks(user_id,deadline);
create table if not exists public.habits (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, icon text default 'check', habit_type text not null default 'boolean' check(habit_type in ('boolean','numeric','duration')),
 target numeric, unit text, frequency jsonb not null default '{"type":"daily"}'::jsonb, start_date date not null default current_date,
 reminder_at time, is_paused boolean not null default false, created_at timestamptz not null default now()
);
create table if not exists public.habit_logs (
 id uuid primary key default gen_random_uuid(), habit_id uuid not null references public.habits(id) on delete cascade,
 user_id uuid not null references public.users(id) on delete cascade, log_date date not null default current_date,
 value numeric not null default 1, note text, created_at timestamptz not null default now(), unique(habit_id,log_date)
);
create table if not exists public.debts (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 direction text not null check(direction in ('lent','borrowed')), person text not null, original_amount numeric(18,2) not null check(original_amount>0),
 currency text not null default 'UZS', remaining_amount numeric(18,2) not null check(remaining_amount>=0),
 description text default '', lent_or_borrowed_on date not null default current_date, due_date date, status text not null default 'open' check(status in ('open','settled','cancelled')), created_at timestamptz not null default now()
);
create table if not exists public.debt_repayments (
 id uuid primary key default gen_random_uuid(), debt_id uuid not null references public.debts(id) on delete cascade,
 user_id uuid not null references public.users(id) on delete cascade, amount numeric(18,2) not null check(amount>0),
 paid_on date not null default current_date, note text, created_at timestamptz not null default now()
);
create table if not exists public.food_entries (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 meal_type text not null default 'snack', food_name text not null, quantity numeric, unit text, calories_kcal numeric,
 energy_kj numeric, protein_g numeric, carbs_g numeric, fat_g numeric, fiber_g numeric,
 confidence text not null default 'estimated' check(confidence in ('verified','provisional','estimated')),
 source text, eaten_at timestamptz not null default now(), notes text, created_at timestamptz not null default now()
);
create table if not exists public.water_entries (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 amount_ml integer not null check(amount_ml>0), consumed_at timestamptz not null default now(), source text default 'manual'
);
create table if not exists public.prayer_logs (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 prayer text not null check(prayer in ('fajr','dhuhr','asr','maghrib','isha')), prayer_date date not null,
 status text not null check(status in ('completed','missed','qaza_completed')), performed_at timestamptz,
 original_prayer_date date, note text, created_at timestamptz not null default now()
);
create table if not exists public.prayer_settings (
 user_id uuid primary key references public.users(id) on delete cascade, city text not null default 'Tashkent',
 source text not null default 'islomapi.uz', method text, school text, notify_offsets jsonb not null default '{}'::jsonb
);
create table if not exists public.prayer_times_cache (
 id uuid primary key default gen_random_uuid(), city text not null, prayer_date date not null,
 fajr time, dhuhr time, asr time, maghrib time, isha time, source text not null, fetched_at timestamptz not null default now(), unique(city,prayer_date)
);
create table if not exists public.quran_progress (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 activity text not null check(activity in ('reading','memorization','revision')), surah_number integer not null check(surah_number between 1 and 114),
 start_ayah integer not null, end_ayah integer not null, activity_date date not null default current_date,
 repetitions integer not null default 1, notes text, created_at timestamptz not null default now()
);
create table if not exists public.study_sessions (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 subject text not null, activity text default 'study', duration_minutes integer, questions_count integer, words_count integer,
 started_at timestamptz, ended_at timestamptz, study_date date not null default current_date, notes text, created_at timestamptz not null default now()
);
create table if not exists public.activity_entries (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 activity_type text not null, steps integer, distance_km numeric, duration_minutes integer, quantity numeric, unit text,
 activity_at timestamptz not null default now(), notes text, created_at timestamptz not null default now()
);
create table if not exists public.sleep_entries (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 slept_at timestamptz not null, woke_at timestamptz not null, duration_minutes integer, quality text, notes text
);
create table if not exists public.goals (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, category text not null default 'personal', description text default '', target_value numeric,
 current_value numeric not null default 0, unit text, due_date date, status text not null default 'active' check(status in ('active','completed','paused','cancelled')),
 created_at timestamptz not null default now()
);
create table if not exists public.projects (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, description text default '', status text not null default 'planning', start_date date, due_date date, created_at timestamptz not null default now()
);
create table if not exists public.events (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, description text default '', starts_at timestamptz not null, ends_at timestamptz, location text, reminder_at timestamptz, created_at timestamptz not null default now()
);
create table if not exists public.content_items (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, platform text, status text not null default 'idea', publish_at timestamptz, deadline timestamptz, notes text, created_at timestamptz not null default now()
);
create table if not exists public.budgets (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 category text not null, amount numeric(18,2) not null check(amount>0), period text not null default 'monthly', starts_on date not null default current_date, ends_on date
);
create table if not exists public.savings_goals (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, target_amount numeric(18,2) not null, saved_amount numeric(18,2) not null default 0, target_date date
);
create table if not exists public.flashcard_decks (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade, title text not null, subject text, created_at timestamptz not null default now()
);
create table if not exists public.flashcards (
 id uuid primary key default gen_random_uuid(), deck_id uuid not null references public.flashcard_decks(id) on delete cascade,
 front text not null, back text not null, ease numeric not null default 2.5, interval_days integer not null default 0, due_at timestamptz default now(), status text not null default 'new'
);
create table if not exists public.quizzes (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade, title text not null, subject text, created_at timestamptz not null default now()
);
create table if not exists public.quiz_questions (
 id uuid primary key default gen_random_uuid(), quiz_id uuid not null references public.quizzes(id) on delete cascade,
 question text not null, options jsonb not null, correct_index integer not null, explanation text
);
create table if not exists public.quiz_attempts (
 id uuid primary key default gen_random_uuid(), quiz_id uuid not null references public.quizzes(id) on delete cascade,
 user_id uuid not null references public.users(id) on delete cascade, answers jsonb not null, score numeric, completed_at timestamptz not null default now()
);
create table if not exists public.scheduled_notifications (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 kind text not null, dedupe_key text not null, fire_at timestamptz not null, payload jsonb not null default '{}'::jsonb,
 status text not null default 'pending' check(status in ('pending','sent','cancelled','failed')), attempts integer not null default 0,
 last_error text, sent_at timestamptz, created_at timestamptz not null default now(), unique(user_id,dedupe_key)
);
create table if not exists public.notification_preferences (
 user_id uuid primary key references public.users(id) on delete cascade, enabled boolean not null default true,
 quiet_start time, quiet_end time, preferences jsonb not null default '{}'::jsonb
);
create table if not exists public.daily_reviews (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 review_date date not null default current_date, mood text, wins text, improvements text, notes text, unique(user_id,review_date)
);
create table if not exists public.time_entries (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 title text not null, category text, started_at timestamptz, ended_at timestamptz, duration_minutes integer, is_tracked boolean not null default true, notes text
);

-- RLS: browser clients cannot directly read/write personal data. Edge Functions validate Telegram initData
-- and perform owner-scoped operations using the service role. Do not expose service role keys in Vite.
do $$ declare t text; begin
 foreach t in array array['user_settings','tasks','habits','habit_logs','debts','debt_repayments','food_entries','water_entries','prayer_logs','prayer_settings','prayer_times_cache','quran_progress','study_sessions','activity_entries','sleep_entries','goals','projects','events','content_items','budgets','savings_goals','flashcard_decks','flashcards','quizzes','quiz_questions','quiz_attempts','scheduled_notifications','notification_preferences','daily_reviews','time_entries'] loop
  execute format('alter table public.%I enable row level security',t);
  execute format('revoke all on public.%I from anon, authenticated',t);
 end loop;
end $$;
