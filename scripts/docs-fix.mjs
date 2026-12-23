// What kazoku-docs-site writes for fonts with no JavaScript: an empty reference of entry points, code blocks a keyboard cannot scroll, and a footer that names one owner
// where the font's copyright lines are the two source projects'. They are put right in the built pages.
import { readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";

for (const file of readdirSync("site/docs", { recursive: true }).filter((name) => name.endsWith(".html"))) {
  const path = join("site/docs", file);
  const html = readFileSync(path, "utf8")
    // A code block that scrolls sideways on a phone has to be reachable by keyboard.
    .replace(/<pre data-lang=/g, '<pre tabindex="0" data-lang=')
    .replace("© John Morris", "© The Michroma Project Authors, The M+ FONTS Project Authors")
    .replace(/<h2>[^<]*<\/h2>\s*<ul>\s*<\/ul>/, "")
    .replace(/<h2 id="reference">[^<]*<\/h2>\s*<div class="fam-table-box">.*?<tbody><\/tbody><\/table><\/div>/, "")
    .replace(/<li><a href="[./]*api\.html">.*?<\/li>/, "");
  writeFileSync(path, html);
}
rmSync("site/api.html", { force: true });
