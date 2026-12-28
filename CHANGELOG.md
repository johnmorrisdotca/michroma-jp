# Changelog / 変更履歴

## [Unreleased]

## [1.8.1] - 2026-12-28

- The demo and the docs site have the family's new header, tabs, buttons and footer, from Kazoku UI 2.1. / デモとドキュメントサイトのヘッダー、タブ、ボタン、フッターを、Kazoku UI 2.1 の新しいものにしました。

## [1.8.0] - 2026-12-28

- On the demo page, characters are found by their sound (`ka`, `shi` or `si`), their name (`dollar`, `small tsu`) or what they are called in Japanese (`kyuu` for 9, `yuuro` for €), as well as by the character or its code. After a slip the search offers the nearest words: `dolar` gives `dollar`.
- The demo page's character map has a size control, compares any two characters side by side in either weight, and opens on the full screen, as the type tester does.
- The demo page and the guide say how to install the font on macOS, Windows and Linux.
- デモのページで、読み（`ka`、`shi`、`si`）、英語の名前（`dollar`、`small tsu`）、日本語の呼び名（9 は `kyuu`、€ は `yuuro`）でも文字を探せるようになりました。打ち間違えると、近い言葉を候補に出します（`dolar` なら `dollar`）。
- デモのページの文字一覧で、文字の大きさを変えたり、好きな2文字を標準か太字で並べて比べたりできるようになりました。一覧も試し打ちも、全画面で見られます。
- macOS、Windows、Linux へのインストールのしかたを、デモのページとガイドに載せました。

- Added a demo site with a builder, an embed page and a documentation site in English and Japanese, and copy-paste examples that are tested for a CDN, ES modules, TypeScript, React, Vue, Svelte, Angular, Vite, webpack and an iframe. The font files are unchanged.
- デモサイトを追加しました。文字組みツール、埋め込みページ、英語と日本語のドキュメントがあります。CDN、ES モジュール、TypeScript、React、Vue、Svelte、Angular、Vite、webpack、iframe の、そのまま使えてテストもしている使用例も追加しました。フォントファイルは変えていません。

- Your own words can be saved as PNG, SVG or PDF, from the two lines of type on the demo and from the builder. The letters in SVG and PDF files are outlines, so they open without the font, and the paper can be transparent.
- 好きな言葉を PNG、SVG、PDF で保存できるようになりました。デモの2行の文字からも、文字組みツールからも保存できます。SVG と PDF の文字は輪郭データなので、フォントがなくても開けます。背景を透明にすることもできます。

- Published the package on npm as `@johnmorrisdotca/michroma-jp`. Later versions are published by the release workflow when a version tag is pushed.
- npm で `@johnmorrisdotca/michroma-jp` として公開しました。今後のバージョンは、バージョンのタグを push するとリリース用のワークフローが公開します。

## [1.7.0] - 2026-12-23

- The halfwidth full stop (U+FF61) is a true circle, the halfwidth comma (U+FF64) has the shape of one stroke of the voiced mark, and the halfwidth middle dot (U+FF65) is as wide as it is tall, in both weights. No other shape and no spacing changed. / 半角の句点（U+FF61）を正円に、読点（U+FF64）を濁点の1画と同じ形に、中黒（U+FF65）を高さと幅が同じになるように直しました。2つのウェイトとも同じように直しています。ほかの字形に変更はなく、字幅はすべてそのままです。
- The fleet example shows Jupiter, Mars and Neptune with maps from Wakusei Planets in place of drawn illustrations. Jupiter is NASA's Cassini map. The maps have their own licences, listed in NOTICE.md. / 船体の使用例で、木星・火星・海王星の表示を、コードで描いた絵から Wakusei Planets の地図に替えました。木星の地図は、NASA の探査機カッシーニが撮った画像をもとにしたものです。地図のライセンスはフォントとは別で、NOTICE.md に書いています。

## [1.6.1] - 2026-12-22

- Corrected the fleet example with the original Kaminari model from Uchusen Rockets. Rotate the ship, inspect tank 01 or compare the two weights on Jupiter, Mars and Neptune. Added light and dark README previews. Font shapes and spacing are unchanged.
- 船体の使用例を Uchusen Rockets の加美鳴の初期設計に修正しました。船体や燃料タンク、木星・火星・海王星を回転させ、二つの太さを比較できます。README に明暗両方の見本を追加しました。字形と字幅に変更はありません。

## [1.6.0] - 2026-12-22

- Added a bilingual demo with a type tester, a searchable character grid and font downloads.
- 書体を試したり、収録文字を検索したり、フォントをダウンロードしたりできる英語と日本語のデモを追加しました。

- Added an interactive hull lettering example using the SPX fleet names and registries from Uchusen Rockets.
- Uchusen Rockets の船名と登録番号を使い、SPX の船体で太さを比較できる使用例を追加しました。

- Added fallback warnings, kana mark samples, letter spacing and CSS copying to the offline demo. Added Next.js, Tailwind CSS and preloading examples.
- オフラインのデモに代替フォントの表示、濁点・半濁点の見本、字間の調整、CSS のコピーを追加しました。Next.js、Tailwind CSS、先読みの使用例も追加しました。

- Added TypeScript declarations for all four stylesheet imports, plus metadata.json and unicode.json for both weights. Moved large sample images out of the npm archive. The 1.5.0 outlines, spacing and character coverage are unchanged.
- CSS の型定義と両ウェイトのフォント情報・Unicode 範囲を追加し、npm パッケージから見本画像を除いて軽量化しました。字形、字幅、収録文字は 1.5.0 と同じです。

## [1.5.0] - 2026-12-22

- Added Microma JP Bold (700) for all 788 characters and 802 glyphs in Regular, with desktop and web fonts, CSS and character sheets.
- Regular と同じ 788 文字・802 字形を収録した Microma JP Bold（700）を追加しました。デスクトップ用・ウェブ用フォント、CSS、全字形一覧を用意しました。

- Made the handakuten round in both weights. It now matches the height and centre of the dakuten on ぱぴぷぺぽ and パピプペポ. Updated the combining, spacing, halfwidth and Ainu forms too.
- 両ウェイトの半濁点を正円にし、ぱぴぷぺぽ・パピプペポで濁点と高さと中心を揃えました。結合文字、単独の記号、半角カナ、アイヌ語用の小書きカナにも反映しました。

## [1.4.0] - 2026-12-20

- Added a capital ẞ and restored the double grave accents on Ȁ ȁ Ȅ ȅ Ȉ ȉ Ȍ ȍ Ȑ ȑ Ȕ ȕ. Adjusted the spacing of ẞ, Ȉ and ȉ.
- 大文字の ẞ を作成し、Ȁ ȁ Ȅ ȅ Ȉ ȉ Ȍ ȍ Ȑ ȑ Ȕ ȕ のダブルグレイヴを復元しました。ẞ・Ȉ・ȉ の字幅も調整しました。

- Added a [character reference](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.4.0/docs/characters/README.md) and a searchable index of the font’s characters.
- [全字形一覧](https://github.com/johnmorrisdotca/michroma-jp/blob/v1.4.0/docs/characters/README.md)と検索用の文字リストを追加しました。

## [1.3.0] - 2026-12-20

- Matched kana turns to the lowercase j, g and t in Michroma. Shortened the feet of け, か, カ and オ, including the related voiced and small forms.
- Shortened the bars of さ and き, rounded the upper corner of セ and centered the stem of モ. The width of モ now matches ニ and エ.

- 仮名の曲がりを Michroma の小文字 j、g、t に合わせ、け・か・カ・オとその濁音・小書きの字形の折り返しを短くしました。
- さ・きの横画を短くし、セの右上の角を丸めました。モの縦画を中央に置き、字幅をニ・エとそろえました。

## [1.2.0] - 2026-12-20

- Separated the strokes of り, simplified the ends of い and ふ, and adjusted the spacing of voiced kana. Each marked form shares its base glyph.
- りの二画を離し、い・ふの画の終わりを簡素にしました。濁音・半濁音の字間を調整し、清音と同じ字形に濁点・半濁点を付けるようにしました。

## [1.1.0] - 2026-12-20

- Added hiragana, katakana and Japanese punctuation to Michroma. Released the desktop and web fonts.
- Michroma にひらがな、カタカナ、和文約物を追加しました。デスクトップ用とウェブ用のフォントを公開しました。

[1.8.1]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.8.1
[1.8.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.8.0
[1.7.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.7.0
[1.6.1]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.6.1
[1.6.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.6.0
[1.5.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.5.0
[1.4.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.4.0
[1.3.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.3.0
[1.2.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.2.0
[1.1.0]: https://github.com/johnmorrisdotca/michroma-jp/tree/v1.1.0
