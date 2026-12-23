import { copyFileSync, cpSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { FAMILY, FAMILY_GROUPS, FAMILY_WORDS, familyFooter, familyRepo } from "@johnmorrisdotca/kazoku-ui/family-template";
import { escapeHtml, pageCreditsHtml, pageHeadHtml, pageHeaderHtml, pageProblems } from "@johnmorrisdotca/kazoku-ui/page-frame";
import { rollup } from "rollup";
import { words } from "../demo/words.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const output = join(root, "dist/demo");
const read = (file) => readFileSync(join(root, file), "utf8");
const write = (file, content) => writeFileSync(join(output, file), content);
const { version } = JSON.parse(read("package.json"));

const id = "michroma-jp";
const name = "Microma JP";
if (!FAMILY.some((member) => member.id === id)) {
  FAMILY.push({ id, name, kana: "ミクロマ JP" });
  const language = FAMILY_GROUPS.find((group) => group.id === "language");
  language.members.push(id);
  language.members.sort();
}
const repo = familyRepo(id);
const sheets = `${repo}/releases/download/v${version}/Microma-JP-${version}-characters.pdf`;
const texts = {
  en: { name, what: "Type specimen", description: words.en.intro },
  ja: { name, what: "書体見本", description: words.ja.intro },
};
const sources = [
  { text: "Michroma", href: "OFL-Michroma.txt" },
  " · ",
  { text: "M PLUS 2", href: "OFL-M-PLUS-2.txt" },
  " · SIL Open Font License 1.1.",
];
const credits = pageCreditsHtml(
  { en: ["Font sources: ", ...sources], ja: ["フォントの出典：", ...sources] },
  { href: `${repo}/blob/main/NOTICE.md` },
);

// The generated CSV quotes every field. Rows without a code point belong to the additional glyph sheet.
const characters = read("docs/characters/index.csv").trimEnd().split("\n").slice(1).flatMap((line) => {
  const [char, point, unicodeName] = [...line.matchAll(/"((?:[^"]|"")*)"(?:,|$)/g)]
    .map((field) => field[1].replaceAll('""', '"'));
  if (!point) return [];
  const blank = /^[\p{Z}\p{Cf}]$/u.test(char) ? " blank" : "";
  return [`<li class="glyph" data-codepoint="${point}"><span class="glyph-form${blank}" aria-hidden="true">${escapeHtml(char)}</span><code>${point}</code><span class="glyph-name" lang="en">${escapeHtml(unicodeName)}</span></li>`];
});

const labels = {
  en: { ...FAMILY_WORDS.en, ...words.en },
  ja: { ...FAMILY_WORDS.ja, ...words.ja },
};
// This site uses the family links and names its own licence in the credit line.
const footer = familyFooter({ id }).replace(/<span data-say="foot"><\/span>\s*<span>.*?<\/span>\s*/, "");
const html = read("demo/index.html")
  .replace("<!--family:head-->", () => `<meta charset="utf-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  ${pageHeadHtml(texts)}`)
  .replace("<!--frame:header-->", () => pageHeaderHtml(texts, { sheets, meta: true }))
  .replace("<!--frame:credits-->", () => credits)
  .replace("<!--family:footer-->", () => footer)
  .replace("<!--sheets-->", () => sheets)
  .replace("<!--archive-->", () => sheets.replace("-characters.pdf", ".zip"))
  .replace("<!--count-->", () => `${characters.length} ${words.en.count}`)
  .replace("<!--characters-->", () => characters.join("\n        "))
  .replace(/(data-say="(\w+)">)[^<]*(?=<\/)/g, (_match, attr, key) => attr + escapeHtml(labels.en[key]))
  .replace(/data-label="(\w+)"/g, (attr, key) => `${attr} aria-label="${escapeHtml(labels.en[key])}"`);

const problems = pageProblems(html);
if (problems.length) throw new Error(problems.join("\n"));

mkdirSync(output, { recursive: true });
for (const file of [
  "index.css", "400.css", "700.css", "metadata.json", "unicode.json", "OFL-Michroma.txt", "OFL-M-PLUS-2.txt",
  "fonts/MicromaJP-Regular.ttf", "fonts/MicromaJP-Bold.ttf",
  "fonts/MicromaJP-Regular.woff2", "fonts/MicromaJP-Bold.woff2",
  "examples/index.html", "examples/specimen.css", "examples/specimen.js", "examples/ship.html", "examples/fleet.html", "examples/fleet.js", "examples/kaminari.js", "examples/planets.js",
  "demo/style.css", "demo/main.mjs",
]) {
  const target = join(output, file.replace(/^demo\//, ""));
  mkdirSync(dirname(target), { recursive: true });
  copyFileSync(join(root, file), target);
}

const familyCss = fileURLToPath(import.meta.resolve("@johnmorrisdotca/kazoku-ui/family.css"));
const familyDist = dirname(familyCss);
const familyOut = join(output, "family");
copyFileSync(familyCss, join(output, "family.css"));
for (const dir of ["page-frame", "language-picker", "menu", "theme-switch", "address-state", "interface", "shared"]) {
  cpSync(join(familyDist, dir), join(familyOut, dir), {
    recursive: true,
    filter: (file) => file === join(familyDist, dir) || file.endsWith(".js"),
  });
}
copyFileSync(join(familyDist, "../LICENSE"), join(familyOut, "LICENSE"));

write("words.mjs", `export const words = ${JSON.stringify(labels, null, 2)};\n`);
// A classic script also works when the unzipped page is opened from disk.
const bundle = await rollup({ input: join(output, "main.mjs") });
await bundle.write({ file: join(output, "demo.js"), format: "iife" });
await bundle.close();
write("index.html", html);
console.log(`Built the demo with ${characters.length} characters.`);
