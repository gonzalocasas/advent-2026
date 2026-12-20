import { defineConfig } from "vite";

// Relative paths, so the site works under https://<user>.github.io/<repo>/.
export default defineConfig({
  base: "./",
  build: { chunkSizeWarningLimit: 1500 },
});
