// Writes demo/names.json: what Unicode calls each character of the font, its other names included ("solidus": slash, forward slash, virgule).
//   node scripts/character-names.mjs NamesList.txt      (https://www.unicode.org/Public/16.0.0/ucd/NamesList.txt)
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import process from "node:process";
import { runInNewContext } from "node:vm";

const root = resolve(import.meta.dirname, "..");
const { cmap } = runInNewContext(`${readFileSync(resolve(root, "demo/builder-data.js"), "utf8")};MICROMA`);
const names = {};
let at;
for (const line of readFileSync(process.argv[2], "utf8").split("\n")) {
  const entry = /^([0-9A-F]{4,6})\t(.+)/.exec(line);
  if (entry) {
    at = entry[1];
    if (Number.parseInt(at, 16) in cmap) names[at] = [entry[2].toLowerCase()];
  } else if (line.startsWith("\t= ") && names[at]) {
    names[at].push(...line.slice(3).replace(/\([^)]*\)/g, "").split(",").map((name) => name.trim().toLowerCase()).filter(Boolean));
  }
}
const missing = Object.keys(cmap).filter((point) => !names[Number(point).toString(16).toUpperCase().padStart(4, "0")]);
if (missing.length > 0) throw new Error(`Not in the name list: ${missing.join(" ")}`);
writeFileSync(resolve(root, "demo/names.json"), `${JSON.stringify(names).replace(/\],/g, "],\n").replace("{", "{\n").replace(/\}$/, "\n}")}\n`);
