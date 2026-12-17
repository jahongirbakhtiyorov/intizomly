# Free vs Premium (proposal — confirm with master prompt)
| Area | Free | Premium |
|---|---|---|
| NLU | Rule/lexicon engine for finance, food, water, prayer, study, activity, sleep, habits, tasks; corrections; undo; mixed messages | LLM fallback for complex/ambiguous language, voice messages, richer conversation, advice/recommendations |
| Finance, Nutrition, Prayer, Study, Activity, Sleep | Full logging, dashboards, history, editing | Extended analytics/exports (TBD) |
| Sync & devices | All devices, realtime | Same |
| Reminders | Core (prayer, daily) | Advanced scheduling (TBD) |
| Nutrition | Informational values, no targets | Same; no restrictive targets in any tier |
Limits (e.g. history depth, number of custom items) will be set only after you confirm; none are hard-coded.
Entitlement checks live in one `entitlements` service so gates are changed in a single place.

## Approved model
- Core app (everything above in the Free column) is free.
- **Premium AI is a separate, optional subscription**; nothing in the core modules is locked behind it.
- Open: payment provider/method for Uzbekistan and Telegram, pricing (not decided; nothing hard-coded).

## UPDATE (personal-use decision)
You said no subscription is needed (app is for you only). So: **owner mode** - every feature, including AI, is enabled for IDs in
`ALLOWED_TELEGRAM_IDS`. The entitlement service and AI provider abstraction stay in the design so a paid plan could be added later,
but no payment screens or payment integration are built now, and nothing pretends a payment happened.
