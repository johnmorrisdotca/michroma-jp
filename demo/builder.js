import "@johnmorrisdotca/kazoku-ui/language-picker/define";
import "@johnmorrisdotca/kazoku-ui/theme-switch/define";
import "@johnmorrisdotca/kazoku-ui/menu/define";
import "@johnmorrisdotca/kazoku-ui/page-frame/define";
import { compose, save, svg } from "./save.mjs";
import { SAMPLES, WORDS } from "./words.mjs";

const data = globalThis.MICROMA;
const byId = (id) => document.getElementById(id);
const START = { text: SAMPLES.sampleShip.replace(" ", "\n"), weight: "700", size: window.matchMedia("(max-width: 640px)").matches ? 40 : 64, spacing: 0, gap: 0, lines: 135, kerning: "on", align: "center", color: "101d29", background: "fffdf5" };
const RANGES = { size: "size", spacing: "spacing", gap: "words-gap", lines: "lines" };
const CHOICES = ["weight", "kerning", "align", "color", "background"];

// The address holds what differs from the start, so a link opens the same words.
const query = new URLSearchParams(location.search);
const hex = (value, start) => (/^[0-9a-f]{6}$/i.test(value) || value === "none" ? value : start);
const state = { ...START };
state.text = (query.get("text") ?? START.text).slice(0, 300);
for (const key of Object.keys(RANGES)) {
  const input = byId(RANGES[key]);
  const value = Number(query.get(key) ?? START[key]);
  state[key] = Number.isFinite(value) ? Math.min(Number(input.max), Math.max(Number(input.min), value)) : START[key];
}
state.weight = query.get("weight") === "400" ? "400" : "700";
state.kerning = query.get("kerning") === "off" ? "off" : "on";
state.align = ["left", "right"].includes(query.get("align")) ? query.get("align") : "center";
state.color = hex(query.get("color"), START.color).replace("none", START.color);
state.background = hex(query.get("background"), START.background);

const escape = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
let drawing;

const css = () => [
  ".microma {",
  '  font-family: "Microma JP", sans-serif;',
  `  font-weight: ${state.weight};`,
  `  font-size: ${state.size}px;`,
  "  font-synthesis: none;",
  `  line-height: ${state.lines / 100};`,
  ...(state.spacing ? [`  letter-spacing: ${state.spacing / 1000}em;`] : []),
  ...(state.gap ? [`  word-spacing: ${state.gap / 1000}em;`] : []),
  ...(state.kerning === "off" ? ["  font-kerning: none;"] : []),
  `  text-align: ${state.align};`,
  `  color: #${state.color};`,
  ...(state.background === "none" ? [] : [`  background: #${state.background};`]),
  "  white-space: pre-wrap;",
  "}",
].join("\n");
const html = () => `<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@johnmorrisdotca/michroma-jp@${data.version}/${state.weight}.css">\n<style>\n${css()}\n</style>\n<p class="microma">${escape(state.text)}</p>`;

function keepAddress() {
  const next = new URLSearchParams(location.search);
  for (const key of Object.keys(START)) {
    if (state[key] === START[key]) next.delete(key);
    else next.set(key, state[key]);
  }
  history.replaceState(null, "", `${location.pathname}${next.size ? `?${next}` : ""}${location.hash}`);
}

function update() {
  byId("text").value = state.text;
  for (const key of Object.keys(RANGES)) byId(RANGES[key]).value = String(state[key]);
  byId("size-out").textContent = `${state.size} px`;
  byId("spacing-out").textContent = `${state.spacing / 1000} em`;
  byId("words-gap-out").textContent = `${state.gap / 1000} em`;
  byId("lines-out").textContent = String(state.lines / 100);
  for (const key of CHOICES) {
    for (const button of document.querySelectorAll(`[data-choice="${key}"] button`)) button.setAttribute("aria-pressed", String(button.dataset.value === state[key]));
  }
  byId("color").value = `#${state.color}`;
  if (state.background !== "none") byId("background").value = `#${state.background}`;
  drawing = compose(data, state);
  byId("box").dataset.align = state.align;
  byId("box").innerHTML = svg(drawing, state.text);
  for (const kind of ["svg", "png", "pdf"]) byId(kind).disabled = drawing.glyphs.length === 0;
  byId("missing").textContent = drawing.missing.length ? `${language.word("bldMissing")} ${drawing.missing.join(" ")}` : "";
  byId("code").textContent = css();
  byId("copied").textContent = "";
}
const change = (key, value) => {
  state[key] = value;
  keepAddress();
  update();
};

byId("text").addEventListener("input", (event) => change("text", event.target.value));
for (const key of Object.keys(RANGES)) byId(RANGES[key]).addEventListener("input", (event) => change(key, Number(event.target.value)));
for (const key of CHOICES) {
  document.querySelector(`[data-choice="${key}"]`).addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (button) change(key, button.dataset.value);
  });
}
for (const key of ["color", "background"]) byId(key).addEventListener("input", (event) => change(key, event.target.value.slice(1)));
byId("reset").addEventListener("click", () => {
  Object.assign(state, START);
  keepAddress();
  update();
});

for (const kind of ["svg", "png", "pdf"]) {
  byId(kind).addEventListener("click", async () => {
    if (!(await save(kind, drawing, state.weight, state.text))) byId("missing").textContent = language.word("tooLarge");
  });
}
async function copy(text) {
  byId("code").textContent = text;
  try {
    await navigator.clipboard.writeText(text);
    byId("copied").textContent = language.word("copied");
  } catch {
    getSelection().selectAllChildren(byId("code"));
    byId("copied").textContent = language.word("manual");
  }
}
byId("copy-css").addEventListener("click", () => copy(css()));
byId("copy-html").addEventListener("click", () => copy(html()));

byId("version").textContent = data.version;
const language = window.familyLanguage({ id: "michroma-jp", words: WORDS, onChange: () => update() });
update();
