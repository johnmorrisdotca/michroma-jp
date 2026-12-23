// The demo's own tests. This project's ports are 9325 to 9349 and every server names one: 9326, or MICROMA_TEST_PORT for a worktree.
import process from "node:process";
import { defineConfig, devices } from "@playwright/test";

const port = Number(process.env.MICROMA_TEST_PORT ?? 9326);
if (!Number.isInteger(port) || port < 9325 || port > 9349) throw new Error("MICROMA_TEST_PORT is a port from 9325 to 9349.");

export default defineConfig({
  testDir: "e2e",
  testMatch: "*.demo.mjs",
  workers: 1,
  forbidOnly: true,
  reporter: "list",
  // One browser suite at a time on a shared machine.
  globalSetup: "@johnmorrisdotca/kazoku-ui/testing/global-setup",
  use: { baseURL: `http://127.0.0.1:${port}` },
  webServer: { command: `node scripts/serve.mjs ${port}`, url: `http://127.0.0.1:${port}/`, reuseExistingServer: false, timeout: 30000 },
  projects: [
    { name: "chromium-desk", use: { ...devices["Desktop Chrome"], viewport: { width: 1440, height: 900 } } },
    { name: "chromium-phone", use: { ...devices["Desktop Chrome"], viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true } },
  ],
});
