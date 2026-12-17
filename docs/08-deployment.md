# Deployment (Supabase + Vercel)

Railway is not used. Production consists of the React/Vite frontend on Vercel, Supabase PostgreSQL, and Supabase Edge Functions (`api`, `telegram-webhook`).

Secrets are stored in Supabase Edge Function secrets. Frontend receives only the Supabase project URL and publishable/anon key. Telegram `initData` is validated on every API request, and `OWNER_TELEGRAM_ID` restricts access to one account.

See `docs/09-deploy-supabase-vercel.md` for exact setup and verification steps.
