# Mini App architecture (one responsive app: iOS, Android, Windows)
- React 18 + TypeScript + Vite; Tailwind with CSS-variable tokens; React Router; TanStack Query (server state,
  invalidated by realtime events); Zustand only for UI state; react-i18next (uz-Latn, uz-Cyrl, en); zod for schemas;
  OpenAPI-generated typed client from FastAPI.
- Telegram WebApp SDK wrapper in `src/lib/telegram.ts`: `ready()`, `expand()`, theme params, back button,
  main button, haptics, safe-area/viewport events. Outside Telegram it falls back to a browser/PWA mode.
- Layout: `<640px` bottom tab bar + sheets; `640–1023px` bottom bar, two-column cards; `>=1024px` left sidebar +
  multi-column dashboard, keyboard shortcuts, hover/focus states. Touch targets >= 44px.
- iOS: `viewport-fit=cover`, `env(safe-area-inset-*)`, `100dvh`, no 100vh. Android: `interactive-widget=resizes-content`.
- Data: never persist business data locally; TanStack cache is disposable. Offline = read-only cached view + banner;
  queued writes are out of scope unless you request them.
- PWA: manifest + service worker (app-shell only) in Phase 9.
- Modules as feature folders: `features/{finance,nutrition,prayer,study,activity,sleep,planner,settings}`.
- Quick-input box on Home calls `/nlu/parse` then `/nlu/commit` (same engine as the bot).

# Design system (from master prompt s4 + Today screenshots)
Light: primary #536DFE, navy #14234B, background #F4F6FC, surface #FFFFFF, secondary bg #EDF1FF, text #172344,
secondary text #8791A7, success #22B573, warning #F5B942, danger #EF6262.
Dark (designed, not inverted): bg #0E1530, surface #172041, secondary #1F2A55, text #EAF0FF, muted #8F9BBF, primary #7A8FFF,
success #34C98A, warning #F5B942, danger #F27676.
Type: Inter (Latin Extended + Cyrillic cover Uzbek letters). 8px spacing grid. Radii 18/22/26 for cards, 12 for controls.
Soft shadows, Lucide icons, Framer Motion for sheet/timer/flip transitions, Recharts for charts, skeletons for loading,
toasts, confirmation dialogs. Few emoji (only where the screenshots use them for task/habit icons chosen by the user).
Bottom nav: Today, Habits, Add (emphasized round button), Finance, Month. Add opens a bottom sheet (task, habit, event,
expense, goal, note, focus session). Tokens: `frontend/src/styles/tokens.css`.
