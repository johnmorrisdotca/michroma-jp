import { readFile } from "node:fs/promises";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// AVATAR has kerned pairs, and ヴ is a kana with a voicing mark: 11 letters to draw.
const WORDS = "AVATAR\nアサノヴァ";
const LETTERS = 11;

const open = async (page, lang = "en", path = "./") => {
  await page.goto(`${path}?lang=${lang}`);
  await page.evaluate(() => document.fonts.ready);
  await expect(page.locator("html")).toHaveAttribute("lang", lang);
};
const saved = async (page, button) => {
  const [download] = await Promise.all([page.waitForEvent("download"), button.click()]);
  return { name: download.suggestedFilename(), bytes: await readFile(await download.path()) };
};
const buttonOf = (page, weight, kind) => page.locator(`.type-line[data-weight="${weight}"] [data-save="${kind}"]`);
const svgSize = (svg) => /<svg[^>]*? width="(\d+)" height="(\d+)"/.exec(svg).slice(1).map(Number);
const pixels = (page, bytes) =>
  page.evaluate(async (base64) => {
    const bitmap = await createImageBitmap(await (await fetch(`data:image/png;base64,${base64}`)).blob());
    const context = new OffscreenCanvas(bitmap.width, bitmap.height).getContext("2d");
    context.drawImage(bitmap, 0, 0);
    const { data } = context.getImageData(0, 0, bitmap.width, bitmap.height);
    const colours = new Set();
    for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) colours.add([data[i], data[i + 1], data[i + 2]].join(","));
    return { corner: [...data.slice(0, 4)], colours: [...colours] };
  }, bytes.toString("base64"));

test("a line is saved as SVG, PNG and PDF in its own weight, and again without the network", async ({ page }) => {
  await open(page);
  const outlines = [];
  page.on("request", (request) => { if (request.url().endsWith("builder-data.js")) outlines.push(request.url()); });
  await page.getByTestId("type-bold").fill(WORDS);
  expect(outlines).toEqual([]);

  const drawing = await saved(page, buttonOf(page, 700, "svg"));
  expect(drawing.name).toBe("microma-jp-bold-avatar.svg");
  const svg = drawing.bytes.toString("utf8");
  expect(svg).toContain(`<title>${WORDS}</title>`);
  expect(svg.match(/<path /g)).toHaveLength(LETTERS);
  expect(svg).not.toContain("<text");
  await expect(page.getByTestId("saved-bold")).toHaveText("Saved");
  await expect(page.getByTestId("saved-regular")).toHaveText("");

  await page.context().setOffline(true);
  const picture = await saved(page, buttonOf(page, 700, "png"));
  expect(picture.name).toBe("microma-jp-bold-avatar.png");
  expect([picture.bytes.readUInt32BE(16), picture.bytes.readUInt32BE(20)]).toEqual(svgSize(svg).map((side) => side * 2));
  const drawn = await pixels(page, picture.bytes);
  expect(drawn.corner).toEqual([255, 253, 245, 255]);
  expect(drawn.colours).toContain("16,29,41");

  const sheet = await saved(page, buttonOf(page, 700, "pdf"));
  expect(sheet.name).toBe("microma-jp-bold-avatar.pdf");
  const pdf = sheet.bytes.toString("latin1");
  expect(pdf.startsWith("%PDF-1.7\n")).toBe(true);
  expect(/\/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]/.exec(pdf).slice(1).map(Number)).toEqual(svgSize(svg).map((side) => side * 0.75));
  expect(pdf.match(/\nf Q/g)).toHaveLength(LETTERS);
  expect(pdf).not.toMatch(/\/(Font|Image|XObject)\b/);
  const title = Buffer.from(/\/Title <FEFF([0-9a-f]+)>/.exec(pdf)[1], "hex").swap16().toString("utf16le");
  expect(title).toBe(WORDS);
  const start = Number(/startxref\n(\d+)/.exec(pdf)[1]);
  expect(pdf.slice(start, start + 4)).toBe("xref");
  for (const [i, [, at]] of [...pdf.slice(start).matchAll(/(\d{10}) 00000 n /g)].entries()) expect(pdf.slice(Number(at), Number(at) + 7)).toBe(`${i + 1} 0 obj`);

  const regular = await saved(page, buttonOf(page, 400, "svg"));
  expect(regular.name).toBe("microma-jp-regular-avatar.svg");
  expect(regular.bytes.toString("utf8")).not.toBe(svg);
  expect(outlines).toHaveLength(1);
});

test("the file breaks its lines where the box does", async ({ page }) => {
  await open(page);
  const box = page.getByTestId("type-bold");
  await box.fill("MARS ORBITER MARS ORBITER MARS ORBITER MARS ORBITER MARS ORBITER");
  const lines = await box.evaluate((node) => {
    const style = getComputedStyle(node);
    return Math.round((node.scrollHeight - Number.parseFloat(style.paddingTop) - Number.parseFloat(style.paddingBottom)) / Number.parseFloat(style.lineHeight));
  });
  expect(lines).toBeGreaterThan(1);
  const svg = (await saved(page, buttonOf(page, 700, "svg"))).bytes.toString("utf8");
  expect(new Set([...svg.matchAll(/<path transform="translate\(-?[\d.]+ (-?[\d.]+)\)/g)].map((match) => match[1])).size).toBe(lines);
});

test("dark paper and no paper reach the file, in Japanese, and nothing moves", async ({ page }) => {
  await open(page, "ja");
  await page.getByTestId("type-bold").fill(WORDS);
  const places = () => page.evaluate(() => ["#type-bold", "#type-regular", "#characters", "[data-choice=paper]"].map((one) => { const box = document.querySelector(one).getBoundingClientRect(); return [box.x, box.y + scrollY, box.width, box.height]; }));
  const before = await places();
  const paper = (name) => page.locator("[data-choice=paper]").getByRole("button", { name, exact: true }).click();

  await paper("暗い");
  const dark = await pixels(page, (await saved(page, buttonOf(page, 700, "png"))).bytes);
  expect(dark.corner).toEqual([16, 29, 41, 255]);
  expect(dark.colours).toContain("255,253,245");
  await expect(page.getByTestId("saved-bold")).toHaveText("保存しました");
  expect(await places()).toEqual(before);
  const fits = await page.getByTestId("saved-bold").evaluate((status) => {
    const head = status.closest(".type-head");
    const box = (node) => node.getBoundingClientRect();
    return box(status).left >= box(head.querySelector("label")).right && box(status).right <= box(head.querySelector("[data-save]")).left && getComputedStyle(status.nextElementSibling).visibility === "hidden";
  });
  expect(fits).toBe(true);

  await paper("なし");
  await expect(page.getByTestId("saved-bold")).toHaveText("");
  const clear = await pixels(page, (await saved(page, buttonOf(page, 700, "png"))).bytes);
  expect(clear.corner[3]).toBe(0);
  expect(clear.colours).toContain("16,29,41");
  expect((await saved(page, buttonOf(page, 700, "svg"))).bytes.toString("utf8")).not.toContain("<rect");
  expect((await saved(page, buttonOf(page, 700, "pdf"))).bytes.toString("latin1")).not.toContain(" re f");
  expect(await places()).toEqual(before);

  expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
  const axe = await new AxeBuilder({ page }).analyze();
  expect(axe.violations.map((one) => `${one.id}: ${one.nodes.map((node) => node.target.join(" ")).join(", ")}`)).toEqual([]);
});

test("the save buttons fit, are off for an empty box, and a missing character is left out", async ({ page, isMobile }) => {
  await open(page);
  for (const button of await page.locator("[data-save]").all()) {
    await expect(button).toBeInViewport();
    if (isMobile) expect((await button.boundingBox()).height).toBeGreaterThanOrEqual(44);
  }
  await page.getByTestId("type-bold").fill("  ");
  await expect(buttonOf(page, 700, "png")).toBeDisabled();
  await page.getByTestId("type-bold").fill("漢");
  await expect(buttonOf(page, 400, "pdf")).toBeDisabled();
  await page.getByTestId("type-bold").fill("A漢");
  await expect(page.locator("#coverage")).toContainText("saved files leave it out");
  expect((await saved(page, buttonOf(page, 700, "svg"))).bytes.toString("utf8").match(/<path /g)).toHaveLength(1);
});

test("the builder saves a PDF too", async ({ page }) => {
  await open(page, "en", "builder.html");
  await page.locator("#text").fill("MARS かせい");
  const sheet = await saved(page, page.locator("#pdf"));
  expect(sheet.name).toBe("microma-jp-bold-mars.pdf");
  expect(sheet.bytes.toString("latin1").startsWith("%PDF-1.7")).toBe(true);
});

test("the page's headings are in both languages", async ({ page }) => {
  for (const lang of ["en", "ja"]) {
    await open(page, lang);
    await expect(page.locator("#characters-h")).toHaveText("Characters / 収録文字");
    await expect(page.locator("#downloads-h")).toHaveText("Downloads / ダウンロード");
  }
});
