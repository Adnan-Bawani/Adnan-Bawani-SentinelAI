/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        cyber: {
          bg: '#08090c',
          surface: '#0f1218',
          card: '#141822',
          elevated: '#1c2230',
          border: '#252e42',
          borderLight: '#323d57',
          cyan: '#00f0ff',
          green: '#00ff66',
          amber: '#ffb800',
          red: '#ff2a55',
          purple: '#a855f7',
          text: '#f1f5f9',
          muted: '#8e9bb0'
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'Courier New', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif']
      },
      boxShadow: {
        'neon-green': '0 0 20px rgba(0, 255, 102, 0.25)',
        'neon-cyan': '0 0 20px rgba(0, 240, 255, 0.25)',
        'neon-red': '0 0 20px rgba(255, 42, 85, 0.3)',
        'neon-amber': '0 0 20px rgba(255, 184, 0, 0.25)',
        'card-glow': '0 8px 32px rgba(0, 0, 0, 0.45)'
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow-pulse': 'glow 2s ease-in-out infinite alternate',
      },
      keyframes: {
        glow: {
          '0%': { filter: 'drop-shadow(0 0 4px rgba(0, 255, 102, 0.4))' },
          '100%': { filter: 'drop-shadow(0 0 12px rgba(0, 255, 102, 0.8))' }
        }
      }
    },
  },
  plugins: [],
}
