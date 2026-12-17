# Development checklist (reordered to the master prompt's 8 phases + Section 30)
Each milestone ends with: tests pass, deployed to a Supabase staging project with Vercel preview, you test on your phone, you approve.
- [x] **Phase 0** Plan, scaffold, docs
- [x] **Phase 1a** Deployable shell: bot /start + Mini App button, Telegram login check, Dockerfile (awaiting your deploy confirmation)
- [~] **Phase 1b Foundation** (DONE: Postgres + Alembic, users, auth per request, finance save via bot + Mini App, Finance page, tests; TODO: rest of list): Supabase Postgres + SQL migrations, users/settings, JWT sessions, owner mode, i18n (uz-Latn/en), design tokens + core components (Inter, Lucide, Framer Motion, Recharts), bottom nav + Add sheet, loading/error/empty states, realtime hub
- [ ] **Phase 2 Onboarding + bot shell**: 10-step onboarding, persistent bot keyboard (Open / Quick Add / Today / Progress / AI / Settings), webhook, menu button, commands
- [ ] **Phase 3 Planner core**: tasks, events, projects, recurrence, conflict-free scheduler, daily/weekly/monthly/agenda calendar, Today dashboard (real data), habits (boolean/numeric/duration, streaks, heatmap)
- [ ] **Phase 4 Smart Input (Section 30) on core modules**: finance + debts ledger, prayer + qaza, water, tasks/habits via messages; undo/corrections
- [ ] **Phase 5 Finance + Prayer times**: transactions, budgets, savings goals, charts; real prayer-time provider, city selection, notifications
- [ ] **Phase 6 Study + Quran**: subjects, timer, Pomodoro, flashcards (SRS), quizzes, materials, Quran tracker; nutrition/activity/sleep (Section 30)
- [ ] **Phase 7 Goals, content manager, statistics, time audit, daily/weekly reviews, life balance**
- [ ] **Phase 8 Reliable notifications**: persistent scheduler, morning/evening digests, quiet hours, dedupe
- [ ] **Phase 9 AI assistant (owner mode)**: provider abstraction, natural-language creation with confirmation, planning, insights, optional voice
- [ ] **Phase 10 Owner admin, security hardening (rate limits, validation, monitoring), backups verified, PWA**
- [ ] **Phase 11 Test & release**: unit/integration/API/bot/Mini App tests; Playwright viewport tests; manual passes on iPhone (Telegram iOS), Android, Windows. Not "done" until you confirm on devices.
Rule: nothing is marked complete unless it persists to the database and has been exercised end-to-end.
