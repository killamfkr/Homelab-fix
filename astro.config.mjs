import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://dipolar.cc",
  vite: {
    cacheDir: ".vite-cache",
  },
});
