# Telegram bot (aiogram 3)
- Webhook in prod (FastAPI route `/tg/webhook/{secret}`), long polling in dev. Same code path.
- Middlewares: `UserMiddleware` (get/create user, language, timezone) → `RateLimit` (Redis) → `Idempotency` (update_id) →
  `EntitlementMiddleware` (attaches plan).
- Handlers (thin): `/start` (language pick, onboarding, "Open app" WebApp button), `/app`, `/help`, `/undo`, `/language`,
  `text` catch-all → **NLU engine**, `voice` (premium → STT → NLU), callback queries (Undo, clarification choices,
  destructive confirmations), `web_app_data` unused (Mini App talks to API directly).
- No required slash commands for logging (spec 30.11). Menu button opens the Mini App.
- Reply composer builds the short localized messages from spec 30.15 (uz-Latn / uz-Cyrl / en) from `i18n` catalogs.
- Clarification state in Redis FSM (TTL 10 min): one short question, then resume parsing with the answer merged.
- Notifications (worker → bot API): prayer reminders, study/habit reminders, daily summary; per-user quiet hours.
