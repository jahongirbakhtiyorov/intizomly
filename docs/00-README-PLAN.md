> **Deployment update (2026-12-17):** This older planning document contains historical Railway decisions. The active deployment target is now Supabase + Vercel only. Follow `08-deployment.md` and `09-deploy-supabase-vercel.md`; do not use the Railway steps below.

# INTIZOMLY — Implementation Plan (Phase 0, awaiting approval)

## 0. What I received vs. what the plan covers
- Received: **Section 30 (Universal Natural Language Input Engine)** and the **Cross-Platform Requirements**.
- NOT received: the rest of the "Ultimate Master Prompt" (modules other than those in section 30 — e.g. tasks,
  habits, Quran, goals, events, notes, subscriptions, admin, notifications details) and the **screenshots**.
- Consequence: modules in section 30 are fully planned; other modules named in 30.1 are planned at
  table/endpoint level only; the design system is **provisional** until screenshots arrive.
  Requirements are not silently dropped: see "Open questions" at the end.

## 1. Architecture
```
 Telegram clients (iOS / Android / Desktop)        Browser PWA (optional)
        |  chat                  |  WebApp (initData)         |
        v                        v                            v
  Telegram servers ──webhook──> [bot]                    [frontend: React/Vite]
                                  |                            | REST + WebSocket
                                  v                            v
                          ┌───────────── shared service layer ─────────────┐
                          │  backend/app/services  (one place for writes)  │
                          │  + nlu engine + audit/undo + entitlements       │
                          └───────┬──────────────────────┬─────────────────┘
                                  v                      v
                            PostgreSQL              Redis (pub/sub realtime,
                         (source of truth)          FSM state, rate limits, jobs)
                                                          ^
                                                     [worker] reminders, digests, rollups
```
Key decisions
1. **One backend codebase, three processes** (`api`, `bot`, `worker`) importing the same `services/`. The bot never
   writes SQL itself, so bot and Mini App cannot diverge.
2. **Postgres is the only source of truth.** No important data in localStorage (only UI prefs, cached query data).
3. **Realtime:** every committed write emits a change event (transactional outbox row → Redis pub/sub →
   WebSocket `/ws`). Client invalidates the affected TanStack Query keys. Fallback: SSE, then focus/interval refetch.
   This is what makes iPhone → Android → Windows sync work.
4. **Auth:** Mini App sends Telegram `initData`; API verifies HMAC with the bot token, checks `auth_date`
   freshness, issues a short-lived JWT. Bot identifies users by Telegram ID. Same `users` row for both.
5. **Idempotency:** Telegram `update_id` and client `client_op_id` are unique keys so retries never duplicate records.
6. **Time:** every user has an IANA timezone (default `Asia/Tashkent`); "today/kecha" and prayer-day / sleep
   overnight boundaries are resolved server-side in that zone. Timestamps stored UTC.
7. **Undo/audit:** every NLU-created or edited record gets an `audit_log` row and an expiring undo token.

## 2. Monorepo layout
See repo tree. `backend/app/{core,db,models,schemas,services,nlu,realtime,api/v1,bot,worker}`,
`frontend/src/{app,components/ui,features,hooks,i18n,lib,styles,pages}`.

## 3–5. Database, API, Bot: see `01-database.md`, `02-api.md`, `03-bot.md`
## 6–7. Mini App + design system: `04-miniapp-and-design.md`
## 8. NLU engine: `05-nlu-engine.md`
## 9. Free vs premium: `06-free-vs-premium.md`
## 10. Phases + checklist: `07-roadmap.md`

## Decisions log (approved by you)
1. Master prompt 1-29 + screenshots: you will supply; they are the primary requirements and override this plan where they differ.
2. Debts: separate ledger (see 01-database.md). Lent = receivable, borrowed = liability, never income/expense.
3. Nutrition: USDA FoodData Central + separate Uzbek DB, unverified values flagged PROVISIONAL, all values shown as estimates unless measured.
4. Hosting: Supabase + Vercel (see 08-deployment.md), environments separated.
5. Water: default cup 250 ml, user-configurable.
6. Defaults: UZS, Asia/Tashkent, uz-Latn / uz-Cyrl / en. Free core; Premium AI is a separate optional subscription.

## Still open
1. Master prompt sections 1-29 and screenshots (blocks Phases 8+ and the final design tokens).
2. Premium AI: LLM and speech-to-text provider; payment method for the subscription (e.g. Telegram Stars, Payme/Click) - not yet chosen.
3. Bot username / domain: your note "domain farqi yo'q, nik farqi yo'q" is unclear to me. If it means "no preference on domain/username", I will use the Vercel domain and decide the bot username at Phase 2.
4. Separate bot per environment (dev / staging / production) via BotFather - needed so testing never touches production users.
5. Security: a bot token was pasted into chat. It must be revoked (see 08-deployment.md) and never committed.
