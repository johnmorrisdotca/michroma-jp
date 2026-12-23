---
title: Embed it with an iframe
section: how-to
order: 7
description: Show a line set in Microma JP on any page with one iframe and no script.
---

The demo site has a page made to be framed, `embed.html`. It draws the text in its address, so your own page needs no font files and no script.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP in an iframe</title>
  </head>
  <body>
    <iframe
      src="https://johnmorrisdotca.github.io/michroma-jp/embed.html?text=HORIZON%20%E3%83%9B%E3%83%A9%E3%82%A4%E3%82%BA%E3%83%B3&weight=700&size=40&spacing=20&ink=101d29&paper=fffdf5"
      title="HORIZON, set in Microma JP"
      width="640"
      height="160"
      loading="lazy"
      style="border: 0"
    ></iframe>
  </body>
</html>
```

## What the address can say

| Parameter | What it sets |
|---|---|
| `text` | The words to show |
| `weight` | `400` for Regular or `700` for Bold |
| `size` | The size of the letters in pixels, from 8 to 400 |
| `spacing` | Extra space between letters, in thousandths of the type size, from -50 to 500 |
| `ink` | The colour of the letters, as six hex digits with no `#` |
| `paper` | The colour behind them, the same way. Without it the background is clear |
| `lang` | `en` or `ja`, the language of the credit line under the words |

Encode the text as in any address: a space is `%20`. The text can be up to 500 characters.

Give the iframe a `title` that says what the words are, so that a screen reader can announce it.
