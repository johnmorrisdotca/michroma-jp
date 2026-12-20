# Microma JP

**1.202 · Review build** for wide ship names and planetary labels. The font pairs Michroma’s original Latin with proportional kana adapted from M PLUS 2.

[Six-page comparison](docs/review/recovered-kana.pdf) · [Compact ticks alone](docs/review/compact-dakuten.png) · [1.100 specimen](docs/examples.png)

![1.100 and 1.202 at matching sizes, including marks, short hooks and katakana endings](docs/review/recovered-kana.png)

## Review decisions

| Area | What to inspect |
| --- | --- |
| Paired ticks | The 1.110 checkpoint restores the smaller ticks on 51 glyphs and retains every advance width from the 1.100 loop proof. |
| Shared bases | In 1.202, all 58 marked kana reuse the unshifted base and a separate mark. Compare はばぱ, ほぼぽ, ハバパ and ホボポ. Widths adjust for 56 of these forms to accommodate the full-size bases and marks. |
| Hiragana | り has two separate strokes. ふ has a detached top stroke. いぃきこにさた keep their curved strokes with the small returns removed. The flat-bottomed 1.200 experiment is excluded. |
| Katakana | カ and ホ end cleanly. オ uses the shorter turn. Page 3 of the PDF shows the straight alternative for comparison. |
| Preserved | し and れ keep their original endings. The seven loop forms なぬねはほまよ match the 1.100 loop proof. ニ and ミ retain their different angles. |
| Still open | Review the narrow right margin of ぬ, the ending on オ and whether to shorten any of かせむもん. These five endings stay as in 1.100. |

## The font

- [fonts/MicromaJP-Regular.woff2](fonts/MicromaJP-Regular.woff2) for web pages (44 KB).
- [fonts/MicromaJP-Regular.ttf](fonts/MicromaJP-Regular.ttf) for everything else (97 KB).

The family name is `Microma JP`.

```css
@font-face {
  font-family: "Microma JP";
  src: url("MicromaJP-Regular.woff2") format("woff2");
  font-display: swap;
}
```

## What is in it

- **Latin letters, numbers and signs** · Michroma's own, unchanged. Text set in Michroma looks the same in Microma JP.
- **Hiragana and katakana** · adapted from M PLUS 2, widened and weighted to sit with Michroma's capitals, with voiced and small kana.
- **Custom outlines** include ロ, コ, ヨ, ハ, エ and the middle dot, and the loops of ぬ and ね ([the loop proof](docs/review/seven-loops.pdf)).
- **No kanji.** Give a second font for those.

## Rebuild

Use a Python 3.12 virtual environment. The build downloads the two pinned source fonts on first use and checks their SHA-256 hashes.

```sh
python -m pip install -r requirements.txt
python scripts/build_font.py --output fonts/MicromaJP-Regular.ttf
python -m fontTools.ttLib.woff2 compress -o fonts/MicromaJP-Regular.woff2 fonts/MicromaJP-Regular.ttf
python scripts/check_review.py
```

To compare against the exact 1.100 file on main when this work began, run the following from the repository root.

```sh
git show 372b9c1:fonts/MicromaJP-Regular.ttf > .font-sources/loops.ttf
python scripts/check_review.py --baseline .font-sources/loops.ttf
```

Use `--ticks-only --output .font-sources/ticks.ttf` with the build script to reproduce the 1.110 checkpoint. Use `--original --output .font-sources/original.ttf` for the initial 1.100 before the two loop revisions.

## Sources and licence

SIL Open Font License 1.1. Keep both notices with the font.

- [Michroma](OFL-Michroma.txt), Copyright 2011 The Michroma Project Authors
- [M PLUS 2](OFL-M-PLUS-2.txt), Copyright 2021 The M+ FONTS Project Authors
