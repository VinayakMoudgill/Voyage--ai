/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'DM Sans', 'system-ui', 'sans-serif'],
      },
      colors: {
        primary: '#1E293B',
        secondary: '#14532D',
        accent: '#C2410C',
        surface: '#F8F6F2',
        'surface-dark': '#0F172A',
        card: '#FFFFFF',
        'card-dark': '#1E293B',
        border: '#E5E7EB',
        'border-dark': '#334155',
      },
      boxShadow: {
        sm: '0 1px 2px 0 rgb(0 0 0 / 0.05)',
      },
    },
  },
  plugins: [],
}
