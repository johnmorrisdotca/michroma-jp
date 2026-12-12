import "../index.css";
import "../demo/style.css";
import "./review.css";
import { codepoint, displayGlyph, groups } from "../demo/specimens";
import identity from "../font.json";
import data from "../font-data.json";
import license from "../OFL.txt?url";
import mplusLicense from "./fonts/MPLUS1p-OFL.txt?url";
import notoLicense from "./fonts/NotoSansJP-OFL.txt?url";
import pictures from "./pictures.json";

const { advance, capHeight, crossbar, stroke, upm, xHeight } = data.metrics;
const kanaAdvances: Record<string, number> = data.kanaAdvances;
document.title = `Review sheet · ${identity.family}`;
const root = document.documentElement;
root.style.setProperty("--specimen-family", JSON.stringify(identity.family));
root.style.setProperty("--kana-advance", `${advance / upm}em`);
root.style.setProperty("--cap-guide", `${capHeight / upm}em`);
root.style.setProperty("--x-guide", `${xHeight / upm}em`);
root.style.setProperty("--stroke-width", `${stroke / upm}em`);
root.style.setProperty("--crossbar-width", `${crossbar / upm}em`);
for (const caption of document.querySelectorAll("[data-family]")) {
  caption.textContent = identity.family;
}
for (const [id, href] of Object.entries({
  "font-license": license,
  "mplus-license": mplusLicense,
  "noto-license": notoLicense,
})) {
  const link = document.querySelector<HTMLAnchorElement>(`#${id}`);
  if (link) {
    link.href = href;
  }
}

const mixedDownloads = document.querySelector("#mixed .downloads");
if (mixedDownloads) {
  for (const [theme, label] of [
    ["light", "Light / 明るい背景"],
    ["dark", "Dark / 暗い背景"],
  ] as const) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = `./sheets/${pictures.mixed[theme]}`;
    link.textContent = `${label} (PNG)`;
    item.append(link);
    mixedDownloads.append(item);
  }
}
const mixedImage = document.querySelector<HTMLImageElement>("#mixed img");
const mixedDark = document.querySelector<HTMLSourceElement>("#mixed source");
if (mixedImage && mixedDark) {
  mixedDark.srcset = `./sheets/${pictures.mixed.dark}`;
  mixedImage.src = `./sheets/${pictures.mixed.light}`;
}

const container = document.querySelector("#review-groups");
const template = document.querySelector<HTMLTemplateElement>("#review-card");
if (container && template) {
  for (const group of groups) {
    const section = document.createElement("section");
    section.className = "review-group";
    section.id = group.id;
    const title = document.createElement("h2");
    const ja = document.createElement("span");
    ja.lang = "ja";
    ja.textContent = group.ja;
    title.append(group.en, " ", ja);

    const downloads = document.createElement("ul");
    downloads.className = "downloads";
    if (group.id !== "punctuation") {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = `./sheets/${pictures[`${group.id}All`]}`;
      link.textContent = `All 46 ${group.en.toLowerCase()} at 96 px / ${group.ja}46字・96ピクセル (PNG)`;
      item.append(link);
      downloads.append(item);
    }
    pictures[group.id].forEach((name, index) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = `./sheets/${name}`;
      link.textContent = `Sheet ${index + 1} / 見本 ${index + 1} (PNG)`;
      item.append(link);
      downloads.append(item);
    });

    const grid = document.createElement("ul");
    grid.className = "review-grid";
    for (const char of data[group.id]) {
      const card = document.importNode(template.content, true);
      const specimen = card.querySelector<HTMLElement>(".review-large");
      const kanaAdvance = kanaAdvances[char];
      if (specimen && kanaAdvance !== undefined) {
        specimen.style.setProperty("--kana-advance", `${kanaAdvance / upm}em`);
      }
      const glyph = displayGlyph(char);
      for (const sample of card.querySelectorAll(".review-glyph")) {
        sample.textContent = glyph;
      }
      const code = card.querySelector(".review-code");
      const mixed = card.querySelector(".mixed");
      const label = card.querySelector(".stroke-label");
      const caption = card.querySelector("[data-family]");
      if (code && mixed && label && caption) {
        code.textContent = codepoint(char);
        mixed.textContent = `Aa ${glyph} Xx`;
        label.textContent = `${crossbar} / ${stroke} units · ユニット`;
        caption.textContent = identity.family;
      }
      grid.append(card);
    }
    section.append(title, downloads, grid);
    container.append(section);
  }
}
