import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  workers: 1,
  use: {
    baseURL: 'http://localhost:4173',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command: 'npm run build:smoke && npm run preview',
    url: 'http://localhost:4173',
    timeout: 180_000,
    // A leftover preview server can serve a stale bundle and make the suite
    // pass (or fail) against the wrong build. Always start this one fresh.
    reuseExistingServer: false,
  },
});
