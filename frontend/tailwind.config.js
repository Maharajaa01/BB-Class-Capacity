/**
 * BB Academy Class Capacity design tokens.
 * Aligned with BB Helpdesk & BB HRMS: calm slate "ink" surfaces, one BB Blue primary (#2563EB),
 * and semantic colours reserved strictly for capacity status (ok / tight / over) and subtle accents.
 */
/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eff5ff',
          100: '#dbe8fe',
          200: '#bfd6fe',
          300: '#93bbfd',
          400: '#609afa',
          500: '#3b7bf6',
          600: '#2563eb',
          700: '#1d4ed8',
          800: '#1e40af',
          900: '#1e3a8a',
        },
        ink: {
          25: '#fcfcfd',
          50: '#f8fafc',
          100: '#f1f5f9',
          200: '#e2e8f0',
          300: '#cbd5e1',
          400: '#94a3b8',
          500: '#64748b',
          600: '#475569',
          700: '#334155',
          800: '#1e293b',
          900: '#0f172a',
        },
        status: {
          ok: '#047857',
          okbg: '#ecfdf5',
          okborder: '#a7f3d0',
          warn: '#b45309',
          warnbg: '#fffbeb',
          warnborder: '#fde68a',
          bad: '#be123c',
          badbg: '#fff1f2',
          badborder: '#fecdd3',
        },
      },
      fontFamily: {
        sans: ['InterVar', 'Inter', '-apple-system', 'system-ui', '"Segoe UI"', 'Roboto', 'sans-serif'],
      },
      fontSize: {
        '2xs': ['0.6875rem', { lineHeight: '1rem' }],
      },
      boxShadow: {
        card: '0 1px 2px rgba(15,23,42,.04), 0 1px 3px rgba(15,23,42,.04)',
        'card-hover': '0 8px 20px -6px rgba(15,23,42,.08), 0 2px 6px rgba(15,23,42,.04)',
        pop: '0 12px 32px -8px rgba(15,23,42,.18), 0 2px 6px rgba(15,23,42,.06)',
        ring: '0 0 0 4px rgba(37,99,235,.12)',
        fab: '0 8px 20px -6px rgba(37,99,235,.55)',
      },
      borderRadius: {
        xl: '0.75rem',
        '2xl': '1rem',
      },
      keyframes: {
        shimmer: { '100%': { transform: 'translateX(100%)' } },
        'fade-up': {
          from: { opacity: '0', transform: 'translateY(6px)' },
          to: { opacity: '1', transform: 'none' },
        },
        'scale-in': {
          from: { opacity: '0', transform: 'scale(.96)' },
          to: { opacity: '1', transform: 'none' },
        },
        'sheet-up': {
          from: { transform: 'translateY(100%)' },
          to: { transform: 'none' },
        },
      },
      animation: {
        shimmer: 'shimmer 1.4s infinite',
        'fade-up': 'fade-up .22s ease-out both',
        'scale-in': 'scale-in .16s ease-out both',
        'sheet-up': 'sheet-up .24s cubic-bezier(.2,.8,.2,1) both',
      },
    },
  },
  plugins: [],
}
