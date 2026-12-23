---
title: Limits and support
section: troubleshooting
order: 1
description: What Microma JP does not do, common problems and where to ask.
---

## Limits

- **No kanji.** Name a Japanese font after Microma JP.
- **Two weights**, Regular and Bold. No italic and no variable font.
- **Display use.** It is made for short lines more than for long paragraphs.

## It shows another font

- Check that the stylesheet address opens, and that the `fonts/` folder is beside `index.css`.
- Write the family as `"Microma JP"`, with quotes.
- Fonts from another address need the `Access-Control-Allow-Origin` header.
- A canvas needs the font [loaded first](bundlers.md#an-es-module-and-a-canvas).

## One character looks different

It may not be in Microma JP, so another font drew it. See [the characters covered](characters.md).

## Bold looks smeared

The Bold file is not loaded and the program is faking it. Install both files, or use `index.css` or `700.css`.

## Ask or report

Open an [issue on GitHub](https://github.com/johnmorrisdotca/michroma-jp/issues). Say the character, the weight, the program or browser, and add a picture. For security reports see [SECURITY.md](../../SECURITY.md).
