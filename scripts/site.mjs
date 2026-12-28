// Builds the demo for GitHub Pages into ./site: the pages inside the family's header and footer, the fonts as they are in fonts/,
// and the examples. Every script is a classic one, so the same folder, zipped for a release, also opens from disk.
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { build } from "esbuild";
import { copyFamilyCss } from "@johnmorrisdotca/kazoku-ui/family-style";
import { FAMILY_SCRIPT, familyFooter, familyHead, familyHeader, familyUnreviewed, withFamilyTabs } from "@johnmorrisdotca/kazoku-ui/family-template";
import { pageCreditsHtml, pageProblems } from "@johnmorrisdotca/kazoku-ui/page-frame";

import { signWords } from "../demo/sign-words.mjs";
import { ASANOVA, CREDITS, PAGES, REPO, SITE, WORDS } from "../demo/words.mjs";

const root = resolve(import.meta.dirname, "..");
const at = (...parts) => join(root, ...parts);
const read = (path) => readFileSync(at(path), "utf8").replace(/\r\n/g, "\n");
const { version } = JSON.parse(read("package.json"));
// The package's id is michroma-jp, its name on npm and in the family's list; the font is called Microma JP.
const id = "michroma-jp";

rmSync(at("site"), { recursive: true, force: true });
mkdirSync(at("site"), { recursive: true });
for (const file of ["fonts", "examples", "index.css", "400.css", "700.css", "metadata.json", "unicode.json", "OFL-Michroma.txt", "OFL-M-PLUS-2.txt"]) {
  cpSync(at(file), at("site", file), { recursive: true });
}
for (const file of ["demo.css", "builder.css", "embed.css", "builder-data.js"]) cpSync(at("demo", file), at("site", file));
cpSync(at("docs/images/thumbnail.png"), at("site/thumbnail.png"));
copyFamilyCss(at("site"));
// Served on its own as well as bundled, so the browser tests can hold it to the browser's own setting.
cpSync(at("demo/shape.mjs"), at("site/shape.mjs"));

// The character sheets' index is the list of the font's characters. It quotes every field; a row without a code point is an extra glyph.
const kind = (point) => {
  if (point >= 0x3040 && point <= 0x309f) return "hiragana";
  if ((point >= 0x30a0 && point <= 0x31ff) || (point >= 0xff65 && point <= 0xff9f)) return "katakana";
  return /\p{Script=Latin}/u.test(String.fromCodePoint(point)) ? "latin" : "signs";
};
const names = JSON.parse(read("demo/names.json"));
const characters = await Promise.all(read("docs/characters/index.csv").trimEnd().split("\n").slice(1).flatMap((line) => {
  const [, code] = [...line.matchAll(/"((?:[^"]|"")*)"(?:,|$)/g)].map((field) => field[1].replaceAll('""', '"'));
  return code ? [Number.parseInt(code.slice(2), 16)] : [];
}).map(async (point) => {
  const named = names[point.toString(16).toUpperCase().padStart(4, "0")];
  const character = String.fromCodePoint(point);
  return [point, kind(point), named, /[\p{L}\p{M}]/u.test(character) ? [] : await signWords(character, named)];
}));

const release = `${REPO}/releases/download/v${version}/Microma-JP-${version}`;
const values = {
  ZIP: `${release}.zip`,
  PDF: `${release}-characters.pdf`,
  PNG: `${release}-characters-PNG.zip`,
  RELEASE: `${REPO}/releases/latest`,
  NOTICE: `${REPO}/blob/main/NOTICE.md`,
  ASANOVA,
  CHARACTERS: JSON.stringify(characters).replace(/</g, "\\u003c"),
};

const LINKS = [
  { href: "./", say: "pageDemo", also: ["index"] },
  { href: "builder.html", say: "pageBuilder", also: ["builder"] },
  { href: "embed.html?text=HORIZON&paper=fffdf5&ink=101d29", say: "pageEmbed", group: "resources" },
  { href: "docs/", say: "pageDocs", group: "resources" },
];

const escapeHtml = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;");
// The family's footer names one owner. The font's copyright lines are the two source projects', as NOTICE.md gives them.
const { credits } = JSON.parse(read("docs/site.json"));
const footer = familyFooter({ id, credits: credits.en, creditsJa: credits.ja, creditsHref: credits.href }).replace("© John Morris", "© The Michroma Project Authors, The M+ FONTS Project Authors");

// The English is written into the built page, so it reads before any script runs.
const withWords = (html) => html.replace(/(<(\w+)\b[^>]*\bdata-say="(\w+)"[^>]*>)(<\/\2>)/g, (whole, open, tag, key, close) => (WORDS.en[key] === undefined ? whole : `${open}${escapeHtml(WORDS.en[key])}${close}`));
// A heading is in both languages whichever one the page is in, as the family's READMEs write theirs: English / 日本語.
const withHeadings = (html) => html.replace(/(<(h[23])\b[^>]*?) data-heading="(\w+)"([^>]*>)(<\/\2>)/g, (_, open, tag, key, rest, close) => `${open}${rest}<span lang="en">${escapeHtml(WORDS.en[key])}</span> / <span lang="ja">${escapeHtml(WORDS.ja[key])}</span>${close}`);

function page(name) {
  const texts = PAGES[name];
  const head = familyHead({ id, title: `${texts.en.name}: ${texts.en.what}`, description: texts.en.description });
  const social = `<meta property="og:image" content="${SITE}thumbnail.png" />`;
  const html = withHeadings(withWords(
    read(`demo/${name}.html`)
      .replace("<!--family:head-->", () => `${head}\n    ${social}`)
      .replace("<!--family:header-->", () => familyHeader({ id, links: LINKS, current: name }))
      .replace("<!--frame:header-->", () => familyHeader({ id, links: LINKS, current: name }))
      .replace("<!--frame:credits-->", () => footer)
      .replace("<!--family:unreviewed-->", () => familyUnreviewed({ id }))
      .replace("<!--family:footer-->", () => footer)
      .replace("<!--family:script-->", () => `<script>${FAMILY_SCRIPT}</script>`),
  )).replace(/\{\{(\w+)\}\}/g, (_, key) => values[key]);
  // The shared header and footer supply the page identity and source credits.
  const problems = pageProblems(html).filter((problem) =>
    !problem.startsWith("no <kazoku-page-header>") && !problem.startsWith("no <kazoku-page-credits>"),
  );
  if (!html.includes('<header') || !html.includes('<footer class="fam-foot">') || !html.includes(credits.href)) {
    problems.push("Missing shared header, footer or source credits.");
  }
  if (problems.length) throw new Error(`${name}.html: ${problems.join("\n")}`);
  return html;
}

writeFileSync(at("site/index.html"), withFamilyTabs(page("index"), { id, docs: "docs/" }));
writeFileSync(at("site/builder.html"), page("builder"));
writeFileSync(at("site/embed.html"), read("demo/embed.html").replace("<!--frame:credits-->", () => pageCreditsHtml(CREDITS, { embed: true, href: REPO })));

await build({
  entryPoints: [at("demo/demo.js"), at("demo/builder.js"), at("demo/embed.js")],
  bundle: true,
  format: "iife",
  minify: true,
  charset: "utf8",
  outdir: at("site"),
  define: { __VERSION__: JSON.stringify(version) },
  logLevel: "warning",
});
console.log(`site built: ${characters.length} characters`);
