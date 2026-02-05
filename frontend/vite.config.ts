import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    // Exclude tailwind during tests to avoid ERR_REQUIRE_ESM issues with its dependencies
    process.env.VITEST ? null : tailwindcss(),
  ].filter(Boolean) as any[],
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: "./vitest.setup.ts",
  },
});
