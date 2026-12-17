import type { Config } from "tailwindcss"

const config: Config = {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        void: "#080F20",
        navy: "#080F20",
        background: "#10151D",
        surface: "#141C29",
        "elevated-surface": "#1C2738",
        "brand-teal": "#10BFA9",
        "brand-cyan": "#22D3EE",
        "brand-emerald": "#10BFA9",
        "brand-violet": "#8B7CF6",
        "brand-amber": "#F59E0B",
        "brand-sakura": "#F4A7B9",
        primary_text: "#F1F5F9",
        secondary_text: "#94A3B8",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["Sora", "Space Grotesk", "Inter", "system-ui", "sans-serif"],
        wordmark: ["Sora", "Space Grotesk", "Inter", "system-ui", "sans-serif"],
        jp: [
          '"Noto Serif JP"',
          '"Shippori Mincho"',
          '"Yu Mincho"',
          '"Hiragino Mincho ProN"',
          '"MS PMincho"',
          "serif",
        ],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      boxShadow: {
        "glow-emerald": "0 0 32px -10px rgba(16, 191, 169, 0.45)",
        "glow-teal": "0 0 32px -10px rgba(16, 191, 169, 0.42)",
        "glow-violet": "0 0 32px -10px rgba(139, 124, 246, 0.4)",
        "glow-amber": "0 0 32px -10px rgba(245, 158, 11, 0.4)",
        glass:
          "0 24px 64px -20px rgba(0, 0, 0, 0.65), inset 0 1px 0 0 rgba(255, 255, 255, 0.06)",
      },
      backgroundImage: {
        "grid-slate":
          "linear-gradient(to right, rgba(148,163,184,0.045) 1px, transparent 1px), linear-gradient(to bottom, rgba(148,163,184,0.045) 1px, transparent 1px)",
      },
    },
  },
  plugins: [],
}

export default config
