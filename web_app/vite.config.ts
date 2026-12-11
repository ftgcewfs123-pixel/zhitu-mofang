import fs from "fs"
import path from "path"
import react from "@vitejs/plugin-react"
import { defineConfig, type Plugin } from "vite"

function brandHtml(): Plugin {
  const brandPath = path.resolve(__dirname, "../iopaint/brand.json")
  return {
    name: "zhitu-brand-html",
    transformIndexHtml(html) {
      const brand = JSON.parse(fs.readFileSync(brandPath, "utf-8"))
      return html.replaceAll("__BRAND_NAME__", brand.name)
    },
  }
}

export default defineConfig({
  plugins: [react(), brandHtml()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    fs: {
      allow: [path.resolve(__dirname, "..")],
    },
  },
})
