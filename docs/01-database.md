# PostgreSQL schema (SQLAlchemy 2.0 async, Alembic migrations)
Conventions: UUID PKs, `created_at/updated_at` (timestamptz UTC), `deleted_at` soft-delete on user data,
`version` int for optimistic concurrency, every user table has `user_id` + index `(user_id, date)`.
Money: `NUMERIC(18,2)` + `currency` (ISO code, default UZS).

## Identity & settings
- `users` (id, telegram_id UNIQUE, username, first_name, language [uz_latn|uz_cyrl|en], timezone, onboarding_done)
- `user_settings` (user_id, default_currency, default_cup_ml, week_start, notification prefs, theme, nlu_auto_save)
- `entitlements` (user_id, plan [free|premium], source, valid_until) ; `payments` (provider, status, ...)
- `sessions` (user_id, device_label, last_seen) — informational, for multi-device

## Finance
- `accounts` (name, type [cash|card|bank|wallet], currency, opening_balance)
- `categories` (user_id nullable for system, kind [income|expense], key, icon)
- `transactions` (account_id, kind [income|expense|transfer], amount, currency, category_id, description,
   occurred_at, payment_type, transfer_group_id, source [manual|nlu], nlu_message_id)
   — transfers are excluded from income/expense stats by `kind`
- `budgets` (category_id, period, amount)
- Debts ledger (see below) — NOT part of `transactions`

## Nutrition
- `food_items` (id, source [uzbek_curated|fdc|user], name_uz, name_en, aliases[], per_100g {kcal,protein,carb,fat,fiber},
   default_portion_g, verified bool)
- `food_entries` (meal_type [breakfast|lunch|dinner|snack|unspecified], eaten_at, food_item_id NULL, label,
   quantity, unit, grams, **quantity_kind [measured|estimated|unknown]**, nutrients_snapshot JSONB, nlu_message_id)
- `water_logs` (amount_ml, quantity_kind, logged_at)

## Prayer (two separate facts, never merged)
- `prayer_records` (user_id, prayer [fajr|dhuhr|asr|maghrib|isha], prayer_date, status [completed|qaza|not_recorded],
   completed_at) UNIQUE(user_id, prayer, prayer_date)  — the original day's status
- `qaza_performances` (user_id, prayer, original_date, performed_date, performed_at) — performing a missed prayer later
- `quran_logs` (kind [reading|memorization], pages/ayahs/surah, logged_date) — fields TBD from master prompt

## Study / health
- `study_subjects`, `study_sessions` (subject_id, activity_type, duration_min NULLable, questions_done NULLable,
   words_learned NULLable, session_date, note) — duration is NULL when not stated, never guessed
- `exercise_logs` (activity_type, steps, distance_m, duration_min, calories_est NULLable, is_estimate, log_date)
- `sleep_logs` (sleep_date = wake date, bedtime_at, wake_at, duration_min, source)

## Planner (fields finalized after master prompt)
`tasks`, `habits`, `habit_logs`, `events`, `goals`, `notes`

## Cross-cutting
- `nlu_messages` (user_id, channel, tg_update_id UNIQUE, raw_text, normalized_text, language_detected,
   result JSONB, status [saved|clarify|rejected|chat|partial], created_at)
- `nlu_records` (nlu_message_id, entity_type, entity_id, status [ok|failed], error) — one row per extracted record
- `audit_log` (user_id, entity_type, entity_id, op [create|update|delete|undo], before JSONB, after JSONB, actor [bot|app|system])
- `undo_tokens` (user_id, audit_id, expires_at, used_at)
- `change_outbox` (id, user_id, module, entity, entity_id, op, version, created_at, published_at) — feeds realtime
- `reminders` / `notification_prefs` (schedule rules; finalized with master prompt)

## Debts ledger (approved)
- `debts` (id, user_id, direction [lent|borrowed], counterparty_name, principal NUMERIC(18,2), currency, debt_date,
   due_date NULL, description, account_id NULL, status [open|partial|settled|cancelled], source [manual|nlu])
   - lent = receivable (someone owes me); borrowed = liability (I owe someone)
- `debt_repayments` (id, debt_id, amount, currency, paid_on, note, account_id NULL, source)
   - CHECK amount > 0; service rejects repayments exceeding outstanding; partial repayments allowed
- `outstanding = principal - SUM(repayments)` computed by service/view (never stored independently, so it cannot drift);
  status derived from it.
- Never counted in income/expense stats or budgets. Reports show "Receivables" and "Liabilities" separately.
- Cash effect: if `account_id` is set, the debt/repayment moves that account's balance (money out when lending,
  in when borrowed or repaid) via `account_movements` view = opening + income - expense +/- transfers +/- debt cash flows.
  This keeps balances correct without distorting income/expense.
- NLU: "do'stimga 100 ming qarz berdim" -> debt(lent); "Ali qarzini 50 ming qaytardi" -> repayment on the matching open
  debt (ask which one if several match); "Aliga 30 ming qarzimni qaytardim" -> repayment on a borrowed debt.

## Settings additions
`user_settings.default_cup_ml` default 250 (user-editable); NLU water: "bir stakan" = 1 x cup, "ikki stakan" = 2 x cup,
"500 ml" = explicit. Entries from cups store `quantity_kind=estimated` plus the cup size used.
`users.timezone` default `Asia/Tashkent`; `default_currency` default `UZS`; `language` in {uz_latn, uz_cyrl, en}.

## Nutrition additions
`food_items.verification` [verified|provisional]; Uzbek-DB rows default `provisional` until reviewed. Fields per 100 g:
kcal, kJ (= kcal x 4.184, computed), protein, carbs, fat, fiber. UI labels every value "approx."; measured grams are shown
as "measured", portions as "estimated". User edits of portion/quantity recompute the snapshot and write an audit row.
`food_items.source_ref` stores the USDA FDC id or the Uzbek-DB reference.
