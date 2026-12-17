import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The browser talks to http://localhost:5173/api/... and Vite forwards those calls to the
// Python backend on port 8000. This avoids CORS problems during development.
const backend = process.env.VITE_BACKEND_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": backend } },
  preview: { port: 5173, proxy: { "/api": backend } },
});
