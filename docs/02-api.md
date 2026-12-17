# Active API (Supabase Edge Function)

The deployed base URL is `https://PROJECT_REF.supabase.co/functions/v1/api`. Every request must include `Authorization: tma <Telegram.WebApp.initData>` and `apikey: <Supabase publishable/anon key>`. The function validates Telegram initData and the configured owner Telegram ID before accessing the database.

| Method | Path | Purpose |
|---|---|---|
| GET | `/me` | Current owner profile |
| GET | `/finance/month?month=YYYY-MM` | Monthly totals and transactions |
| POST | `/finance/transactions` | Create income/expense |
| DELETE | `/finance/transactions/:id` | Soft-delete a transaction |

Request body for create: `{ "kind": "expense", "amount": "35000", "category": "food", "description": "ovqat" }`. Debts are not transactions and are not accepted by this API.

The previous FastAPI API description is retained in `legacy-python-reference` only; it is not deployed.
