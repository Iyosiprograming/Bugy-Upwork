/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        sand: {
          50: "#FAF8F4",
          100: "#F3F0EA",
          200: "#E6E1D7",
          300: "#D5CEC0",
        },
        forest: {
          600: "#355242",
          700: "#283E32",
          800: "#1E3026",
          900: "#15221B",
        },
        terracotta: {
          500: "#B85C3E",
          600: "#9E4B30",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
