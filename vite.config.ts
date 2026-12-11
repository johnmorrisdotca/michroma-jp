import { resolve } from "node:path";
import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  build: {
    rollupOptions: {
      input: {
        demo: resolve(import.meta.dirname, "index.html"),
        review: resolve(import.meta.dirname, "review/index.html"),
      },
    },
  },
});
