---
title: Setting type
section: how-to
order: 1
description: Choose a weight, give kanji a fallback font, and stop the browser faking a weight.
---

Microma JP is a wide display font. It suits short lines such as names and labels, more than long paragraphs.

## Kanji and other missing characters

The font covers Latin letters, numerals, hiragana, katakana and Japanese punctuation. Name a Japanese font after it for kanji. These fallbacks use fonts that are already on the reader's device.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP with a font for kanji</title>
    <link rel="stylesheet" href="./index.css">
    <style>
      .departure {
        font-family: "Microma JP", "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
        font-synthesis: none;
        font-size: 2rem;
      }
      h1.departure { font-weight: 700; }
      p.departure { font-weight: 400; }
    </style>
  </head>
  <body>
    <h1 class="departure" lang="ja">HOKUTO ほくと</h1>
    <p class="departure" lang="ja">東京から さっぽろへ</p>
  </body>
</html>
```

## Two weights

Regular is `400` and Bold is `700`. Both share the family name. Set `font-synthesis: none` so that the browser does not fake an italic or another weight.

## Loading the first heading

If the first heading on screen is Bold, you can preload that one file, as in [the example for your own server](html-and-cdn.md#from-your-own-server). The address must match the one in the stylesheet, including anything your bundler adds to it.
