import { readFileSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const { version } = JSON.parse(readFileSync(new URL("../package.json", import.meta.url)));
const PAGES = { home: "./", builder: "builder.html", embed: "embed.html?text=HORIZON&paper=fffdf5&ink=101d29", docs: "docs/", guide: "docs/guides/frameworks.html" };

const watch = (page) => {
  const problems = [];
  page.on("console", (message) => { if (message.type() === "error" || message.type() === "warning") problems.push(message.text()); });
  page.on("pageerror", (error) => problems.push(String(error)));
  page.on("response", (response) => { if (response.status() >= 400) problems.push(`${response.status()} ${response.url()}`); });
  return problems;
};
const open = async (page, path, lang) => {
  const docs = path.startsWith("docs/");
  await page.goto(docs ? path.replace("docs/", lang === "ja" ? "docs/ja/" : "docs/") : `${path}${path.includes("?") ? "&" : "?"}lang=${lang}`);
  await page.evaluate(() => document.fonts.ready);
  await expect(page.locator("html")).toHaveAttribute("lang", lang);
};

for (const [name, path] of Object.entries(PAGES)) {
  for (const lang of ["en", "ja"]) {
    for (const scheme of ["light", "dark"]) {
      test(`${name}, ${lang}, ${scheme}: no errors, no sideways scroll, axe clean`, async ({ page }) => {
        await page.emulateMedia({ colorScheme: scheme });
        const problems = watch(page);
        await open(page, path, lang);
        await page.waitForLoadState("networkidle");
        expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
        const axe = await new AxeBuilder({ page }).analyze();
        expect(axe.violations.map((one) => `${one.id}: ${one.nodes.map((node) => node.target.join(" ")).slice(0, 4).join(", ")}`)).toEqual([]);
        expect(problems).toEqual([]);
      });
    }
  }
}

test("the first screen has the download button and type a visitor can edit", async ({ page }) => {
  await open(page, "./", "en");
  const download = page.getByTestId("download");
  await expect(download).toBeInViewport();
  await expect(download).toHaveAttribute("href", `https://github.com/johnmorrisdotca/michroma-jp/releases/download/v${version}/Microma-JP-${version}.zip`);
  await expect(page.getByTestId("type-bold")).toBeInViewport();
  await page.getByTestId("type-bold").fill("HELLO 漢");
  await expect(page.getByTestId("type-regular")).toHaveValue("HELLO 漢");
  await expect(page.getByTestId("missing")).toContainText("漢 · U+6F22");
});

test("each line of type is labelled, and nothing below moves when the choices change", async ({ page }) => {
  await open(page, "./", "en");
  await expect(page.locator("label[for=type-bold]")).toHaveText("Bold 700");
  await expect(page.locator("label[for=type-regular]")).toHaveText("Regular 400");
  const top = () => page.locator("#stage").evaluate((node) => node.offsetTop + node.offsetHeight);
  const before = await top();
  for (const name of ["Regular", "Bold", "Both"]) {
    await page.locator("[data-choice=show]").getByRole("button", { name }).click();
    expect(await top(), name).toBe(before);
  }
  await page.getByRole("button", { name: "Mixed Japanese" }).click();
  expect(await top()).toBe(before);
  await expect(page.getByTestId("css")).toContainText("font-family: 'Microma JP'");
});

test("a character is found by itself, its code or its Unicode name", async ({ page }) => {
  await open(page, "./", "en");
  await page.locator("#tab-letters").click();
  await page.locator("#search").fill("U+30E8");
  await expect(page.getByTestId("chosen-code")).toHaveText("U+30E8");
  await expect(page.getByTestId("count")).toHaveText("1 / 788");
  await page.locator("#search").fill("g");
  await expect(page.getByTestId("chosen-code")).toHaveText("U+0067");
  await page.locator("#search").fill("katakana letter yo");
  await expect(page.getByTestId("chosen-char")).toHaveText("ョ");
});

test("the font files and stylesheets are served", async ({ page, request }) => {
  await open(page, "./", "en");
  for (const file of ["fonts/MicromaJP-Regular.ttf", "fonts/MicromaJP-Regular.woff2", "fonts/MicromaJP-Bold.ttf", "fonts/MicromaJP-Bold.woff2", "OFL-Michroma.txt", "OFL-M-PLUS-2.txt", "index.css", "400.css", "700.css", "examples/index.html", "examples/fleet.html", "examples/ship.html"]) {
    expect((await request.get(file)).status(), file).toBe(200);
  }
});

// The builder sets the words itself, from the font's tables; the browser's own setting of the same words is the measure of it.
test("the builder sets words as wide as the browser does", async ({ page }) => {
  await open(page, "builder.html", "en");
  for (const [text, weight, spacing] of [["AVATAR Tokyo, fly.", "700", "0"], ["ばぱか゛ホライズン", "400", "0"], ["が ぱ ヷ", "700", "100"], ["office ﬂ fl fi", "400", "0"]]) {
    await page.locator("#text").fill(text);
    await page.locator(`[data-choice=weight] [data-value="${weight}"]`).click();
    await page.locator("#spacing").fill(spacing);
    const [built, browser] = await page.evaluate(async ([text, weight, spacing]) => {
      const font = `${weight} 1000px "Microma JP"`;
      await document.fonts.load(font, text);
      const context = document.createElement("canvas").getContext("2d");
      context.font = font;
      context.letterSpacing = `${spacing}px`;
      const words = text.normalize("NFC");
      const wide = context.measureText(words).width - Number(spacing);
      const { MICROMA } = globalThis;
      const { setLine } = await import("/shape.mjs");
      return [(setLine(MICROMA, weight, text, { spacing: Number(spacing) }).width * 1000) / MICROMA.unitsPerEm, wide];
    }, [text, weight, spacing]);
    expect(Math.abs(built - browser), text).toBeLessThan(4);
  }
});

test("the builder keeps its choices in the address and saves outlines", async ({ page }) => {
  await open(page, "builder.html", "ja");
  await expect(page.locator("#box svg path").first()).toBeAttached();
  await page.locator("#text").fill("MARS 漢");
  await expect(page).toHaveURL(/lang=ja/);
  await expect(page).toHaveURL(/text=MARS/);
  await expect(page.getByTestId("missing")).toContainText("漢");
  const [file] = await Promise.all([page.waitForEvent("download"), page.locator("#svg").click()]);
  expect(file.suggestedFilename()).toBe("microma-jp-bold-mars.svg");
  const svg = readFileSync(await file.path(), "utf8");
  expect(svg).toContain("<path ");
  expect(svg).not.toContain("<text");
  const [image] = await Promise.all([page.waitForEvent("download"), page.locator("#png").click()]);
  expect(readFileSync(await image.path()).subarray(1, 4).toString()).toBe("PNG");
});

test("the embed page draws what its address says", async ({ page }) => {
  await page.goto("embed.html?text=HORIZON&weight=400&size=64&ink=b64019&paper=101d29");
  const words = page.getByTestId("words");
  await expect(words).toHaveText("HORIZON");
  await expect(words).toHaveCSS("font-size", "64px");
  await expect(words).toHaveCSS("font-weight", "400");
  await expect(words).toHaveCSS("color", "rgb(182, 64, 25)");
  await expect(page.locator("body")).toHaveCSS("background-color", "rgb(16, 29, 41)");
});

test("the embed panel writes the font's code for every way a page is made", async ({ page }) => {
  await open(page, "./", "en");
  await page.locator("#tab-download").click();
  const panel = page.locator("kazoku-embed-panel");
  for (const tab of ["HTML", "ES module", "React", "Vue", "Angular", "Svelte", "iframe"]) {
    await panel.getByRole("tab", { name: tab }).click();
    await expect(panel.locator("[part=code]")).toContainText(tab === "iframe" ? "embed.html?text=" : "michroma-jp");
  }
});

test("the header's language picker turns the page to Japanese", async ({ page }) => {
  await open(page, "./", "en");
  const picker = page.locator("header kazoku-language-picker");
  await picker.locator(".opener").click();
  await picker.getByText("日本語").click();
  await expect(page.locator("html")).toHaveAttribute("lang", "ja");
  await expect(page.getByTestId("download")).toHaveText("Microma JP をダウンロード（ZIP）");
});
