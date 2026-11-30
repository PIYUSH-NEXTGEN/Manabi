import path from 'node:path';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';

// Cloudflare Pages exposes the deployed commit as CF_PAGES_COMMIT_SHA. Stamping
// it into the bundle turns a user's crash report into a specific release
// instead of the literal "web"; local builds keep the empty fallback.
const appVersion =
  process.env.VITE_APP_VERSION ??
  (process.env.CF_PAGES_COMMIT_SHA ?? '').slice(0, 7);

export default defineConfig({
  plugins: [react(), tailwindcss()],
  define: appVersion
    ? { 'import.meta.env.VITE_APP_VERSION': JSON.stringify(appVersion) }
    : {},
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
  test: {
    // jsdom + userEvent + MSW is slower under coverage instrumentation than a
    // plain run; the default 5s timeout produced false failures.
    testTimeout: 15_000,
    coverage: {
      provider: 'v8',
      reporter: ['text-summary'],
      include: ['src/**/*.{ts,tsx}'],
      exclude: [
        'src/**/*.test.*',
        'src/test/**',
        'src/api/mocks/**',
        'src/api/schema.d.ts',
        'src/vite-env.d.ts',
      ],
      // Measured baseline (Nov 2026): 68% lines, 59% branches, 73.5%
      // functions. Keep the floor just below it so the number ratchets up
      // instead of silently drifting down.
      thresholds: {
        lines: 67,
        statements: 69,
        functions: 72,
        branches: 58,
      },
    },
  },
});
