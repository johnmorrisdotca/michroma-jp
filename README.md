# Michroma JP （仮称）

Michroma, the wide geometric display face, with original hiragana, katakana and
Japanese punctuation. The original Latin outlines and metrics are preserved.
Michroma の横長で幾何学的な欧文に、オリジナルのひらがな・カタカナ・和文約物を
加えたフォントです。既存の欧文字形とメトリクスは保持しています。

## Use / 使い方

Install the TrueType file from [fonts](fonts/) in your font manager.
Web projects with a CSS-aware bundler can import the package's stylesheet.

OS のフォント管理機能で [fonts](fonts/) の TrueType ファイルをインストールできます。
ウェブでは、CSS に対応するバンドラーからスタイルシートを読み込めます。

```ts
import "@johnmorrisdotca/michroma-jp/index.css";
```

```css
.ship-name {
  font-family: "Michroma JP", "M PLUS 1p", sans-serif;
}
```

Keep M PLUS 1p in the application's stack for kanji. The package scope is
Latin, the kana blocks specified below and Japanese punctuation. The working
font identity comes from [font.json](font.json). Set the final family name
there before building the release and confirm the npm package name with John.

漢字にはアプリ側で M PLUS 1p を引き続き指定してください。このパッケージの対応範囲は
欧文、下記のかな、和文約物です。リリース前に
[font.json](font.json) で正式なフォント名を設定し、npm パッケージ名を John と確認します。

## Drawing system / 作図方法

[scripts/kana.py](scripts/kana.py) stores original centerlines on a top-left
grid. Hiragana bowls and sweeps use straight runs joined by shoulders fitted
to the outer curves of Michroma's `O`, `D`, `R` and `S`. The corner extents are
measured along the two tangent axes. For example, the upper-right extents are
743 × 780 units in `O`, 743 × 748 in `D` and 692 × 438 in `R`. Compact counters
keep the same profile at a smaller scale. Both scripts use flat horizontal or
vertical cuts, including on diagonal strokes. The left stems of は, ほ, け and に
span the ink box at its left edge. The stem and lower bowl stay separate in
き and さ. The short left stroke of り and リ is separated from the full-height
right stroke, with a rounded shoulder in り and a square turn in リ. The pen
preserves the **192-unit** stem measured in `H` and `I` and the **160-unit**
crossbar in `H`.

[scripts/kana.py](scripts/kana.py) にオリジナルの中心線を左上原点のグリッドで
記述しています。ひらがなの曲線は直線部を持ち、Michroma の `O`、`D`、`R`、`S` の
外側の曲線に合わせています。右上の曲がりの接線方向の長さは、たとえば `O` が
743 × 780、`D` が 743 × 748、`R` が 692 × 438 ユニットです。小さな内側の空間にも
同じ曲線を縮めて使います。ひらがなとカタカナは、斜線も含めて線の端を水平または
垂直に切りそろえています。は・ほ・け・にの左の縦線は、字面の左端で上から下まで
通っています。き・さの縦線と下の曲線は離しています。り・リの短い左の縦線は、
字面の高さを使う右の線から離れています。右の線の曲がりは、りでは角丸、リでは
直角です。縦線は `H` と `I` と同じ **192 ユニット**、横線は `H` と同じ
**160 ユニット**です。

Each full-size kana uses the mean ink width of a group of Michroma capitals
and figures. The groups give kana ink widths from **800 to 1886 units**.
し takes the width of `L`. The close stems of い, り and リ use the mean of
`I` and `J`, which leaves a 416-unit gap between the stems, close to `HH`.
Bowls such as あ, の, る and ろ use the rounded group measured from
`C D G O S`. The assignments are in [scripts/kana.py](scripts/kana.py).
The pinned Michroma TTF puts 392, 324 and 256 units between the ink of `HH`,
`HO` and `OO`. Side bearings of 162 units give kana advances of **1124 to
2210 units**, and the Latin word space is 582 units.

標準サイズのかなは、Michroma の大文字・数字を字面幅で分けたグループの平均値に
合わせています。各かなの字面幅は **800～1886 ユニット**です。しには `L` と同じ幅を
使います。い・り・リには `I` と `J` の平均幅を使い、縦線の間隔を `HH` に近い
416 ユニットにしています。あ・の・る・ろなどの椀形には、
`C D G O S` のグループの幅を使います。[scripts/kana.py](scripts/kana.py) に各かなの
割り当てを記載しています。配布版 Michroma TTF での `HH`、`HO`、`OO` の字面間隔は
それぞれ 392、324、256 ユニットです。左右の余白を 162 ユニットずつ取り、送り幅を
**1124～2210 ユニット**にしています。欧文のスペースは 582 ユニットです。

| Glyph / 字形 | Advance / 送り幅 | Ink width / 字面幅 | Left / 左余白 | Right / 右余白 |
| ------------ | ---------------: | -----------------: | ------------: | -------------: |
| H            |             2184 |               1792 |           196 |            196 |
| O            |             2145 |               1889 |           128 |            128 |
| G            |             2177 |               1886 |           128 |            163 |
| M            |             2808 |               2416 |           196 |            196 |
| N            |             2321 |               1937 |           192 |            192 |
| D            |             2207 |               1883 |           196 |            128 |

Full-size kana sit on the baseline and meet the **1536-unit** cap height with
flat edges. The crowns formed by plain vertical stems, such as い, し, り and
リ, use the **192-unit** cut of Michroma's `I` and `L`. The upper and lower
thirds generally fill the box. A single diagonal or exposed stem can leave
one side open, as in く, し, ノ and ソ. The geometry tests record the limits
for those shapes.

Small kana sit on the same baseline at the **1152-unit** x-height. Each uses
three quarters of its base letter's ink width and keeps the same bearings
and stroke weights. Dakuten and handakuten share their outlines in the upper
right with at least **64 units** of clearance. The handakuten is a rounded
square ring. Voiced forms redistribute upper strokes when they need room for
the mark. In ゴ, the dakuten sits inside the top corner. Decomposed forms use
the same drawings, and combining marks have zero advance. The long vowel mark
spans 1888 units with the 160-unit weight of Michroma's en dash. The middle dot
is a 224-unit rounded square at half the cap height with a half-em advance.

標準サイズのかなは、ベースラインと **1536 ユニット**のキャップハイトに平らな辺で
そろえています。い・し・り・リなどの縦線の上端には、Michroma の `I` や `L` と
同じ **192 ユニット**の平らな端を使います。上と下の3分の1は原則として枠の幅を
満たします。く・し・ノ・ソなど、斜線や縦線が一本だけ通る部分には空間が残ります。
各字形の許容範囲は字形テストに記載しています。

小書きかなは同じベースラインに置き、**1152 ユニット**のエックスハイトに合わせます。
字面幅は元のかなの4分の3で、余白と線幅は標準サイズと同じです。濁点と半濁点は
共通の字形を右上に置き、本体との間に **64 ユニット**以上の間隔を設けます。
半濁点は角丸の正方形の輪です。濁点・半濁点の空間に合わせて上部の線を調整し、
ゴの濁点は右上の角の内側に置きます。分解された文字列にも同じ字形を使い、結合文字の
送り幅はゼロです。長音符の幅は 1888 ユニット、線幅は en ダッシュと同じ
160 ユニットです。中点は 224 ユニットの角丸の正方形で、大文字の高さの中央に配置し、
送り幅を半角にしています。

The character set covers U+3041–U+3096, U+3099–U+309F, U+30A1–U+30FF, the
ideographic space, Japanese punctuation and fullwidth ASCII U+FF01–U+FF5E.
Japanese text selects the centered ellipsis through a language-specific
substitution. The upstream Latin ellipsis remains the default.

収録範囲は U+3041–U+3096、U+3099–U+309F、U+30A1–U+30FF、全角空白、
和文約物、全角 ASCII U+FF01–U+FF5E です。日本語では言語別字形で中央の三点リーダーを
使い、既定の三点リーダーは Michroma の欧文用字形です。

FontTools extends the TrueType and writes WOFF2 without changing any original
glyph record. Skia PathOps expands the centerlines and resolves stroke
intersections. Pillow draws printable review pictures from the built font.
TypeScript powers the browser demo and Vite builds both pages. The comparison
faces are used only in the review.

FontTools で元のグリフレコードを保持したまま TrueType と WOFF2 を生成します。
Skia PathOps で中心線をアウトライン化して交差を処理し、Pillow で生成済みの
フォントから印刷用見本を作ります。デモは TypeScript で実装し、Vite で両ページを
ビルドします。比較書体は校正用見本だけで使用しています。

## Development and review / 開発と校正

Use Node.js 24, pnpm 10.34.10 and Python 3.14. Install the pinned dependencies.
Node.js 24、pnpm 10.34.10、Python 3.14 を使用し、固定された依存関係を
インストールしてください。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
pnpm install --frozen-lockfile
```

- `pnpm dev` starts the lane demo on port 9030. Open `/review/` for the
  comparison page. ポート 9030 で試し書きを起動します。比較は `/review/` で確認できます。
- `pnpm pictures` regenerates the fonts, the [PNG sheets](public/review/sheets/)
  and the two static pages in `dist/`. フォント、PNG 見本、静的ページを再生成します。
  The mixed-text sheet is available on [light](public/review/sheets/mixed-light.png)
  and [dark](public/review/sheets/mixed-dark.png) backgrounds.
  The [hiragana sheet](public/review/sheets/hiragana-all.png) and
  [katakana sheet](public/review/sheets/katakana-all.png) each show 46 modern
  kana in gojuon order at 96 px, with Latin capitals and baseline and cap
  guides. The [ink box sheet](public/review/sheets/ink-box.png) shows which
  widths the outlines fill. 混植の見本は明るい背景と暗い背景で確認できます。
  ひらがな・カタカナの見本には、それぞれ五十音順の46字を96ピクセルで掲載し、
  欧文大文字と、ベースライン・キャップハイトのガイドを付けています。
  字面の枠の見本では、欧文とかなの字面幅を比較できます。
- `pnpm check` runs Biome, strict TypeScript, the build, font geometry tests,
  Vitest with coverage floors, and the package dry run.
  Biome、TypeScript、ビルド、字形テスト、カバレッジ付き Vitest、パッケージ検査を実行します。
- `pnpm exec playwright install chromium` installs the browser for
  `pnpm test:browser`. Playwright uses port 9031, compares screenshots,
  exercises the demo and review sheet, and checks the demo with axe.
  ポート 9031 で画面比較と操作テストを行い、axe でアクセシビリティを検査します。

Check that the port is free with `lsof -iTCP:9030 -sTCP:LISTEN` for the demo
or `lsof -iTCP:9031 -sTCP:LISTEN` for browser tests. Increase Vitest coverage
floors when coverage increases. A person must check the sheets before any kana
is approved. Start with the mixed spacecraft names and the 16 px and 42 px
pairs on the ink box sheet, then check **ゝ・ゟ・ヿ**, the historical **ゐ・ゑ**,
and the compact counters in **ぬ・ね・め・る**.

起動前に `lsof` でポートの空きを確認してください。Vitest のカバレッジ基準は
カバレッジが向上した場合に引き上げます。かなの承認には、人による校正が必要です。
まず宇宙機名の混植と、字面の枠の見本にある 16 px と 42 px の字形を比べて
ください。次に **ゝ・ゟ・ヿ**、歴史的仮名の **ゐ・ゑ**、内側の空間が狭い
**ぬ・ね・め・る** を確認してください。

## Sources and licence / 出典とライセンス

Michroma's original release TTF is pinned at `5822b9d1`. The review-only
M PLUS 1p Bold and Noto Sans JP Regular are from Google Fonts at `cca9a331`.
The subset preparation command is
`.venv/bin/python scripts/review_fonts.py`.
Michroma の配布版 TTF と、校正用の比較書体の取得元は以下のとおりです。
[Michroma upstream TTF](https://github.com/googlefonts/Michroma-font/blob/5822b9d1a733db7ae4f1a63a65a8b41b2d5b15cf/fonts/ttf/Michroma-Regular.ttf)
· [M PLUS 1p Bold](https://github.com/google/fonts/tree/cca9a331ea4ebfc107c7dca8039eb713992a5dcd/ofl/mplus1p)
· [Noto Sans JP](https://github.com/google/fonts/tree/cca9a331ea4ebfc107c7dca8039eb713992a5dcd/ofl/notosansjp).

Copyright 2011 The Michroma Project Authors (https://github.com/googlefonts/Michroma-font)
Copyright 2026 John Morris

SIL Open Font License 1.1. See [OFL.txt](OFL.txt). The comparison fonts carry
their own OFL notices in [review/fonts](review/fonts/).
SIL オープンフォントライセンス 1.1。比較書体のライセンスは
[review/fonts](review/fonts/) に収録しています。
