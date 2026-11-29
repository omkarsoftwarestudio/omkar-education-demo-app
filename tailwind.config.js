module.exports = {
  content: [
    "./omkar_edu_portal/www/**/*.html",
    "./omkar_edu_portal/templates/**/*.html",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#14284B",
          dark: "#0B1B33",
          light: "#27456F",
          soft: "#EAF0F8",
        },
        orange: {
          DEFAULT: "#F97316",
          light: "#FF9A1F",
          dark: "#D9560B",
          soft: "#FFF1E6",
        },
        muted: "#C9D3E3",
        slate: "#5A6A82",
        surface: "#FFFFFF",
      },
      fontFamily: {
        display: ['"Plus Jakarta Sans"', "Inter", "system-ui", "sans-serif"],
        body: ["Inter", "system-ui", "-apple-system", "BlinkMacSystemFont", '"Segoe UI"', "sans-serif"],
      },
      borderRadius: {
        "2xl": "1rem",
        "3xl": "1.5rem",
      },
      boxShadow: {
        card: "0 14px 40px rgba(11, 27, 51, 0.10)",
        lift: "0 22px 55px rgba(11, 27, 51, 0.16)",
        glow: "0 12px 30px rgba(249, 115, 22, 0.28)",
      },
      maxWidth: {
        content: "1200px",
      },
    },
  },
  plugins: [],
};
