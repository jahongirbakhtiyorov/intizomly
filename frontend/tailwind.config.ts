import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paper: "var(--paper)", surface: "var(--surface)", "surface-2": "var(--surface-2)", ink: "var(--ink)",
        muted: "var(--ink-muted)", navy: "var(--navy)", accent: "var(--accent)", "accent-soft": "var(--accent-soft)",
        success: "var(--success)", warning: "var(--warning)", danger: "var(--danger)", line: "var(--line)",
      },
      borderRadius: { md: "12px", lg: "18px", xl: "22px", "2xl": "26px" },
      boxShadow: { card: "var(--shadow-card)" },
      fontFamily: { sans: ["Inter", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"] },
    },
  },
} satisfies Config;
