---
title: HTML と CDN
section: how-to
order: 3
description: jsDelivr や unpkg の link タグで読み込む方法と、自分のサーバーから配る方法です。
---

## jsDelivr の link タグ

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

`@1` は、1.x の新しいリリースを自動で使います。同じバージョンを使い続けるには、`@1.7.0` のように番号をすべて書きます。

## unpkg から太さを1つだけ読み込む

`400.css` は標準だけ、`700.css` は太字だけを読み込みます。

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP from unpkg, Bold only</title>
    <link rel="stylesheet" href="https://unpkg.com/@johnmorrisdotca/michroma-jp@1/700.css">
  </head>
  <body>
    <h1 style="font: 700 3rem 'Microma JP', sans-serif; font-synthesis: none">HORIZON ホライズン</h1>
  </body>
</html>
```

## 自分のサーバーから配る

`fonts/` フォルダー、`index.css`、`OFL-Michroma.txt`、`OFL-M-PLUS-2.txt` を同じ場所に置きます。スタイルシートは、同じ場所の `fonts/` からフォントを読み込みます。`preload` の行はなくても動きます。ページの上のほうに太字の見出しがあるとき、フォントを早めに読み込むためのものです。

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP from your own server</title>
    <link rel="preload" href="./fonts/MicromaJP-Bold.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="./index.css">
  </head>
  <body>
    <h1 style="font: 700 3rem 'Microma JP', sans-serif">HORIZON ホライズン</h1>
    <p style="font: 400 1.5rem 'Microma JP', sans-serif">HAYABUSA 2 はやぶさ2</p>
  </body>
</html>
```

ブラウザーは、ページで使う太さだけをダウンロードします。スタイルシートには `font-display: swap` を指定しているので、Microma JP が届くまでは代わりのフォントで表示します。

フォントがページと別のアドレスにある場合は、そのサーバーが `Access-Control-Allow-Origin` ヘッダーを返す必要があります。
