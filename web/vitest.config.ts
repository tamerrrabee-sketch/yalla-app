// Unit tests (Phase 3 step 8). Separate from vite.config.ts so the build plugin (static copy, sw.js precache) does not run.
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'jsdom',
    include: ['test/**/*.test.ts'],
    setupFiles: ['test/setup.ts'],
    // app.js renders on import and keeps module state; each test file gets a fresh copy.
    isolate: true,
    environmentOptions: { jsdom: { url: 'http://localhost:8765/' } },
  },
});
