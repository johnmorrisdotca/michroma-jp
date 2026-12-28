import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const open = async (page, lang = "en") => {
  await page.goto(`./?lang=${lang}`);
  await page.evaluate(() => document.fonts.ready);
};
const shown = (page) => page.locator("#grid button:not([hidden])").allTextContents();

test("a character is found by its sound, its name, its meaning or a common word for it", async ({ page }) => {
  await open(page);
  await page.locator("#tab-letters").click();
  const cases = { "small tsu": "っッｯ", dollar: "\\$", yuuro: "€", yen: "¥", hash: "#", abc: "abc", hah: "はハﾊah", 九: "9" };
  for (const [query, found] of Object.entries(cases)) {
    await page.locator("#search").fill(query);
    expect((await shown(page)).join(""), query).toMatch(new RegExp(`^${found}`));
  }
  // The closest come first, and one sound may be spelled in several ways.
  const first = { kyu: "9", kyuu: "9", kyū: "9", shi: "し", si: "し", ji: "じ", go: "ご", koo: "こ", kaki: "か", gimonfu: "?", g: "g", G: "G" };
  for (const [query, found] of Object.entries(first)) {
    await page.locator("#search").fill(query);
    expect((await shown(page))[0], query).toBe(found);
    await expect(page.getByTestId("chosen-char"), query).toHaveText(found);
  }
  await page.locator("[data-choice=group] [data-value=hiragana]").click();
  await page.locator("#search").fill("a");
  expect((await shown(page)).join("")).toBe("あぁ");
  await expect(page.getByTestId("chosen-char")).toHaveText("あ");
});

test("a slip is answered with the nearest words, and choosing one searches for it", async ({ page }) => {
  await open(page);
  await page.locator("#tab-letters").click();
  for (const [query, meant] of Object.entries({ koo: "ko", dolar: "dollar", qestion: "question", hah: "ha" })) {
    await page.locator("#search").fill(query);
    await expect(page.getByTestId("near").getByRole("button").first(), query).toHaveText(meant);
  }
  await page.locator("#search").fill("dolar");
  await page.getByTestId("near").getByRole("button", { name: "dollar" }).click();
  await expect(page.locator("#search")).toHaveValue("dollar");
  await expect(page.getByTestId("near")).toBeHidden();
  expect((await shown(page)).join("")).toBe("$");
  for (const right of ["kyuu", "ka", "ヨ", "slash"]) {
    await page.locator("#search").fill(right);
    await expect(page.getByTestId("near"), right).toBeHidden();
  }
});

test("the map's characters grow with its size", async ({ page }) => {
  await open(page);
  await page.locator("#tab-letters").click();
  const cell = page.locator("#grid button").nth(40);
  const before = await cell.boundingBox();
  await page.locator("#cell-size").fill("90");
  await expect(cell).toHaveCSS("font-size", "90px");
  expect((await cell.boundingBox()).height).toBeGreaterThan(before.height * 2);
});

test("any two characters are compared, in either weight", async ({ page }) => {
  await open(page);
  await page.locator("#tab-letters").click();
  const pick = async (text) => {
    await page.locator("#search").fill(text);
    await page.locator("#grid button:not([hidden])").first().click();
  };
  await pick("う");
  await page.locator("[data-choice=mode] [data-value=two]").click();
  await pick("え");
  await expect(page.getByTestId("chosen-left")).toHaveText("う");
  await expect(page.getByTestId("chosen-right")).toHaveText("え");
  await page.getByTestId("side-left").click();
  await pick("Z");
  await expect(page.getByTestId("chosen-left")).toHaveText("Z");
  await expect(page.getByTestId("chosen-right")).toHaveText("え");
  await page.locator("[data-choice=compareWeight] [data-value='700']").click();
  for (const side of ["left", "right"]) await expect(page.getByTestId(`chosen-${side}`)).toHaveCSS("font-weight", "700");
});

for (const [button, home] of [["full-characters", "#characters > .chars"], ["full-type", "#stage > .fam-panel"]]) {
  test(`${button}: the part fills the window with its controls, and goes back`, async ({ page }) => {
    await open(page);
    if (button === "full-characters") await page.locator("#tab-letters").click();
    await page.getByTestId(button).click();
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible();
    const box = await dialog.boundingBox();
    expect([box.width, box.height]).toEqual([page.viewportSize().width, page.viewportSize().height]);
    expect((await new AxeBuilder({ page }).analyze()).violations.map((one) => one.id)).toEqual([]);
    if (button === "full-type") await page.locator("#size").fill("300");
    await page.keyboard.press("Escape");
    await expect(page.locator(home)).toBeVisible();
    await expect(page.getByTestId(button)).toBeFocused();
    if (button === "full-type") await expect(page.locator("#size-out")).toHaveText("160 px");
  });
}

test("each system shows its own install steps", async ({ page }) => {
  await open(page);
  await page.locator("#tab-download").click();
  for (const [system, words] of [["mac", "Font Book"], ["windows", "right-click"], ["linux", "fc-cache"]]) {
    await page.locator(`[data-choice=system] [data-value=${system}]`).click();
    await expect(page.getByTestId("steps")).toContainText(words, { useInnerText: true });
    await expect(page.locator("[data-system]:visible")).toHaveCount(1);
  }
});
