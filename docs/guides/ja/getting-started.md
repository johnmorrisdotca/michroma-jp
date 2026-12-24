---
title: はじめに
section: tutorial
order: 1
description: 数分で、標準と太字の Microma JP をウェブページに表示します。
---

Microma JP（ミクロマ）は、船の名前、船体の文字、惑星の名前、便名に向いた、横長の見出し用書体です。標準（400）と太字（700）があります。欧文書体の Michroma に、ひらがな、カタカナ、日本語の句読点を加えたものです。漢字は入っていません。個人の利用でも仕事でも、無料で使えます（[ライセンス](licence.md)）。

## 船の名前を表示するページ

次の内容を `microma.html` という名前で保存して、開いてください。`link` タグが、jsDelivr という CDN から2つの太さを読み込みます。インストールは不要です。

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP from a CDN</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@johnmorrisdotca/michroma-jp@1/index.css">
  </head>
  <body>
    <h1 style="font: 700 3rem 'Microma JP', sans-serif">HORIZON ホライズン</h1>
    <p style="font: 400 1.5rem 'Microma JP', sans-serif">HAYABUSA 2 はやぶさ2</p>
  </body>
</html>
```

## 次に読むもの

- [デモ](https://johnmorrisdotca.github.io/michroma-jp/?lang=ja)で好きな言葉を試して、PNG、SVG、PDF で保存できます。[文字組みツール](https://johnmorrisdotca.github.io/michroma-jp/builder.html?lang=ja)では、文字の間隔、行の間隔、色も調整できます。
- [フォントをダウンロード](downloads.md)して、[パソコンで使えます](desktop.md)。
- [自分のサーバーや CDN](html-and-cdn.md)、[バンドラー](bundlers.md)、[フレームワーク](frameworks.md)から使えます。
- 文字の間隔、大きさ、漢字の表示は[文字の組み方](setting-type.md)をご覧ください。
