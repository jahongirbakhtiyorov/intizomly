# Natural Language Input Engine (spec section 30)
## Pipeline (`backend/app/nlu/`)
1. **normalize**: lowercase, unify apostrophes (`'`,`ʻ`,`‘`,`’`,`` ` ``→`ʼ`), Uzbek Cyrillic → Latin transliteration,
   common misspelling map, number words/expressions (`35 ming`, `1,5 million`, `2 mln`, `ikki stakan`) → numbers.
2. **segment**: split mixed messages into clauses (commas, "keyin", "va", "ham") → N candidate records (30.12).
3. **classify** each clause → intent (30.1 list) using lexicon + patterns (free tier). Premium: LLM fallback returning JSON
   validated against the same pydantic schema.
4. **extract slots**: activity, amount/quantity+unit, date, time, category, context, per-field confidence.
5. **resolve**: dates relative to user tz ("bugun", "kecha"); coreference to last records (30.14) from short-term
   context in Redis (never overrides an explicit new date).
6. **validate**: per-record rules (amount > 0, known prayer name, plausible duration). Each record independent.
7. **policy**: confidence ≥ 0.85 and low-risk → save + Undo; 0.5–0.85 or missing critical field → ONE short question;
   < 0.5 → treat as chat/ask; destructive edits → confirm; ambiguous match for corrections → ask which.
8. **execute** via `services/*` (same code the API uses) → audit + outbox → realtime → short localized reply.
Internal JSON per record: `{intent, module, slots, date, time, category, confidence, quantity_kind, needs}`.

## Rules baked in from the spec
- Qaza: "kecha bomdod qazo bo'ldi" → `prayer_records(yesterday, fajr, qaza)`;
  "bugun kechagi bomdodni qazo qilib o'qidim" → `qaza_performances(original=yesterday, performed=today)` only;
  never touches today's fajr.
- Unknown portion → ask or label estimate; never exact values from vague text; duration never invented.
- Transfers between own accounts are not income/expense. Lending money → `debts`.
- Partial failure: other records saved, failed one reported.
- Free tier covers finance, food, water, prayer, study, activity, sleep, corrections/undo via rules.

## Testing
Table-driven golden tests in `backend/tests/nlu/` (every example in section 30, in uz-Latn, uz-Cyrl, en, typos, mixed),
plus a metric report (intent accuracy, slot F1) tracked per phase.
