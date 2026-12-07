import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://homelab.dipolar.cc",
  vite: {
    cacheDir: ".cache-home/vite",
  },
});