import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import identity from "../../font.json" with { type: "json" };
import data from "../../font-data.json" with { type: "json" };

test("loads the packaged webfont and renders the samples and full kana grids", async ({ page }) => {
  const woff2 = page.waitForResponse((response) => response.url().endsWith(".woff2"));
  await page.goto("/");
  expect((await woff2).ok()).toBe(true);
  const loaded = await page.evaluate(async (family) => {
    const loadedFaces = await document.fonts.load(`34px "${family}"`, "Aaあアプ");
    await document.fonts.ready;
    return loadedFaces.some(({ status }) => status === "loaded");
  }, identity.family);
  expect(loaded).toBe(true);

  for (const [id, chars] of Object.entries({
    hiragana: data.hiragana,
    katakana: data.katakana,
    punctuation: data.punctuation,
  })) {
    await expect(page.locator(`#${id} .grid li`)).toHaveCount(chars.length);
  }
  await expect(
    page.locator("#samples").getByText("スペースプログラム", { exact: true }),
  ).toBeVisible();
  await expect(page.locator("#samples")).toHaveScreenshot("samples.png");
  await expect(page.locator("#hiragana .grid")).toHaveScreenshot("hiragana-grid.png");
  await expect(page.locator("#katakana .grid")).toHaveScreenshot("katakana-grid.png");
  await expect(page.locator("#punctuation .grid")).toHaveScreenshot("punctuation-grid.png");
});

test("updates the tester and passes axe on a narrow screen", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const text = page.getByRole("textbox", { name: /Your text/ });
  const preview = page.locator("#type-preview");
  await text.fill("ロケット X");
  await expect(preview).toHaveText("ロケット X");
  const slider = page.getByRole("slider", { name: /Size/ });
  await slider.focus();
  await slider.press("Home");
  await expect(preview).toHaveCSS("font-size", "18px");
  await expect(page.locator("#size-value")).toHaveText("18 px");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test("opens the review sheet with comparison cards and downloadable pictures", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: /Review sheet/ }).click();
  await expect(page.getByRole("heading", { name: /Review sheet/ })).toBeVisible();
  const hiragana = page.locator("#hiragana");
  await expect(hiragana.locator(".review-card")).toHaveCount(data.hiragana.length);
  await expect(hiragana.locator(".review-card").first().locator("figure")).toHaveCount(3);
  await expect(hiragana.locator(".review-card").first().locator(".mixed")).toHaveText("Aa ぁ Xx");
  const href = await hiragana.getByRole("link", { name: /Sheet 1/ }).getAttribute("href");
  expect(href).toBe("./sheets/hiragana-1.png");
  const picture = await page.request.get(new URL(href ?? "", page.url()).href);
  expect(picture.ok()).toBe(true);
  expect(picture.headers()["content-type"]).toMatch(/^image\/png/);
  for (const group of ["hiragana", "katakana"]) {
    const path = `./sheets/${group}-all.png`;
    await expect(page.locator(`#${group} a[href="${path}"]`)).toHaveCount(1);
    const all = await page.request.get(new URL(path, page.url()).href);
    expect(all.ok()).toBe(true);
    expect(all.headers()["content-type"]).toMatch(/^image\/png/);
  }
  for (const theme of ["light", "dark"]) {
    const path = `./sheets/mixed-${theme}.png`;
    await expect(page.locator(`#mixed a[href="${path}"]`)).toHaveCount(1);
    const mixed = await page.request.get(new URL(path, page.url()).href);
    expect(mixed.ok()).toBe(true);
    expect(mixed.headers()["content-type"]).toMatch(/^image\/png/);
  }
  await expect(page.locator("#mixed img")).toBeVisible();
  const inkBox = "./sheets/ink-box.png";
  await expect(page.locator(`#ink-box a[href="${inkBox}"]`)).toHaveCount(1);
  const guide = await page.request.get(new URL(inkBox, page.url()).href);
  expect(guide.ok()).toBe(true);
  expect(guide.headers()["content-type"]).toMatch(/^image\/png/);
});
