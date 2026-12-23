<p align="center"><a href="https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.6.1/Microma-JP-1.6.1.zip"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/images/thumbnail-dark.png"><img src="https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/images/thumbnail.png" alt="Microma JP in Latin letters and kana" width="1200"></picture></a></p>

<h1 align="center">Microma JP <sub>ミクロマ</sub></h1>

<p align="center"><strong>A wide display face for ship names, planetary labels and flight numbers in Latin and kana.</strong><br>
船名、惑星名、便名に使える横長の欧文・かな書体です。</p>

<p align="center">A typeface for <strong>Space Program X (SPX)</strong> · <a href="https://github.com/johnmorrisdotca/wakusei-planets">Wakusei Planets</a> · <a href="https://github.com/johnmorrisdotca/hoshi-stars">Hoshi Stars</a> · <a href="https://github.com/johnmorrisdotca/chikyu-earth">Chikyu Earth</a> · <a href="https://github.com/johnmorrisdotca/uchusen-rockets">Uchusen Rockets</a></p>

<p align="center">
  <a href="https://github.com/johnmorrisdotca/michroma-jp/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/johnmorrisdotca/michroma-jp/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="./NOTICE.md"><img alt="SIL Open Font License 1.1" src="https://img.shields.io/badge/licence-OFL_1.1-2f5d4a"></a>
  <img alt="TTF and WOFF2" src="https://img.shields.io/badge/fonts-TTF_%2B_WOFF2-3178c6">
</p>

<p align="center"><a href="https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.6.1/Microma-JP-1.6.1.zip"><strong>Download the demo →</strong></a> · <a href="./examples/README.md">Examples</a> · <a href="https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.6.1/Microma-JP-1.6.1-characters.pdf">Character book</a> · <a href="./CHANGELOG.md">Changes</a></p>

Extract the ZIP and open `index.html` in English or Japanese. Type a name, change the weight, or search for a character. Open `examples/fleet.html` to rotate the original ISV Kaminari and compare the lettering on its fuel tank. Everything runs locally.

ZIP を展開し、`index.html` で試し書きや文字検索ができます。`examples/fleet.html` では初期設計の加美鳴を回転させて、燃料タンクの文字を比較できます。

<p align="center"><img src="https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/fleet.png" alt="ISV Kaminari, SPX-207, on the original ship’s No. 1 tank" width="625"> <img src="https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/images/planet.png" alt="Jupiter and もくせい painted around a rotating globe" width="420"></p>

<p align="center"><sub>Jupiter map: <a href="https://sketchfab.com/3d-models/jupiter-6380860bdb4247b98b30643615c3afab">“Jupiter”</a> by <a href="https://sketchfab.com/Nestaeric">Nestaeric</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, resized, with the name painted on. <a href="./NOTICE.md#3d-example">All map credits</a>.<br>
木星の地図は Nestaeric の「Jupiter」（CC BY 4.0）です。大きさを変え、惑星名を描き加えています。<a href="./NOTICE.md#3d-example">すべての地図の出典</a>。</sub></p>

## Who it is for

- **Designers** can install both weights and compare the open counters and short stroke endings on the [character sheets](docs/characters/README.md).
- **Web developers** can load a single weight from a local WOFF2 file. The stylesheets have no runtime dependencies.
- **Japanese learners** can compare ば and ぱ, or check which characters in a sentence need a fallback font.

## Try it / 試し書き

**Regular · 1.6.1** &nbsp; **Bold · 1.6.1** &nbsp; [Bold glyphs / 太字の全字形](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.1/docs/characters/bold/README.md)

**[Browse all 802 glyphs / 全字形一覧](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.1/docs/characters/README.md)** &nbsp; [Search 788 characters / 文字検索](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.1/docs/characters/index.csv)

[![Type tester with AKATSUKI and あかつき in Bold and Regular](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/specimen.png)](examples/README.md)

Open `index.html` in the extracted ZIP for the English and Japanese type tester. Try **Mixed Japanese** to see which characters use a fallback font. Set the size, weight and letter spacing, then select **Copy CSS**. Use `examples/index.html` for a side-by-side comparison. Type your own text, compare the two weights, and try light or dark backgrounds. [See the examples and code](examples/README.md) for a boarding pass, a Tokyo clock and a ship marking.

ZIP を展開し、`index.html` を開いてください。「漢字とかな」を選ぶと代替フォントの文字がわかります。太さ・サイズ・字間を調整し、「CSS をコピー」を押してください。`examples/index.html` では両ウェイトを並べて確認できます。お好きな文字を入力し、太さ・字間・背景色を変えて比較できます。[使用例とコード](examples/README.md)には搭乗券、東京の時計、船名の表示例があります。

| Style | CSS weight | Web | Desktop |
| --- | --- | --- | --- |
| Regular | 400 | [WOFF2](fonts/MicromaJP-Regular.woff2) | [TTF](fonts/MicromaJP-Regular.ttf) |
| Bold | 700 | [WOFF2](fonts/MicromaJP-Bold.woff2) | [TTF](fonts/MicromaJP-Bold.ttf) |

[Full specimen / 書体見本](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/examples.png) · [Compare weights / 太さの比較](studies/bold/README.md) · [Changelog / 変更履歴](CHANGELOG.md)

## Desktop / デスクトップ

Download **[MicromaJP-Regular.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/fonts/MicromaJP-Regular.ttf)**. Install [MicromaJP-Bold.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/fonts/MicromaJP-Bold.ttf) alongside Regular to use both weights under **Microma JP**.

両方の TTF ファイルをインストールし、アプリのフォント一覧で **Microma JP** の Regular または Bold を選んでください。

## Web / ウェブ

Copy [index.css](index.css) and the [fonts](fonts/) folder together. Link the stylesheet from your page and use the family name in your CSS. See the [working example](examples/ship.html).

[index.css](index.css) と [fonts](fonts/) フォルダーを同じ階層に置きます。ページからスタイルシートを読み込み、CSS でフォント名を指定してください。[使用例](examples/ship.html)もあります。

```html
<link rel="stylesheet" href="./index.css">
```

```css
.ship-name {
  font-family: "Microma JP", sans-serif;
  font-weight: 700;
}
```

## npm and bundlers / パッケージで使う

Install the package from the GitHub tag, then import the stylesheet once in your app. [React, individual weight imports and Japanese fallback examples](examples/README.md).

GitHub リリースからインストールし、アプリのエントリーファイルでスタイルシートを一度読み込んでください。[React、太さごとの読み込み、漢字用フォントの例](examples/README.md)もあります。

```sh
npm install https://codeload.github.com/johnmorrisdotca/michroma-jp/tar.gz/refs/tags/v1.6.1
```

```js
import "@johnmorrisdotca/michroma-jp";
```

## TypeScript and font data / 型定義とフォント情報

The root, `index.css`, `400.css` and `700.css` exports have type declarations. No wildcard CSS declaration is needed with TypeScript’s bundler resolution and `noUncheckedSideEffectImports`.

```js
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };
import unicode from "@johnmorrisdotca/michroma-jp/unicode.json" with { type: "json" };

console.log(metadata.weights);          // [400, 700]
console.log(metadata.files[700].woff2); // path and byte count
console.log(unicode.all);               // CSS Unicode ranges
```

[metadata.json](metadata.json) lists weights, formats, sizes and licence. [unicode.json](unicode.json) covers every mapped character, including combining marks. The demo uses the same character map to flag fallback text.

CSS の読み込み用の型定義を同梱しています。各ウェイトの容量とライセンスは `metadata.json`、収録文字の Unicode 範囲は `unicode.json` で確認できます。

[Next.js, Tailwind CSS, preloading and fallback fonts / 実装例](examples/README.md)

## Character coverage / 収録文字

Latin letters, numerals, hiragana, katakana, small kana, voiced and semi-voiced forms, halfwidth katakana, Ainu phonetic extensions and Japanese punctuation. Use a Japanese fallback font for kanji.

欧文、数字、ひらがな、カタカナ、小書き仮名、濁音・半濁音、半角カタカナ、アイヌ語用の仮名、和文約物を収録しています。漢字には別の日本語フォントを併用してください。

## Build / ビルド

See [Contributing](CONTRIBUTING.md) for the Python 3.12 build, package checks and version policy.

Python 3.12 でのビルド方法、パッケージの検証手順、バージョン規則は [開発ガイド](CONTRIBUTING.md) をご覧ください。

## Licence / ライセンス

Microma JP is distributed under the SIL Open Font License 1.1. Include both notices when redistributing the font. See [font sources](NOTICE.md).

Microma JP のライセンスは SIL Open Font License 1.1 です。再配布時には、次の二つの文書を同梱してください。[フォントの出典](NOTICE.md)もご覧ください。

- [Michroma](OFL-Michroma.txt) © 2011 The Michroma Project Authors
- [M PLUS 2](OFL-M-PLUS-2.txt) © 2021 The M+ FONTS Project Authors

## Accessibility

The 3D example needs WebGL. Drag to turn the view or use the arrow keys with the scene focused. Space pauses motion. The demo respects reduced motion and pauses when the tab is hidden. The type tester and the printable character book work without WebGL.

## The family

[Uchusen Rockets](https://github.com/johnmorrisdotca/uchusen-rockets) uses Microma JP for fleet markings. [Wakusei Planets](https://github.com/johnmorrisdotca/wakusei-planets) and [Chikyu Earth](https://github.com/johnmorrisdotca/chikyu-earth) use it for globe labels. [Hoshi Stars](https://github.com/johnmorrisdotca/hoshi-stars) uses it for sky labels. The demo shares its controls with [Kazoku UI](https://github.com/johnmorrisdotca/kazoku-ui).
