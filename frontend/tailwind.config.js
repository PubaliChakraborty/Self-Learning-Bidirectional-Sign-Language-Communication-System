/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: '#1a2332',
          dark: '#0f1923',
        },
        gold: {
          DEFAULT: '#b8982a',
          light: '#d4af37',
        },
      },
    },
  },
  plugins: [],
};



