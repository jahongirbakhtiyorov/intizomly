# INTIZOMLY — Supabase + Vercel + Telegram

This repository is a personal, Telegram-authenticated life-management app. It includes a responsive React Mini App, Supabase Edge Functions, database migrations, a Telegram webhook, a rule-based free Uzbek natural-language parser, prayer-time fetching, and a scheduled reminder worker.

## Important deployment truth

This is an integration-ready build, not a live service until you create your own Supabase project, add your Telegram bot token/owner ID, deploy the Edge Functions, set the webhook, and configure a scheduled invocation for the reminder worker. I cannot log in to your Supabase account or connect your private project from this chat. Never share your service-role key or bot token here.

## 1. Supabase setup

1. Create a Supabase project.
2. In SQL Editor run, in order:
   - `supabase/migrations/0001_initial_schema.sql`
   - `supabase/migrations/0002_full_life_os.sql`
   - `supabase/migrations/0003_universal_records_and_reminders.sql`
3. Install Supabase CLI and link this folder: `supabase link --project-ref YOUR_PROJECT_REF`.
4. Set secrets (replace values locally; do not commit them):

```bash
supabase secrets set BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN" OWNER_TELEGRAM_ID="YOUR_NUMERIC_TELEGRAM_ID" TELEGRAM_WEBHOOK_SECRET="A_LONG_RANDOM_SECRET" MINI_APP_URL="https://YOUR-VERCEL-DOMAIN.vercel.app" INIT_DATA_MAX_AGE_SECONDS="86400" REMINDER_WORKER_SECRET="ANOTHER_LONG_RANDOM_SECRET"
```

5. Deploy functions:

```bash
supabase functions deploy api --no-verify-jwt
supabase functions deploy telegram-webhook --no-verify-jwt
supabase functions deploy reminder-worker --no-verify-jwt
```

The Edge Functions verify Telegram Mini App `initData` themselves. The service-role key stays only in Supabase secrets.

## 2. Telegram webhook

Set the webhook once (replace all placeholders). Telegram will send updates to the Supabase Edge Function:

```bash
curl -X POST "https://api.telegram.org/botYOUR_BOT_TOKEN/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://YOUR_PROJECT_REF.supabase.co/functions/v1/telegram-webhook","secret_token":"YOUR_TELEGRAM_WEBHOOK_SECRET","allowed_updates":["message"]}'
```

In BotFather, configure the Mini App URL / menu button to your deployed Vercel URL. Open the Mini App from the bot so Telegram provides signed `initData`.

## 3. Vercel setup

Import the repository into Vercel. Set Root Directory to `frontend`, Build Command `npm run build`, Output Directory `dist`. Add these environment variables:

```env
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_OR_PUBLISHABLE_KEY
```

Do not add `SUPABASE_SERVICE_ROLE_KEY` to Vercel frontend variables. Redeploy after setting environment variables.

## 4. Prayer times

The prayer-time Edge endpoint calls `https://islomapi.uz/api/present/day?region=Toshkent`. The API documentation/source notes that its calendar data is taken from islom.uz; this is a third-party wrapper, not an official islom.uz API contract. Display the source attribution and verify regional times against the local mosque / Muslim Board calendar before relying on them for worship. The endpoint currently supports the configured region via `city` query parameter.

## 5. Reminders

The Telegram bot accepts messages such as `Ertaga soat 8:00 da biologiya darsimni eslat`. It stores a reminder job. To deliver reminders, schedule the `reminder-worker` Edge Function every minute using Supabase Cron / pg_cron + pg_net, sending header `x-worker-secret: YOUR_REMINDER_WORKER_SECRET`. The worker secret must be configured in Supabase secrets. Do not expose it in the frontend.

## 6. Supported quick messages

- `35 ming ovqatga ishlatdim` — expense
- `200 ming stipendiya oldim` — income
- `100 ming qarz berdim` — separate receivable / debt, not an expense
- `2 ta tuxum yedim` — food log, nutritional values remain provisional until a food database provides verified composition
- `Bir stakan suv ichdim` — water log (default cup 250 ml; user setting support is stored in `user_settings`)
- `Bomdodni o'qidim` — prayer log
- `Kecha bomdod qazo bo'ldi` — missed prayer log
- `Biologiyadan 2 soat shug'ullandim` — study log
- `8000 qadam yurdim` — activity log
- `Ertaga 8:00 da eslat` — reminder job

The free parser is deterministic and does not call an LLM. Ambiguous entries should be clarified rather than silently recorded. This first integration pass is focused on core personal logging; verify every workflow in your own Supabase project before relying on it.

## Local development

```bash
cd frontend
npm ci
npm run dev
```

For local browser preview outside Telegram, the app uses local storage. Cross-device cloud sync requires opening the Mini App from Telegram with valid `initData` and a configured Supabase project.
