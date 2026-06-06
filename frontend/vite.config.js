import { defineConfig, loadEnv } from "vite"
import react from "@vitejs/plugin-react"

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "")
  const port = Number(env.VITE_PORT || 3000)
  const apiBaseUrl = env.VITE_API_BASE_URL || "http://127.0.0.1:8000"

  return {
    plugins: [react()],
    server: {
      port,
      strictPort: true,
      proxy: {
        "/api/backend": {
          target: apiBaseUrl,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api\/backend/, "")
        }
      }
    }
  }
})

