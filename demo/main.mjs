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
    });
  }
  return mark;
}

const markSample = buttonRow("sample", (sample) => { specimen.value = sampleText[sample]; });
specimen.addEventListener("input", () => markSample());
buttonRow("size", (size) => specimen.style.setProperty("--type-size", `${size}px`));
buttonRow("weight", (weight) => root.style.setProperty("--type-weight", weight));

const cards = [...document.querySelectorAll("#character-grid > li")].map((element) => ({
  element,
  character: element.querySelector(".glyph-form").textContent.normalize("NFC"),
  name: `${element.dataset.codepoint} ${element.querySelector(".glyph-name").textContent}`.toLowerCase(),
}));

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
}

search.addEventListener("input", filterCharacters);
new MutationObserver(translate).observe(root, { attributeFilter: ["lang"] });
translate();
