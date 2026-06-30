import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f6f7f5",
        ink: "#10201e",
        accent: "#0d7663",
        gold: "#a1762b",
        card: "#ffffff"
      },
      boxShadow: {
        panel: "0 18px 45px -26px rgba(15, 23, 42, 0.35)"
      }
    }
  },
  plugins: []
};

export default config;
