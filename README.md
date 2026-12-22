# Microma JP

[![Latest GitHub release](https://img.shields.io/github/v/release/johnmorrisdotca/michroma-jp?label=release)](https://github.com/johnmorrisdotca/michroma-jp/releases/latest)
[![Build checks](https://github.com/johnmorrisdotca/michroma-jp/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/johnmorrisdotca/michroma-jp/actions/workflows/ci.yml)
[![SIL Open Font License 1.1](https://img.shields.io/badge/license-OFL--1.1-176555)](NOTICE.md)

Microma JP is a wide display typeface for ship names, hull markings and planetary labels. It pairs Michroma’s Latin letters with proportional hiragana and katakana.

Microma JP は、船名や船体の表記、惑星名に使える横長のディスプレイ書体です。Michroma の欧文に、文字ごとに幅を調整したひらがなとカタカナを組み合わせています。

**[Bilingual demo and downloads / デモとダウンロード](https://github.com/johnmorrisdotca/michroma-jp/releases/tag/v1.6.0)**

**[Download both weights / 両ウェイトをダウンロード](https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.6.0/Microma-JP-1.6.0.zip)**

**Regular · 1.6.0** &nbsp; **Bold · 1.6.0** &nbsp; [Bold glyphs / 太字の全字形](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.0/docs/characters/bold/README.md)

**[Browse all 802 glyphs / 全字形一覧](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.0/docs/characters/README.md)** &nbsp; [Search 788 characters / 文字検索](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.6.0/docs/characters/index.csv)

[![Type tester with AKATSUKI and あかつき in Bold and Regular](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.0/docs/specimen.png)](examples/README.md)

## Try it / 試し書き

[![Microma JP on the hull of ISV Kaminari, SPX-207](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.0/docs/fleet.png)](examples/fleet.html)

Try `examples/fleet.html` to switch ships and compare the two weights on a hull. 船体に表示する船名と太さを切り替えられます。

Open `index.html` in the extracted ZIP for the English and Japanese type tester. Try **Mixed Japanese** to see which characters use a fallback font. Set the size, weight and letter spacing, then select **Copy CSS**. Use `examples/index.html` for a side-by-side comparison. Type your own text, compare the two weights, and try light or dark backgrounds. [See the examples and code](examples/README.md) for a boarding pass, a Tokyo clock and a ship marking.

ZIP を展開し、`index.html` を開いてください。「漢字とかな」を選ぶと代替フォントの文字がわかります。太さ・サイズ・字間を調整し、「CSS をコピー」を押してください。`examples/index.html` では両ウェイトを並べて確認できます。お好きな文字を入力し、太さ・字間・背景色を変えて比較できます。[使用例とコード](examples/README.md)には搭乗券、東京の時計、船名の表示例があります。

| Style | CSS weight | Web | Desktop |
| --- | --- | --- | --- |
| Regular | 400 | [WOFF2](fonts/MicromaJP-Regular.woff2) | [TTF](fonts/MicromaJP-Regular.ttf) |
| Bold | 700 | [WOFF2](fonts/MicromaJP-Bold.woff2) | [TTF](fonts/MicromaJP-Bold.ttf) |

[Full specimen / 書体見本](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.0/docs/examples.png) · [Compare weights / 太さの比較](studies/bold/README.md) · [Changelog / 変更履歴](CHANGELOG.md)

## Desktop / デスクトップ

Download **[MicromaJP-Regular.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.0/fonts/MicromaJP-Regular.ttf)**. Install [MicromaJP-Bold.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.0/fonts/MicromaJP-Bold.ttf) alongside Regular to use both weights under **Microma JP**.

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
npm install https://codeload.github.com/johnmorrisdotca/michroma-jp/tar.gz/refs/tags/v1.6.0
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
