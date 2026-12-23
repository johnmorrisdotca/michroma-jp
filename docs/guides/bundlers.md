---
title: Bundlers
section: how-to
order: 4
description: Import the stylesheet as an ES module with Vite, webpack or another bundler.
---

Install the package.

```sh
npm install @johnmorrisdotca/michroma-jp
```

With pnpm:

```sh
pnpm add @johnmorrisdotca/michroma-jp
```

## Vite

Import the stylesheet once in your entry file.

```js no-check
import "@johnmorrisdotca/michroma-jp";
import "./style.css";
```

```css
h1,
p {
  font-family: "Microma JP", sans-serif;
  font-synthesis: none;
}

h1 {
  font-weight: 700;
}
```

## webpack

webpack needs `css-loader` and `style-loader` for the stylesheet, and an asset rule for the font files.

```js no-check
import { fileURLToPath } from "node:url";

const here = (path) => fileURLToPath(new URL(path, import.meta.url));

export default {
  mode: "production",
  entry: here("./src/index.js"),
  output: { path: here("./dist"), filename: "main.js", publicPath: "dist/" },
  module: {
    rules: [
      { test: /\.css$/, use: ["style-loader", "css-loader"] },
      { test: /\.woff2$/, type: "asset/resource" },
    ],
  },
};
```

```js no-check
import "@johnmorrisdotca/michroma-jp";

document.body.innerHTML = `
  <h1 style="font: 700 3rem 'Microma JP', sans-serif">HORIZON ホライズン</h1>
  <p style="font: 400 1.5rem 'Microma JP', sans-serif">HAYABUSA 2 はやぶさ2</p>
`;
```

## An ES module and a canvas

A canvas draws with whatever font has loaded at that moment, so wait for the font first.

```js no-check
import "@johnmorrisdotca/michroma-jp";

// Wait for the font before measuring text or drawing on a canvas.
await document.fonts.load('400 32px "Microma JP"', "MARS かせい");
await document.fonts.load('700 32px "Microma JP"', "HORIZON ホライズン");

const canvas = document.querySelector("canvas");
const context = canvas.getContext("2d");
context.font = '700 40px "Microma JP"';
context.fillText("HORIZON ホライズン", 0, 56);
context.font = '400 32px "Microma JP"';
context.fillText("MARS かせい", 0, 104);
```

## Font data in Node or a build

`metadata.json` lists the weights, formats, sizes and licence. `unicode.json` holds the ranges of every character in the font.

```js no-check
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };
import unicode from "@johnmorrisdotca/michroma-jp/unicode.json" with { type: "json" };

console.log(metadata.family, metadata.weights.join("/"), metadata.characters);
console.log(metadata.files[700].woff2.path);
console.log(unicode.all.split(",")[0]);
```
