/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./backend/templates/**/*.html",
    "./static/js/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#6366f1",
          dark: "#4f46e5",
          light: "#818cf8",
        },
        accent: {
          DEFAULT: "#3b82f6",
          bright: "#0ea5e9",
        },
        surface: {
          light: "#f8fafc",
          card: "#ffffff",
          dark: "#0f172a",
          "card-dark": "#1e293b",
        },
        content: {
          title: "#1e293b",
          body: "#475569",
          "title-dark": "#f1f5f9",
          "body-dark": "#cbd5e1",
        },
      },
      backgroundImage: {
        "gradient-primary": "linear-gradient(135deg, #6366f1, #3b82f6)",
        "gradient-primary-hover": "linear-gradient(135deg, #4f46e5, #0ea5e9)",
        "gradient-skeleton": "linear-gradient(90deg, #6366f1 0%, #3b82f6 50%, #6366f1 100%)",
      },
      borderRadius: {
        card: "20px",
        pill: "40px",
        tag: "20px",
      },
      boxShadow: {
        card: "0 4px 24px rgba(99, 102, 241, 0.15)",
        "card-hover": "0 8px 32px rgba(99, 102, 241, 0.35)",
        glow: "0 0 0 3px rgba(99, 102, 241, 0.25)",
      },
      animation: {
        shimmer: "shimmer 1.5s ease-in-out infinite",
        "fade-in": "fadeIn 0.3s ease-out",
      },
      keyframes: {
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};
