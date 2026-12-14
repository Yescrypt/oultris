/** @type {import('tailwindcss').Config} */
export default {
  // Qaysi fayllarni scan qilish
  content: [
    './index.html',
    './src/**/*.{js,jsx}',
  ],

  theme: {
    extend: {

      // ================================
      // YESCRYPT RANGLAR PALITASI
      // ================================
      colors: {
        primary: {
          DEFAULT: '#254F22',   // Asosiy yashil
          dark:    '#1a3a18',   // To'q yashil (hover)
          light:   '#3a7335',   // Ochiq yashil
        },
        accent: {
          red:    '#A03A13',    // To'q qizil
          orange: '#F5824A',    // To'q sariq-to'q
        },
        cream:  '#EDE4C2',      // Asosiy matn rangi / background
        dark:   '#0d1117',      // Karta fonlari
        darker: '#080c10',      // Sahifa fonlari
      },

      // ================================
      // FONTLAR
      // ================================
      fontFamily: {
        // Terminal / kod uslubi — logolar, sarlavhalar, tugmalar
        mono: ['JetBrains Mono', 'Fira Code', 'Courier New', 'monospace'],
        // Oddiy matn uchun
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },

      // ================================
      // ANIMATSIYALAR
      // ================================
      animation: {
        'fade-in':      'fadeIn 0.4s ease-out',
        'slide-up':     'slideUp 0.4s ease-out',
        'slide-down':   'slideDown 0.3s ease-out',
        'cursor-blink': 'blink 1s step-end infinite',
        'pulse-slow':   'pulse 3s ease-in-out infinite',
        'scan-line':    'scanLine 4s linear infinite',
        'shimmer':      'shimmer 1.5s infinite',
      },
      keyframes: {
        fadeIn: {
          '0%':   { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%':   { opacity: '0', transform: 'translateY(24px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideDown: {
          '0%':   { opacity: '0', transform: 'translateY(-12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        blink: {
          '0%, 100%': { opacity: '1' },
          '50%':      { opacity: '0' },
        },
        scanLine: {
          '0%':   { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(400%)' },
        },
        shimmer: {
          '0%':   { backgroundPosition: '200% 0' },
          '100%': { backgroundPosition: '-200% 0' },
        },
      },

      // ================================
      // QO'SHIMCHA O'LCHAMLAR
      // ================================
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '128': '32rem',
      },
    },
  },

  plugins: [],
}