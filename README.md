# Microma JP

Microma JP is a wide display typeface for ship names, hull markings and planetary labels. It pairs Latin lettering with proportional hiragana and katakana.

**Regular · 1.202** &nbsp; [Download TTF](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/main/fonts/MicromaJP-Regular.ttf) &nbsp; [Download WOFF2](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/main/fonts/MicromaJP-Regular.woff2)

![Microma JP showing HORIZON and ホライズン, spacecraft names, Latin letters, numerals and kana](docs/examples.png)

## Desktop

Open `MicromaJP-Regular.ttf` and select **Install**. Choose **Microma JP** in your application.

## Web

Place `MicromaJP-Regular.woff2` in a `fonts` folder alongside your stylesheet.

```css
@font-face {
  font-family: "Microma JP";
  src: url("./fonts/MicromaJP-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

.ship-name {
  font-family: "Microma JP", sans-serif;
}
```

## Character coverage

The font includes Latin letters, numerals, hiragana, katakana, small kana, voiced and semi-voiced forms, halfwidth katakana, Ainu phonetic extensions and Japanese punctuation. Use a Japanese fallback font for kanji.

## Build

Run these commands from the repository root in a Python 3.12 virtual environment. The build downloads and verifies the source fonts on first use.

```sh
python -m pip install -r requirements.txt
python scripts/build_font.py --output fonts/MicromaJP-Regular.ttf
python -m fontTools.ttLib.woff2 compress -o fonts/MicromaJP-Regular.woff2 fonts/MicromaJP-Regular.ttf
python scripts/check_font.py
```

## Licence

Microma JP uses Michroma for Latin and adapts the kana from M PLUS 2. The font is distributed under the SIL Open Font License 1.1. Include both notices when redistributing the font.

- [Michroma](OFL-Michroma.txt) © 2011 The Michroma Project Authors
- [M PLUS 2](OFL-M-PLUS-2.txt) © 2021 The M+ FONTS Project Authors
