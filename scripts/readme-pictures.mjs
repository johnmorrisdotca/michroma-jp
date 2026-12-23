// Takes the README's pictures of the demo from the built site: pnpm screenshots. Ports 9325 to 9349 only; 9327, or MICROMA_PICTURES_PORT.
import { spawn } from "node:child_process";
import { join, resolve } from "node:path";
import process from "node:process";
import { acquireBrowserLock } from "@johnmorrisdotca/kazoku-ui/testing";
import { chromium } from "@playwright/test";

const root = resolve(import.meta.dirname, "..");
const port = Number(process.env.MICROMA_PICTURES_PORT ?? 9327);
const server = spawn(process.execPath, [join(root, "scripts/serve.mjs"), String(port)], { stdio: ["ignore", "pipe", "inherit"] });
await new Promise((ready, fail) => {
  server.stdout.once("data", ready);
  server.once("exit", (code) => fail(new Error(`the server stopped with ${code}`)));
});
await acquireBrowserLock();
const browser = await chromium.launch();
try {
  for (const [name, viewport, scale] of [["demo-desk", { width: 1280, height: 860 }, 1], ["demo-phone", { width: 390, height: 844 }, 2]]) {
    for (const scheme of ["light", "dark"]) {
      const page = await browser.newPage({ viewport, deviceScaleFactor: scale, colorScheme: scheme });
      await page.goto(`http://127.0.0.1:${port}/?lang=en`);
      await page.evaluate(() => document.fonts.ready);
      await page.waitForLoadState("networkidle");
      await page.screenshot({ path: join(root, "docs/images", `${name}${scheme === "dark" ? "-dark" : ""}.png`) });
      await page.close();
    }
  }
} finally {
  await browser.close();
  server.kill();
}
