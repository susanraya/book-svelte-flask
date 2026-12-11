/// <reference types="vitest" />
import { fileURLToPath, URL } from "node:url";

import { svelte } from "@sveltejs/vite-plugin-svelte";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [svelte(), tailwindcss()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
    // Svelte's package hands a server build to anything without the browser condition,
    // and component tests mount in jsdom like a browser.
    ...(process.env.VITEST ? { conditions: ["browser"] } : {}),
  },
  // Component tests live beside the components they cover, in jsdom.
  test: {
    // Component tests only. Scoped to `src/` so the Playwright specs in `e2e/` -- which
    // match the default `*.spec.ts` pattern -- are left to Playwright.
    include: ["src/**/*.{test,spec}.ts"],
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test-setup.ts"],
    css: false,
    // A JUnit XML report on every run, in the fixed folder the platform reads to fill the
    // test case sheet (see TESTING.md). A command-line --reporter replaces these.
    reporters: ["default", "junit"],
    outputFile: { junit: "reports/junit/vitest.xml" },
    // Coverage is measured by the sprint's test check and reported as a json-summary the
    // platform reads back for the development dashboard.
    coverage: {
      provider: "v8",
      reporter: ["text", "json-summary"],
      reportsDirectory: "./coverage",
    },
  },
});
