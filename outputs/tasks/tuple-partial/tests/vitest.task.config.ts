import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: {
    conditions: ["@zod/source", "default"],
    externalConditions: ["@zod/source", "default"],
  },
  ssr: {
    resolve: {
      conditions: ["@zod/source", "default"],
      externalConditions: ["@zod/source", "default"],
    },
  },
  test: {
    watch: false,
    isolate: true,
    silent: true,
    typecheck: { enabled: false },
    include: ["packages/zod/src/**/*.test.ts"],
  },
});
