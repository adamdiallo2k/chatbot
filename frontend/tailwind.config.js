/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        actual: {
          primary: '#E10600',
          secondary: '#FFFFFF',
          accent: '#FFC300',
          background: '#F9FAFB',
          'text-primary': '#1F2937',
          'text-secondary': '#6B7280',
        }
      }
    },
  },
  plugins: [],
}
