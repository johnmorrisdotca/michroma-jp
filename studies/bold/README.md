# Microma JP Bold study

Regular (400) and Bold (700) are shown at the same size. The Bold drawings
keep the height of Regular's capitals and add a little width for the heavier
strokes. Compare the space inside **O** and **a**, the loop of **は** and the
voicing marks on **ズ** and **ぶ**.

![HORIZON and ホライズン in Regular and Bold](horizon.png)

![Hayabusa and はやぶさ in Regular and Bold](hayabusa.png)

## Try the sample

The [desktop font](MicromaJPStudy-Bold.ttf) and [web font](MicromaJPStudy-Bold.woff2)
use the family name **Microma JP Study**. Coverage is limited to the letters in
these two samples, space, the unvoiced bases ス and ふ and the combining voicing
mark. Other characters may fall back to another font.

These files are separate from the Microma JP package. Keep both licence notices
with copies of the fonts, [Michroma](../../OFL-Michroma.txt) and
[M PLUS 2](../../OFL-M-PLUS-2.txt).

## Continue the study

Edit the advances and quadratic contours in [outlines.py](outlines.py).
[build.py](build.py) assembles the voiced kana, checks both font formats
and draws the proofs against Microma JP Regular 1.4.0.

With Python 3.12, the repository requirements and Inkscape on the path, run
the following from the repository root.

```sh
python studies/bold/build.py
```

Review the files in `studies/bold/dist/` before copying the two fonts and
two PNGs back into `studies/bold/`.
