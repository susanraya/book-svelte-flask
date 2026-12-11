import js from "@eslint/js";
import prettier from "eslint-config-prettier";
import svelte from "eslint-plugin-svelte";
import globals from "globals";
import tseslint from "typescript-eslint";

import svelteConfig from "./svelte.config.js";

export default tseslint.config(
  { ignores: ["dist", "coverage"] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  ...svelte.configs.recommended,
  prettier,
  ...svelte.configs.prettier,
  { languageOptions: { globals: globals.browser } },
  {
    files: ["**/*.svelte", "**/*.svelte.ts"],
    languageOptions: {
      parserOptions: { parser: tseslint.parser, extraFileExtensions: [".svelte"], svelteConfig },
    },
  },
  {
    // Generated design screens render fixed design data, whose `{#each}` lists have no
    // natural key, and keep plain Set and Map values rather than SvelteSet and SvelteMap.
    files: ["src/screens/**"],
    rules: { "svelte/require-each-key": "off", "svelte/prefer-svelte-reactivity": "off" },
  },
  {
    // The generated schema is the generator's output, not code to lint.
    ignores: ["src/api/schema.ts"],
  },
  {
    // The API is called only through the generated client (src/api/), so a field renamed
    // on the server fails the type check, not a screen. Tests may stub fetch.
    files: ["src/**/*.{ts,svelte}"],
    ignores: ["src/api/**", "src/**/*.test.ts", "src/test-setup.ts"],
    rules: {
      "no-restricted-globals": [
        "error",
        {
          name: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
      ],
      "no-restricted-properties": [
        "error",
        {
          object: "window",
          property: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
        {
          object: "globalThis",
          property: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
      ],
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "axios",
              message:
                "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
            },
            {
              name: "openapi-fetch",
              message:
                "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
            },
          ],
        },
      ],
    },
  },
);
