# Font sources / フォントの出典

Microma JP combines two fonts distributed under the SIL Open Font License 1.1.
Include both notices with the TTF and WOFF2 files.

Microma JP は SIL Open Font License 1.1 の下で配布されている二つのフォントをもとにしています。
TTF・WOFF2 ファイルを再配布する際は、以下の二つのライセンス文書を同梱してください。

1. [Michroma](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/michroma) · Copyright 2011 The Michroma Project Authors · [OFL-Michroma.txt](OFL-Michroma.txt)

   Microma JP uses Michroma’s Latin letters and adapts several lowercase curves for kana. It draws a capital ẞ from ß and B, and uses Michroma’s grave accent in twelve double-grave letters.

   欧文には Michroma を使用し、一部の仮名には欧文小文字の曲線を取り入れています。大文字の ẞ は ß と B をもとに作成し、ダブルグレイヴを持つ 12 文字には Michroma のグレイヴを使っています。

2. [M PLUS 2](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/mplus2) · Copyright 2021 The M+ FONTS Project Authors · [OFL-M-PLUS-2.txt](OFL-M-PLUS-2.txt)

   The build adapts kana and Japanese punctuation from weight 425 for Regular and 725 for Bold. It changes proportions, stroke endings, spacing and the placement of voicing marks.

   Regular にはウェイト425、Bold にはウェイト725の仮名と和文約物をもとに、縦横の比率、画の終わり、字間、濁点・半濁点の位置を調整しています。

## 3D example

The ship geometry in `examples/kaminari.js` comes from [Uchusen Rockets 0.43.0](https://www.npmjs.com/package/@johnmorrisdotca/uchusen-rockets/v/0.43.0), copyright 2026 John Morris. The data file includes the MIT licence. The tank is from the original Kaminari. The ship overview omits small details.

The planet maps in `examples/planets.js` come from Wakusei Planets: Mars and Neptune from [1.5.0](https://www.npmjs.com/package/@johnmorrisdotca/wakusei-planets/v/1.5.0), Jupiter from [0.16.0](https://www.npmjs.com/package/@johnmorrisdotca/wakusei-planets/v/0.16.0). They are not under the font's SIL Open Font License. They are resized (Mars is also colour graded), and the example paints names over them.

`examples/planets.js` の惑星地図は Wakusei Planets のものです。火星と海王星は 1.5.0、木星は 0.16.0 から取りました。フォントの SIL Open Font License は、これらの地図には適用されません。地図は大きさを変え（火星は色も調整）、使用例では地図の上に惑星名を描いています。

| Map | Licence | Credit |
| --- | --- | --- |
| Jupiter | Public domain | NASA/JPL/Space Science Institute, [Cassini cylindrical map PIA07782](https://commons.wikimedia.org/wiki/File:Jupiter_Cylindrical_Map_-_Dec_2000_PIA07782.jpg) |
| Mars | Public domain | NASA / Jet Propulsion Lab / USGS |
| Neptune | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [Solar System Scope](https://www.solarsystemscope.com/textures/) |
