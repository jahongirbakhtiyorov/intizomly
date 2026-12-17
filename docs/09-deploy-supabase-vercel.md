# Deploy INTIZOMLY with Supabase + Vercel (no Railway)

## 1. Create Supabase project
Create a project at https://supabase.com. In SQL Editor, run `supabase/migrations/0001_initial_schema.sql`.

## 2. Install Supabase CLI and link project
```bash
npm install -g supabase
supabase login
supabase link --project-ref YOUR_PROJECT_REF
```

## 3. Set Edge Function secrets
Use your own values locally; never commit them or paste them into chat. `OWNER_TELEGRAM_ID` is your numeric Telegram user ID. Generate a random webhook secret (1-256 chars, Telegram accepts letters, digits, `_`, `-`).
```bash
supabase secrets set BOT_TOKEN=YOUR_BOT_TOKEN OWNER_TELEGRAM_ID=YOUR_TELEGRAM_ID SUPABASE_SERVICE_ROLE_KEY=YOUR_SERVICE_ROLE_KEY TELEGRAM_WEBHOOK_SECRET=YOUR_RANDOM_SECRET MINI_APP_URL=https://YOUR_VERCEL_DOMAIN.vercel.app INIT_DATA_MAX_AGE_SECONDS=86400
```
`SUPABASE_URL` is supplied automatically to Edge Functions. Use the project service-role key only as a Supabase Function secret.

## 4. Deploy Edge Functions
```bash
supabase functions deploy api --no-verify-jwt
supabase functions deploy telegram-webhook --no-verify-jwt
```
Both functions implement their own Telegram/secret validation. Do not disable those checks.

## 5. Configure Telegram webhook
After deploying, set the webhook from a private terminal (replace placeholders):
```bash
curl -X POST "https://api.telegram.org/botYOUR_BOT_TOKEN/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://YOUR_PROJECT_REF.supabase.co/functions/v1/telegram-webhook","secret_token":"YOUR_RANDOM_SECRET","allowed_updates":["message"]}'
```
To set the Mini App menu button, run (use your Vercel URL):
```bash
curl -X POST "https://api.telegram.org/botYOUR_BOT_TOKEN/setChatMenuButton" \
  -H "Content-Type: application/json" \
  -d '{"menu_button":{"type":"web_app","text":"INTIZOMLY","web_app":{"url":"https://YOUR_VERCEL_DOMAIN.vercel.app"}}}'
```

## 6. Deploy frontend to Vercel
Import the repository in Vercel. Set **Root Directory** to `frontend`. Add these Environment Variables for Production (and Preview only if desired):
- `VITE_SUPABASE_URL` = `https://YOUR_PROJECT_REF.supabase.co`
- `VITE_SUPABASE_ANON_KEY` = Supabase publishable/anon key

Build command: `npm run build`; output directory: `dist`. Redeploy after setting variables.

## 7. Verify
- Open the Vercel URL inside your Telegram Mini App (not a normal browser session).
- Confirm the home screen loads and the owner-only `/me` request succeeds.
- Add an income and an expense in Finance; refresh and confirm both persist.
- Delete a test transaction and confirm it disappears from the active list.
- Send `35 ming ovqatga ishlatdim` to the bot; confirm it appears in Finance.
- Send a debt sentence and confirm it is not recorded as an expense.

## Notes / limitations
- This migration includes the currently implemented finance scope, not unfinished roadmap modules.
- The existing React UI is retained. The former FastAPI/aiogram backend is no longer part of deployment; its Python source is kept in `backend/legacy-reference` for reference only.
- The rule-based Telegram parser supports common Uzbek finance phrases but is not a full port of every Python parser edge case. Verify your phrases before relying on automatic logging.
- Supabase Free projects may pause after inactivity. Free-tier limits and provider policies can change.

## Universal records, Telegram input, prayer times and reminders

Run migration `0003_universal_records_and_reminders.sql` after the first two migrations. Deploy `api`, `telegram-webhook`, and `reminder-worker` Edge Functions. Configure `BOT_TOKEN`, `OWNER_TELEGRAM_ID`, `TELEGRAM_WEBHOOK_SECRET`, `MINI_APP_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `INIT_DATA_MAX_AGE_SECONDS`, and `REMINDER_WORKER_SECRET` as Supabase secrets.

The bot webhook parses Uzbek natural-language messages with a deterministic free parser and stores normalized records in `activity_records` plus module-specific tables. The reminder worker must be invoked on a one-minute schedule from Supabase Cron/pg_cron; see the root README. The prayer endpoint retrieves the selected region's daily timetable from the islomapi.uz wrapper, whose public API documentation says its data is sourced from islom.uz. It is not a documented official islom.uz API; show attribution and independently verify local prayer times.
