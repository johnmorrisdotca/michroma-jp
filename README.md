# Microma JP

Michroma, the wide geometric display face, with hiragana, katakana and Japanese punctuation that sit beside it. Version 1.110 · Review build.

![Original and compact dakuten at equal sizes](docs/review/compact-dakuten.png)

The 1.110 review changes only the paired ticks on 51 glyphs. It keeps the 1.100 loop revisions and all advance widths. [Earlier 1.100 specimen](docs/examples.png)

## The font

- [fonts/MicromaJP-Regular.woff2](fonts/MicromaJP-Regular.woff2) for web pages (46 KB).
- [fonts/MicromaJP-Regular.ttf](fonts/MicromaJP-Regular.ttf) for everything else (106 KB).

The family name is `Microma JP`.

```css
@font-face {
  font-family: "Microma JP";
  src: url("MicromaJP-Regular.woff2") format("woff2");
  font-display: swap;
}
```

## What is in it

- **Latin letters, numbers and signs:** Michroma's own, unchanged. Text set in Michroma looks the same in Microma JP.
- **Hiragana and katakana:** adapted from M PLUS 2, widened and weighted to sit with Michroma's capitals, with voiced and small kana.
- **Redrawn for this font:** ロ, コ, ヨ, ハ, エ and the middle dot, and the loops of ぬ and ね ([the loop proof](docs/review/seven-loops.pdf)).
- **No kanji.** Give a second font for those.

## Rebuild

In a Python virtual environment. The script downloads the two pinned source fonts on first use and checks their SHA-256 hashes; the result is the committed font, byte for byte.

```sh
python -m pip install -r requirements.txt
python scripts/build_font.py --output fonts/MicromaJP-Regular.ttf
python -m fontTools.ttLib.woff2 compress -o fonts/MicromaJP-Regular.woff2 fonts/MicromaJP-Regular.ttf
```

## Sources and licence

SIL Open Font License 1.1. Keep both notices with the font.

- [Michroma](OFL-Michroma.txt), Copyright 2011 The Michroma Project Authors
- [M PLUS 2](OFL-M-PLUS-2.txt), Copyright 2021 The M+ FONTS Project Authors
