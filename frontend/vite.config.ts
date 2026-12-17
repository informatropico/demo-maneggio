import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

// Il file .env vive nella root del repository (condiviso con il backend).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, "..", "VITE_");
  const apiUrl = env.VITE_API_URL ?? "http://localhost:8000";

  return {
    envDir: "..",
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        // /api/health -> http://localhost:8000/health
        "/api": {
          target: apiUrl,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ""),
        },
      },
    },
  };
});
