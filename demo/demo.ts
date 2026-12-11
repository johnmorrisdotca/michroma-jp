import "../index.css";
import "./style.css";
import identity from "../font.json";
import data from "../font-data.json";
import license from "../OFL.txt?url";
import { codepoint, displayGlyph, groups, initialText, samples } from "./specimens";

document.title = identity.family;
document.documentElement.style.setProperty("--specimen-family", JSON.stringify(identity.family));
for (const name of document.querySelectorAll("[data-family]")) {
  name.textContent = identity.family;
}
const licenseLink = document.querySelector<HTMLAnchorElement>("#font-license");
if (licenseLink) {
  licenseLink.href = license;
}

const input = document.querySelector<HTMLTextAreaElement>("#type-text");
const size = document.querySelector<HTMLInputElement>("#type-size");
const preview = document.querySelector<HTMLParagraphElement>("#type-preview");
const value = document.querySelector<HTMLOutputElement>("#size-value");
if (input && size && preview && value) {
  const update = () => {
    preview.textContent = input.value;
    preview.style.fontSize = `${size.value}px`;
    value.value = `${size.value} px`;
  };
  input.value = initialText;
  input.addEventListener("input", update);
  size.addEventListener("input", update);
  update();
}

const list = document.querySelector("#samples");
for (const sample of samples) {
  const item = document.createElement("li");
  item.lang = sample.lang;
  item.textContent = sample.text;
  list?.append(item);
}

const characterGroups = document.querySelector("#character-groups");
for (const group of groups) {
  const section = document.createElement("section");
  section.id = group.id;
  section.className = "group";
  const title = document.createElement("h3");
  const titleJa = document.createElement("span");
  titleJa.lang = "ja";
  titleJa.textContent = group.ja;
  title.append(group.en, " ", titleJa);
  const grid = document.createElement("ul");
  grid.className = "grid";
  for (const character of data[group.id]) {
    const cell = document.createElement("li");
    const glyph = document.createElement("span");
    glyph.className = "specimen glyph";
    glyph.lang = "ja";
    glyph.textContent = displayGlyph(character);
    const label = document.createElement("code");
    label.textContent = codepoint(character);
    cell.append(glyph, label);
    grid.append(cell);
  }
  section.append(title, grid);
  characterGroups?.append(section);
}
