# Microma JP 1.100 · Seven-kana loop review

[Open the review font](MicromaJP-Regular.ttf) · [View the PDF proof](seven-loops.pdf)

![Seven kana at a common size, in order な ぬ ね は ほ ま よ](seven-loops.png)

This is a separate design reference awaiting visual review. Only **ぬ and ね** differ from the original Microma JP 1.100. The edits move existing outline points to bring the loop openings closer to は. All advance widths are unchanged. The wider ぬ leaves just 9 units on its right side, so check the gap before ね in the font as well as the loop shapes in the proof.

Both builds report the same family and version. Open the TTF directly to avoid loading a previously installed copy.

## Rebuild and compare

Run these commands here in a Python 3.12 virtual environment. The script downloads the two pinned source fonts on first use and checks their SHA-256 hashes.

```sh
python -m pip install -r requirements.txt
python build_font.py --output review.ttf
python build_font.py --original --output original.ttf
cmp review.ttf MicromaJP-Regular.ttf
```

The review adjustments are in `LOOP_POINTS` in [build_font.py](build_font.py). The `--original` option skips only that step.

## Sources and license

This reference uses Michroma for Latin and adapts M PLUS 2 for kana. It is separate from the repository’s original kana drawings. Keep both SIL Open Font License 1.1 notices with the font.

- [Michroma](OFL-Michroma.txt) © 2011 The Michroma Project Authors
- [M PLUS 2](OFL-M-PLUS-2.txt) © 2021 The M+ FONTS Project Authors
