import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { defineConfig } from "vitest/config";
import { Landing } from "./src/Landing";

/** Writes the start page into index.html as plain HTML. */
const startPage = {
  name: "start-page",
  transformIndexHtml: (html: string) =>
    html.replace("<!--landing-->", () => renderToStaticMarkup(createElement(Landing))),
};

export default defineConfig({
  plugins: [react(), tailwindcss(), startPage],
  // Two pages: the start page, and the app with login, chat and dashboard.
  build: { rollupOptions: { input: ["index.html", "app/index.html"] } },
  // Requests to /api go on to the backend. For the browser, the page and the API are one site.
  server: { proxy: { "/api": "http://127.0.0.1:8010" } },
});
