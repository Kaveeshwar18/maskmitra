import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Requests to /api go on to the backend. For the browser, the page and the API are one site.
  server: { proxy: { "/api": "http://127.0.0.1:8010" } },
});
