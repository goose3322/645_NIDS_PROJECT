
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  server: {
    proxy: {
      "/alerts": "http://127.0.0.1:5000",
      "/metrics": "http://127.0.0.1:5000",
      "/dashboard-stats": "http://127.0.0.1:5000",
      "/traffic-stats": "http://127.0.0.1:5000",
      "/alert-stats": "http://127.0.0.1:5000",
      "/health": "http://127.0.0.1:5000",
    },
  },
});
