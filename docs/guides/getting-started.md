---
title: Getting started
section: tutorial
order: 1
description: Put Microma JP on a web page in a few minutes, in both weights.
---

Microma JP is a wide display font for ship names, hull markings, planet labels and flight numbers, in Regular 400 and Bold 700. It extends Michroma with hiragana, katakana and Japanese punctuation. It has no kanji. It is free for personal and commercial work ([licence](licence.md)).

## A page with a ship name

Save this as `microma.html` and open it. The `link` tag loads both weights from the jsDelivr CDN. Nothing is installed.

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

## Where to go next

- [Try your own words](https://johnmorrisdotca.github.io/michroma-jp/) on the demo and save them as PNG, SVG or PDF, or set the spacing, lines and colours in the [builder](https://johnmorrisdotca.github.io/michroma-jp/builder.html).
- [Download the fonts](downloads.md) and [use them on a computer](desktop.md).
- Load them from [your own server or a CDN](html-and-cdn.md), a [bundler](bundlers.md) or a [framework](frameworks.md).
- For spacing, sizes and kanji, see [setting type](setting-type.md).
