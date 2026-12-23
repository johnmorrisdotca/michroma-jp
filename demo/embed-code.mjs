// The words the embed page draws and the code the embed panel writes, from one choice: text, weight, size, spacing and two colours.
import { SITE } from "./words.mjs";

export const START = { text: "HORIZON\nホライズン", weight: "700", size: 48, spacing: 0, ink: "", paper: "" };

const colour = (value) => (/^[0-9a-f]{6}$/i.test(value ?? "") ? value : "");
const whole = (value, low, high, start) => {
  const number = Number(value);
  return value === null || value === "" || !Number.isFinite(number) ? start : Math.min(high, Math.max(low, Math.round(number)));
};

/** What an embed address says. Anything missing or wrong takes the start; a colour is six hex digits without the #. */
export function readChoice(search) {
  const query = new URLSearchParams(search);
  return {
    text: (query.get("text") ?? START.text).slice(0, 500),
    weight: query.get("weight") === "400" ? "400" : "700",
    size: whole(query.get("size"), 8, 400, START.size),
    spacing: whole(query.get("spacing"), -50, 500, START.spacing),
    ink: colour(query.get("ink")),
    paper: colour(query.get("paper")),
  };
}

export function embedQuery(choice) {
  const query = new URLSearchParams();
  for (const key of Object.keys(START)) if (key === "text" || choice[key] !== START[key]) query.set(key, choice[key]);
  return query.toString();
}

const html = (text) => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

export const styles = (choice) => [
  ["font-family", "'Microma JP', sans-serif"],
  ["font-weight", choice.weight],
  ["font-size", `${choice.size}px`],
  ["font-synthesis", "none"],
  ["white-space", "pre-wrap"],
  ...(choice.spacing === 0 ? [] : [["letter-spacing", `${choice.spacing / 1000}em`]]),
  ...(choice.ink === "" ? [] : [["color", `#${choice.ink}`]]),
  ...(choice.paper === "" ? [] : [["background", `#${choice.paper}`]]),
];
const camel = (name) => name.replace(/-(\w)/g, (_, letter) => letter.toUpperCase());

/** The code of one tab of the panel. `version` is the package's, for the CDN address. */
export function embedCode(kind, choice, version, preview = false) {
  const sheet = `@johnmorrisdotca/michroma-jp/${choice.weight}.css`;
  const inline = styles(choice).map(([name, value]) => `${name}: ${value}`).join("; ");
  const object = `{ ${styles(choice).map(([name, value]) => `${camel(name)}: ${JSON.stringify(String(value))}`).join(", ")} }`;
  const text = JSON.stringify(choice.text);
  if (kind === "iframe") {
    const address = `${preview ? "" : SITE}embed.html?${embedQuery(choice)}`;
    return `<iframe src="${html(address)}" title="${html(choice.text.replace(/\s+/g, " "))}"\n  width="600" height="240" loading="lazy" style="border: 0"></iframe>`;
  }
  if (kind === "html") return `<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@johnmorrisdotca/michroma-jp@${version}/${choice.weight}.css">\n<p style="${inline}">${html(choice.text)}</p>`;
  if (kind === "module") return `import "${sheet}";\n\nconst words = document.createElement("p");\nwords.textContent = ${text};\nObject.assign(words.style, ${object});\ndocument.body.append(words);`;
  if (kind === "react") return `import "${sheet}";\n\nexport function Title() {\n  return <p style={${object}}>{${text}}</p>;\n}`;
  if (kind === "vue") return `<script setup>\nimport "${sheet}";\nconst words = ${text};\n</script>\n\n<template>\n  <p style="${inline}">{{ words }}</p>\n</template>`;
  if (kind === "svelte") return `<script>\n  import "${sheet}";\n  const words = ${text};\n</script>\n\n<p style="${inline}">{words}</p>`;
  return `// angular.json, in "styles": "node_modules/${sheet}"\nimport { Component } from "@angular/core";\n\n@Component({\n  selector: "app-title",\n  template: \`<p style="${inline}">{{ words }}</p>\`,\n})\nexport class TitleComponent {\n  words = ${text};\n}`;
}
