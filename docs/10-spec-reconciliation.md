# Reconciliation: Master Prompt (1-29) + Section 30 + screenshots + earlier decisions
Priority when documents disagree: your latest explicit decision > master prompt > section 30 > my earlier plan.

## A. Conflicts and how I resolve them (please confirm)
| # | Conflict | Resolution |
|---|---|---|
| 1 | Prompt s14-15: AI is a paid subscription; you now said "no subscription, only for myself" | Keep the entitlement/AI-provider abstraction (so it can be sold later) but run in **owner mode**: all features on for allowed Telegram IDs, billing/payment UI **not built now**. No fake "paid" states. |
| 2 | Prompt s1: Uzbek Latin + English only; Section 30: also Uzbek Cyrillic | UI: uz-Latn default + en (as screenshots show UZB/ENG toggle). **Cyrillic is input-only** (NLU understands it); Cyrillic UI later if wanted. |
| 3 | Prompt s26 Admin panel (multi-user SaaS) vs personal use | Build last; start as a small owner-only admin (health, logs, notification delivery, feature flags). Multi-user admin items (subscriptions pricing, announcements) deferred. |
| 4 | (resolved: islom.uz data via islomapi.uz, see D) Prompt s6 "prayer times via real API, not hardcoded" | Aladhan API (configurable method/school) cached per city/day in DB, source + method shown in UI. I will compare its output with your screenshot (Tashkent, 15 Dec: 06:19 / 12:20 / 15:14 / 16:56 / 18:17) and islom.uz before choosing the default method. |
| 5 | Prompt s16: reminders must survive restarts, no duplicates | DB-backed scheduler (see C), not in-memory jobs. |
| 6 | Prompt s22 suggests Docker Compose; deployment target later changed to Supabase + Vercel | Supabase Edge Functions for backend and Vercel for frontend; no Railway deployment. |
| 7 | Prompt s11 "Never invent transactions or balances"; screenshot shows "124 untagged payments" | "Untagged" = real count of transactions without a category. Needs your answer in D.2. |
| 8 | Screenshot voice hint mentions ElevenLabs key | Voice is optional; speech-to-text provider abstraction, off until you provide a key. |

## B. What the screenshots tell me (reference, not to be copied blindly)
Today screen (3 shots): greeting + weekday/date + UZB|ENG toggle; blue gradient **deadline hero card** (days left, progress bar, focus-block line);
three stat tiles (streak, completion ring "0/5 planned", weekly points); **Today's plan** list with icon, title, time/duration,
circle checkbox or **-/+ counters** for numeric habits (Reading 0/5, Prayers 3/5); **Prayer times** card with city; **This week**
7-day completion circles; **This month** income/expense bars + "left for daily spending today" + untagged count; **Coming up** list
(content items); voice hint; fixed bottom nav (Today, Habits, centered round "+", Finance, Month). Finance amounts in the screenshots
are private; no values from them are used anywhere.
Quiz/flashcard shots (3): segmented **Quiz | Flashcards** switch; "Question n of N" with radio options, instant Correct/feedback +
explanation, Back / View results; results summary (score %, correct, incorrect, per-question review); flashcard "Card n of N",
tap to "View answer", Back / Next. -> Study Center quiz and flashcards follow this interaction model, with the spec's
Known/Difficult + spaced repetition added, in the INTIZOMLY palette.
Every number on these screens must come from real records; empty states are real empty states.

## C. Notification scheduler (spec s16)
`scheduled_notifications` (id, user_id, kind, dedupe_key UNIQUE, fire_at timestamptz, payload JSONB, status [pending|sent|cancelled|failed],
attempts, last_error, sent_at). Worker polls `WHERE status='pending' AND fire_at<=now() FOR UPDATE SKIP LOCKED`, sends via Bot API,
marks sent in the same transaction (no duplicates after restart). Rescheduling = update `fire_at`; cancel = status. Quiet hours and
per-kind prefs applied at enqueue and at send. All times computed in Asia/Tashkent, stored UTC. Prayer-time reminders are enqueued
daily from cached real prayer times.

## D. Decisions (answered)
1. Prayer times: **islom.uz data**. islom.uz has no official API; the free community API `islomapi.uz` republishes its data
   (endpoints /api/present/day, /api/daily, /api/monthly, region by name). Plan: fetch the month per city, cache in `prayer_times_cache`
   (source + date fetched shown in UI), refresh daily; if it is down, show cached data, and only as a clearly labeled fallback use Aladhan.
   Caveat: third-party service, uptime/accuracy not guaranteed; I will verify against your Tashkent values (06:19 / 12:20 / 15:14 / 16:56 / 18:17 on 15 Dec) when it is configured as a Supabase Edge Function.
2. Old app data: **not imported**, start clean.
3. Voice messages: **not now** (provider abstraction stays, off).
4. Dashboard widgets: hide/reorder only. Cities: the 10 named in the prompt first.

## E. Additional entities required by the master prompt (added to schema)
`task_categories`, `projects` (planning|in_progress|on_hold|completed), `milestones`, `events`, `tasks` (title, description, start/end, duration,
deadline, priority urgent|high|medium|low, category, status not_started|in_progress|completed|postponed|cancelled, reminders, recurrence RRULE, notes),
`habits` (type boolean|numeric|duration, icon, color, target, frequency, start_date, paused, reminder) + `habit_logs`, `flashcard_decks`,
`flashcards` (+ SM-2 style fields: ease, interval, due_at, status known|difficult), `quizzes`/`quiz_questions`/`quiz_attempts`,
`study_materials` (note|doc|link), `focus_sessions` (pomodoro/custom), `quran_progress` (reading, memorization: surah/ayah range, revision schedule),
`prayer_settings` (city, method, school, notify offsets), `prayer_times_cache` (city, date, times, source, method),
`goals` (type personal|academic|religious|financial|health|professional|creative), `content_items` (platform, status idea|planned|in_progress|editing|ready|published, publish date, deadline, files, notes),
`savings_goals`, `budgets`, `daily_reviews`, `weekly_reviews`, `time_entries` (tracked vs estimated flag), `life_balance` computed view,
`notifications`/`notification_preferences`/`scheduled_notifications`, `subscriptions` + `ai_usage` (present, owner-mode), `feature_flags`, `cities`.
Dashboard layout stored in `user_settings.dashboard_widgets` JSONB (order + hidden).

## F. Extra API groups
`/dashboard/today` (aggregates real data for all widgets), `/tasks`, `/events`, `/projects`, `/calendar?view=day|week|month|agenda`,
`/schedule/suggest` + `/schedule/apply` (conflict-free planner), `/habits` + logs + stats, `/study/*` + `/focus` + `/flashcards` + `/quizzes`,
`/quran/*`, `/prayer/times?city=`, `/goals`, `/content`, `/stats/{daily|weekly|monthly|balance}`, `/time-audit`, `/reviews/{daily|weekly}`,
`/settings/*`, `/onboarding`, `/export` + `DELETE /account` (privacy), `/admin/*` (owner role).
