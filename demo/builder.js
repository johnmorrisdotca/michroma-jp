import "@johnmorrisdotca/kazoku-ui/language-picker/define";
import "@johnmorrisdotca/kazoku-ui/theme-switch/define";
import "@johnmorrisdotca/kazoku-ui/menu/define";
import "@johnmorrisdotca/kazoku-ui/page-frame/define";
import { setLine } from "./shape.mjs";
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

/** The words as outlines: every glyph placed, the box cut to the ink and the line boxes, with a margin of a quarter of the size. */
function draw() {
  const scale = state.size / data.unitsPerEm;
  const font = data.weights[state.weight];
  const lines = state.text.split("\n").map((line) => setLine(data, state.weight, line, { spacing: state.spacing, wordSpacing: state.gap, kerning: state.kerning === "on" }));
  const widest = Math.max(0, ...lines.map((line) => line.width));
  const step = (state.lines / 100) * data.unitsPerEm;
  const share = { left: 0, center: 0.5, right: 1 }[state.align];
  const glyphs = [];
  let [left, right, top, bottom] = [0, widest, -data.unitsPerEm, data.unitsPerEm * 0.3];
  lines.forEach((line, index) => {
    const shift = (widest - line.width) * share;
    for (const { id, x, y } of line.glyphs) {
      const [, xMin, xMax, yMin, yMax, path] = font.glyphs[id];
      if (!path) continue;
      const place = { x: x + shift, y: y + index * step, path };
      glyphs.push(place);
      left = Math.min(left, place.x + xMin);
      right = Math.max(right, place.x + xMax);
      top = Math.min(top, place.y - yMax);
      bottom = Math.max(bottom, place.y - yMin);
    }
  });
  bottom = Math.max(bottom, (lines.length - 1) * step + data.unitsPerEm * 0.3);
  const margin = state.size / 4;
  const width = Math.ceil((right - left) * scale + margin * 2);
  const height = Math.ceil((bottom - top) * scale + margin * 2);
  drawing = { glyphs, scale, width, height, x: margin - left * scale, y: margin - top * scale, missing: [...new Set(lines.flatMap((line) => line.missing))] };
}

function svgText() {
  const { glyphs, scale, width, height, x, y } = drawing;
  const round = (value) => Math.round(value * 100) / 100;
  const paper = state.background === "none" ? "" : `<rect width="100%" height="100%" fill="#${state.background}"/>`;
  const paths = glyphs.map((glyph) => `<path transform="translate(${round(glyph.x)} ${round(glyph.y)})" d="${glyph.path}"/>`).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${escape(state.text.replace(/\n/g, " "))}">${paper}<g fill="#${state.color}" transform="translate(${round(x)} ${round(y)}) scale(${round(scale * 100000) / 100000})">${paths}</g></svg>`;
}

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
  draw();
  byId("box").dataset.align = state.align;
  byId("box").innerHTML = svgText();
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

function save(blob, type) {
  const link = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `microma-jp.${type}` });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
byId("svg").addEventListener("click", () => save(new Blob([svgText()], { type: "image/svg+xml" }), "svg"));
byId("png").addEventListener("click", () => {
  const { glyphs, scale, width, height, x, y } = drawing;
  // Browsers refuse a canvas past about 16,000 pixels a side, so a very large drawing is scaled to fit.
  const fit = Math.min(1, 8000 / Math.max(width, height));
  const canvas = Object.assign(document.createElement("canvas"), { width: Math.ceil(width * fit), height: Math.ceil(height * fit) });
  const context = canvas.getContext("2d");
  context.scale(fit, fit);
  if (state.background !== "none") {
    context.fillStyle = `#${state.background}`;
    context.fillRect(0, 0, width, height);
  }
  context.translate(x, y);
  context.scale(scale, scale);
  context.fillStyle = `#${state.color}`;
  for (const glyph of glyphs) {
    context.save();
    context.translate(glyph.x, glyph.y);
    context.fill(new Path2D(glyph.path));
    context.restore();
  }
  canvas.toBlob((blob) => save(blob, "png"), "image/png");
});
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
