import { defineConfig, devices } from "@playwright/test";

const port = Number(process.env.PLAYWRIGHT_PORT ?? 9031);
const url = `http://127.0.0.1:${port}`;

export default defineConfig({
  testDir: "./tests/browser",
  fullyParallel: false,
  workers: 1,
  forbidOnly: Boolean(process.env.CI),
  reporter: "list",
  snapshotPathTemplate: "{testDir}/screenshots/{arg}-{platform}{ext}",
  expect: {
    toHaveScreenshot: { animations: "disabled", maxDiffPixelRatio: 0.025 },
  },
  use: {
    ...devices["Desktop Chrome"],
    viewport: { width: 1120, height: 860 },
    deviceScaleFactor: 1,
    baseURL: url,
  },
  webServer: {
    command: `vite --host 127.0.0.1 --strictPort --port ${port}`,
    url,
    reuseExistingServer: false,
  },
});
