/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#f4f1ea",
        surface: "#faf8f4",
        surfaceElevated: "#eeeae0",
        surfaceBorder: "rgba(120, 110, 95, 0.14)",
        walnut: {
          900: '#1c1917',
          800: '#292524',
          700: '#44403c',
          600: '#57534e',
          500: '#78716c',
          400: '#a8a29e',
          300: '#d6d3d1',
          200: '#e7e5e4',
          100: '#f5f5f4',
          50: '#fafaf9',
        },
        sage: {
          900: '#1e382b',
          800: '#264a39',
          700: '#2d5a43',
          600: '#3b7457',
          500: '#4e9471',
          400: '#78b594',
          300: '#a8d4bc',
          200: '#d1ebe0',
          100: '#e6f4ed',
          50: '#f2f9f5',
        },
        primary: {
          500: '#2d5a43',
          600: '#264a39',
          700: '#1e382b',
        },
        accent: {
          amber: '#c27803',
          sage: '#2d5a43',
          terracotta: '#c2410c',
          plum: '#701a75',
        }
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', '"SF Pro Display"', '"SF Pro Text"', 'Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
