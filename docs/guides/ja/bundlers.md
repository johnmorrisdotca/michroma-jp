---
title: バンドラー
section: how-to
order: 4
description: Vite や webpack などで、スタイルシートを ES モジュールとして読み込みます。
---

パッケージをインストールします。

```sh
npm install @johnmorrisdotca/michroma-jp
```

pnpm の場合：

```sh
pnpm add @johnmorrisdotca/michroma-jp
```

## Vite

アプリの入口のファイルで、スタイルシートを一度読み込みます。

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

webpack では、スタイルシート用に `css-loader` と `style-loader`、フォントファイル用にアセットのルールが必要です。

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

## ES モジュールとキャンバス

キャンバスは、描く時点で読み込みが終わっているフォントを使います。先にフォントの読み込みを待ってください。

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

## Node やビルドで使うフォントの情報

`metadata.json` には、太さ、形式、容量、ライセンスが入っています。`unicode.json` には、収録しているすべての文字の Unicode 範囲が入っています。

```js no-check
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };
import unicode from "@johnmorrisdotca/michroma-jp/unicode.json" with { type: "json" };

console.log(metadata.family, metadata.weights.join("/"), metadata.characters);
console.log(metadata.files[700].woff2.path);
console.log(unicode.all.split(",")[0]);
```
