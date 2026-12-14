/**
 * Starting Tailwind theme for generated UI code.
 *
 * Tailwind v3: use this file as tailwind.config.js.
 * Tailwind v4: config lives in CSS. Copy the same values into an `@theme { ... }`
 *   block, e.g. `--color-brand-600: #2563eb; --font-sans: "Inter", ...;`
 *   (or load this file with `@config "./tailwind-theme.js";`).
 *
 * Replace the brand colours and fonts with the client's.
 * Contrast notes were checked with scripts/color_utils.py.
 */

/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{html,js,jsx,ts,tsx,vue,svelte}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Brand (blue). 600 on white = 5.17:1 → safe for text and buttons with white text.
        brand: {
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6', // 3.68:1 on white: large text / icons only
          600: '#2563eb', // primary action
          700: '#1d4ed8', // hover
          800: '#1e40af', // active
          900: '#1e3a8a',
          950: '#172554',
        },
        // Accent: the "10%" in 60-30-10. Use for highlights, not body text.
        accent: {
          400: '#fb923c',
          500: '#f97316',
          600: '#ea580c', // 3.56:1 on white: large text / UI only
          700: '#c2410c', // 5.18:1 on white: OK for text
        },
        // Neutrals: the "60%". 600+ is safe for body text on white.
        ink: {
          50: '#f8fafc',  // page background
          100: '#f1f5f9', // subtle surfaces
          200: '#e2e8f0', // borders
          300: '#cbd5e1',
          400: '#94a3b8', // placeholder / disabled (not for important text)
          500: '#64748b', // 4.76:1 on white: secondary text
          600: '#475569',
          700: '#334155',
          800: '#1e293b',
          900: '#0f172a', // primary text: 17.85:1 on white
          950: '#020617',
        },
        // Status colours, all ≥ 4.5:1 on white at 700
        success: { 50: '#f0fdf4', 600: '#16a34a', 700: '#15803d' },
        warning: { 50: '#fffbeb', 600: '#d97706', 700: '#b45309' },
        danger: { 50: '#fef2f2', 600: '#dc2626', 700: '#b91c1c' },
        info: { 50: '#eff6ff', 600: '#2563eb', 700: '#1d4ed8' },
      },

      fontFamily: {
        // See references/font-catalog.md for alternatives and pairings.
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        display: ['"Space Grotesk"', 'Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        serif: ['Fraunces', 'ui-serif', 'Georgia', 'serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },

      // Type scale (~1.25 ratio) with line height and tracking for each size
      fontSize: {
        xs: ['0.75rem', { lineHeight: '1rem' }],                                   // 12
        sm: ['0.875rem', { lineHeight: '1.25rem' }],                               // 14
        base: ['1rem', { lineHeight: '1.5rem' }],                                  // 16
        lg: ['1.125rem', { lineHeight: '1.75rem' }],                               // 18
        xl: ['1.25rem', { lineHeight: '1.75rem', letterSpacing: '-0.01em' }],      // 20
        '2xl': ['1.5rem', { lineHeight: '2rem', letterSpacing: '-0.015em' }],      // 24
        '3xl': ['1.875rem', { lineHeight: '2.25rem', letterSpacing: '-0.02em' }],  // 30
        '4xl': ['2.25rem', { lineHeight: '2.5rem', letterSpacing: '-0.02em' }],    // 36
        '5xl': ['3rem', { lineHeight: '1.1', letterSpacing: '-0.025em' }],         // 48
        '6xl': ['3.75rem', { lineHeight: '1.05', letterSpacing: '-0.03em' }],      // 60
        '7xl': ['4.5rem', { lineHeight: '1', letterSpacing: '-0.03em' }],          // 72
      },

      // Tailwind's default spacing already uses a 4 px grid. Add a few larger section gaps.
      spacing: {
        18: '4.5rem',  // 72
        22: '5.5rem',  // 88
        30: '7.5rem',  // 120
      },

      maxWidth: {
        prose: '65ch',     // comfortable reading measure
        content: '72rem',  // 1152 px page container
      },

      borderRadius: {
        sm: '0.25rem',
        DEFAULT: '0.5rem', // inputs, buttons
        lg: '0.75rem',     // cards
        xl: '1rem',        // modals, large cards
        '2xl': '1.5rem',
      },

      boxShadow: {
        xs: '0 1px 2px 0 rgb(15 23 42 / 0.05)',
        sm: '0 1px 3px 0 rgb(15 23 42 / 0.08), 0 1px 2px -1px rgb(15 23 42 / 0.08)',
        md: '0 4px 8px -2px rgb(15 23 42 / 0.08), 0 2px 4px -2px rgb(15 23 42 / 0.06)',
        lg: '0 12px 24px -6px rgb(15 23 42 / 0.12), 0 4px 8px -4px rgb(15 23 42 / 0.06)',
        focus: '0 0 0 3px rgb(37 99 235 / 0.45)', // brand-600 focus ring
      },

      transitionDuration: {
        fast: '150ms',
        DEFAULT: '200ms',
        slow: '300ms',
      },
      transitionTimingFunction: {
        DEFAULT: 'cubic-bezier(0.2, 0, 0, 1)', // ease-out
      },

      screens: {
        xs: '375px', // plus Tailwind defaults: sm 640, md 768, lg 1024, xl 1280, 2xl 1536
      },
    },
  },
  plugins: [
    // Optional: require('@tailwindcss/forms'), require('@tailwindcss/typography')
  ],
};

/*
 * Usage patterns
 *
 * Primary button:
 *   class="inline-flex items-center gap-2 rounded bg-brand-600 px-4 py-2 text-sm font-medium text-white
 *          shadow-xs transition hover:bg-brand-700 active:bg-brand-800
 *          focus-visible:outline-none focus-visible:shadow-focus disabled:opacity-50"
 *
 * Card:
 *   class="rounded-lg border border-ink-200 bg-white p-6 shadow-sm"
 *
 * Body text:
 *   class="max-w-prose text-base text-ink-700"
 *
 * Page:
 *   <body class="bg-ink-50 font-sans text-ink-900 antialiased">
 *   <main class="mx-auto max-w-content px-4 sm:px-6 lg:px-8">
 */
