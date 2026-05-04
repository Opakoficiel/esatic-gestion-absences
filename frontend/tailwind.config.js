/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: { DEFAULT: '#007bbd', light: '#1a9fd4', dark: '#005f91', pale: '#e8f4fb' },
        secondary: { DEFAULT: '#58595b', light: '#7a7b7d', dark: '#3a3b3d' },
      },
      fontFamily: {
        sans:    ['DM Sans', 'system-ui', 'sans-serif'],
        display: ['Syne', 'sans-serif'],
      },
      boxShadow: {
        'blue-sm': '0 1px 3px rgba(0,123,189,.08)',
        'blue':    '0 4px 20px rgba(0,123,189,.15)',
        'blue-lg': '0 20px 60px rgba(0,123,189,.2)',
        'card':    '0 4px 20px rgba(0,123,189,.12), 0 2px 8px rgba(0,0,0,.06)',
      },
      borderRadius: {
        'xl': '14px', '2xl': '22px', '3xl': '30px',
      },
      animation: {
        'fade-up':    'fadeUp .45s cubic-bezier(.16,1,.3,1) both',
        'fade-in':    'fadeIn .3s ease both',
        'scale-in':   'scaleIn .35s cubic-bezier(.16,1,.3,1) both',
        'slide-right':'slideRight .4s cubic-bezier(.16,1,.3,1) both',
        'float':      'float 4s ease-in-out infinite',
        'spin-slow':  'spin 8s linear infinite',
        'shimmer':    'shimmer 1.6s ease-in-out infinite',
        'pulse-dot':  'pulseDot 1.4s ease-in-out infinite',
        'count-up':   'countUp .6s cubic-bezier(.16,1,.3,1) both',
      },
      keyframes: {
        fadeUp:     { from: { opacity:0, transform:'translateY(20px)' }, to: { opacity:1, transform:'translateY(0)' } },
        fadeIn:     { from: { opacity:0 }, to: { opacity:1 } },
        scaleIn:    { from: { opacity:0, transform:'scale(.92)' }, to: { opacity:1, transform:'scale(1)' } },
        slideRight: { from: { opacity:0, transform:'translateX(-20px)' }, to: { opacity:1, transform:'translateX(0)' } },
        float:      { '0%,100%': { transform:'translateY(0)' }, '50%': { transform:'translateY(-8px)' } },
        shimmer:    { '0%': { backgroundPosition:'-200% 0' }, '100%': { backgroundPosition:'200% 0' } },
        pulseDot:   { '0%,100%': { transform:'scale(1)', opacity:.6 }, '50%': { transform:'scale(1.4)', opacity:1 } },
        countUp:    { from: { opacity:0, transform:'translateY(10px) scale(.9)' }, to: { opacity:1, transform:'translateY(0) scale(1)' } },
      },
    },
  },
  plugins: [],
}
