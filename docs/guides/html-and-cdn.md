---
title: HTML and a CDN
section: how-to
order: 3
description: Load Microma JP with a link tag from jsDelivr or unpkg, or serve the files yourself.
---

## A link tag from jsDelivr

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

`@1` follows every 1.x release. Write a full version, such as `@1.7.0`, to stay on one.

## One weight from unpkg

`400.css` loads Regular only, and `700.css` loads Bold only.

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

## From your own server

Copy the `fonts/` folder, `index.css`, `OFL-Michroma.txt` and `OFL-M-PLUS-2.txt` to the same place. The stylesheet finds the fonts in `fonts/` beside it. The `preload` line is optional: it starts the Bold download early for a title near the top of the page.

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

A browser downloads a weight only when the page uses it. The stylesheet sets `font-display: swap`, so your fallback font shows until Microma JP arrives.

If the fonts are on a different address from the page, that server must send the `Access-Control-Allow-Origin` header.
