tailwind.config = {
  darkMode: "class",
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
      },
      borderRadius: {
        card: "20px",
        pill: "40px",
      },
    },
  },
};
