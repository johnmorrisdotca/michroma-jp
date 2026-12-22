import "./family/page-frame/define.js";
import "./family/language-picker/define.js";
import "./family/theme-switch/define.js";
import { words } from "./words.mjs";

const specimen = document.querySelector("#specimen");
const search = document.querySelector("#character-search");
const count = document.querySelector("#character-count");
const root = document.documentElement;
const sampleText = {
  ship: specimen.defaultValue,
  mixed: "東京から さっぽろへ",
  marks: "ばぱ びぴ ぶぷ べぺ ぼぽ\nバパ ビピ ブプ ベペ ボポ",
  planet: "MARS\nかせい",
  hiragana: "あいうえお かきくけこ さしすせそ\nたちつてと なにぬねの はひふへほ\nまみむめも やゆよ らりるれろ わをん",
  katakana: "アイウエオ カキクケコ サシスセソ\nタチツテト ナニヌネノ ハヒフヘホ\nマミムメモ ヤユヨ ラリルレロ ワヲン",
  numbers: "0123456789\n０１２３４５６７８９",
};

function buttonRow(dataKey, select) {
  const buttons = [...document.querySelectorAll(`[data-${dataKey}]`)];
  function mark(active) {
    for (const button of buttons) button.setAttribute("aria-pressed", String(button === active));
  }
  for (const button of buttons) {
    button.addEventListener("click", () => {
      select(button.dataset[dataKey]);
      mark(button);
      refresh();
    });
  }
  return mark;
}

const markSample = buttonRow("sample", (sample) => { specimen.value = sampleText[sample]; });
specimen.addEventListener("input", () => {
  markSample();
  refresh();
});
buttonRow("size", (size) => specimen.style.setProperty("--type-size", `${size}px`));
buttonRow("weight", (weight) => root.style.setProperty("--type-weight", weight));

const cards = [...document.querySelectorAll("#character-grid > li")].map((element) => ({
  element,
  character: element.querySelector(".glyph-form").textContent.normalize("NFC"),
  name: `${element.dataset.codepoint} ${element.querySelector(".glyph-name").textContent}`.toLowerCase(),
}));

const supported = new Set(cards.map(card => card.character));
const tracking = document.querySelector("#tracking");
const coverage = document.querySelector("#coverage");
const fallback = document.querySelector("#fallback");
const css = document.querySelector("#css");
const copyStatus = document.querySelector("#copy-status");

function refresh() {
  const labels = words[root.lang] ?? words.en;
  const text = specimen.value.normalize("NFC");
  const missing = [...new Set([...text].filter(c => !supported.has(c) && !/[\r\n\t]/.test(c)))];
  coverage.textContent = text ? (missing.length ? labels.fallback : labels.covered) : "";
  fallback.hidden = missing.length === 0;
  fallback.replaceChildren();
  for (const char of missing) {
    const mark = document.createElement("mark");
    const code = char.codePointAt(0).toString(16).toUpperCase().padStart(4, "0");
    mark.textContent = char + " · U+" + code;
    fallback.append(mark);
  }
  const spacing = tracking.valueAsNumber / 100 + "em";
  specimen.style.letterSpacing = spacing;
  document.querySelector('output[for="tracking"]').value = spacing;
  const style = getComputedStyle(specimen);
  css.textContent = [
    ".microma {",
    "  font-family: " + style.fontFamily + ";",
    "  font-weight: " + style.fontWeight + ";",
    "  font-size: " + style.fontSize + ";",
    "  line-height: 1.35;",
    "  letter-spacing: " + spacing + ";",
    "  font-synthesis: none;",
    "}",
  ].join("\n");
  copyStatus.textContent = "";
}

tracking.addEventListener("input", refresh);
document.querySelector("#reset").addEventListener("click", () => {
  tracking.value = "0";
  for (const selector of ['[data-size="40"]', '[data-weight="400"]', '[data-sample="ship"]']) {
    document.querySelector(selector).click();
  }
});
document.querySelector("#copy").addEventListener("click", async () => {
  const labels = words[root.lang] ?? words.en;
  try {
    await navigator.clipboard.writeText(css.textContent);
    copyStatus.textContent = labels.copied;
  } catch {
    document.querySelector("#css-details").open = true;
    window.getSelection().selectAllChildren(css);
    copyStatus.textContent = labels.manual;
  }
});

function filterCharacters() {
  const query = search.value.normalize("NFC");
  const terms = query.trim().toLowerCase().split(/\s+/);
  const exactCharacter = [...query].length === 1 && cards.some((card) => card.character === query);
  let total = 0;
  for (const { element, character, name } of cards) {
    const match = exactCharacter ? character === query : terms.every((term) => name.includes(term));
    element.hidden = !match;
    if (match) total++;
  }
  count.textContent = root.lang === "ja" ? `${total}${words.ja.count}` : `${total} ${total === 1 ? "character" : words.en.count}`;
}

function translate() {
  const labels = words[root.lang] ?? words.en;
  for (const element of document.querySelectorAll("[data-say]")) {
    element.textContent = labels[element.dataset.say];
  }
  for (const element of document.querySelectorAll("[data-label]")) {
    element.setAttribute("aria-label", labels[element.dataset.label]);
  }
  filterCharacters();
  refresh();
}

search.addEventListener("input", filterCharacters);
new MutationObserver(translate).observe(root, { attributeFilter: ["lang"] });
translate();
