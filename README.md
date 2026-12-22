# Microma JP

Microma JP is a wide display typeface for ship names, hull markings and planetary labels. It pairs Michroma’s Latin letters with proportional hiragana and katakana.

Microma JP は、船名や船体の表記、惑星名に使える横長のディスプレイ書体です。Michroma の欧文に、文字ごとに幅を調整したひらがなとカタカナを組み合わせています。

**[Try Microma JP in the demo / デモで Microma JP を試す](https://johnmorrisdotca.github.io/michroma-jp/)**

**[Download both weights / 両ウェイトをダウンロード](https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.5.0/Microma-JP-1.5.0.zip)**

**Regular · 1.5.0** &nbsp; [TTF](fonts/MicromaJP-Regular.ttf) &nbsp; [WOFF2](fonts/MicromaJP-Regular.woff2) &nbsp; [Changelog / 変更履歴](CHANGELOG.md)

**Bold · 700** &nbsp; [TTF](fonts/MicromaJP-Bold.ttf) &nbsp; [WOFF2](fonts/MicromaJP-Bold.woff2) &nbsp; [All Bold glyphs / 太字の全字形](docs/characters/bold/README.md) &nbsp; [Compare weights / 太さの比較](studies/bold/README.md)

**[Browse all 802 glyphs / 全字形一覧](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.5.0/docs/characters/README.md)** &nbsp; [Search 788 characters / 文字検索](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.5.0/docs/characters/index.csv)

![Microma JP showing HORIZON and ホライズン, spacecraft names, Latin letters, numerals and kana](docs/examples.png)

## Desktop / デスクトップ

Download **[MicromaJP-Regular.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.5.0/fonts/MicromaJP-Regular.ttf)**. Install [MicromaJP-Bold.ttf](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.5.0/fonts/MicromaJP-Bold.ttf) alongside Regular to use both weights under **Microma JP**.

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
