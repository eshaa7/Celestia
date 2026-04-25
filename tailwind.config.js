/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        blueprint: {
          bg: "#0a0a1a", // Deeper "Deep Space" blue
          surface: "#111122",
          grid: "rgba(0, 247, 255, 0.05)",
          line: "#ffffff",
          cyan: "#00f7ff", // Neon Cyan
          yellow: "#facc15",
          orange: "#ff8c00",
          red: "#ff0055",
          purple: "#bc13fe",
          green: "#39ff14", // Neon Green
          pink: "#ff00ff",
        }
      },
      fontFamily: {
        technical: ["JetBrains Mono", "Courier New", "monospace"],
      },
      backgroundImage: {
        'grid-pattern': "radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px)",
      }
    },
  },
  plugins: [],
}
