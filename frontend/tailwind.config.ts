import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        terminal: '#0d1117',
        panel: '#161b22',
        'panel-border': '#30363d',
        'text-primary': '#e6edf3',
        'text-secondary': '#8b949e',
        'accent-yellow': '#ecad0a',
        'accent-blue': '#209dd7',
        'accent-purple': '#753991',
        profit: '#3fb950',
        loss: '#f85149',
      },
    },
  },
  plugins: [],
};

export default config;
