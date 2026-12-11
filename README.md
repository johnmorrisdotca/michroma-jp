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

[scripts/kana.py](scripts/kana.py) stores original centerlines as line, quadratic
and cubic commands on a top-left grid. One grid step is **80 font units**.
The grid starts at x = 64 and y = 1520 in TrueType coordinates. A shared shoulder
factor of **1.0** preserves the drawn handle lengths and controls their tension
across the set. The broad shoulders and flattened runs follow Michroma's
rounded rectangular `O` and `o`. Flat terminals and rounded joins shape a
constant **176-unit** stroke, halfway between the **160-unit** crossbar and
**192-unit** stem of Michroma's `H`.

[scripts/kana.py](scripts/kana.py) に、左上原点のグリッドを使った線分・二次曲線・
三次曲線の中心線を記述しています。グリッドの刻み幅は **80 フォントユニット**で、
TrueType 座標で x = 64、y = 1520 が原点です。ハンドル長の共通係数 **1.0** で
曲線の張りを一括調整できます。Michroma の `O` と `o` に見られる角丸の形を
参考に、線端は平らに、接合部は丸く仕上げます。線幅は Michroma の `H` の
横線 **160** と縦線 **192** の中間で、**176 ユニット**です。

Kana advance is **2048 units**, one em, close to Michroma's `H` (2184) and `O`
(2145). The kana body extends from the Latin baseline to roughly the
**1536-unit** cap height so uppercase and kana share a steady line. The
**1152-unit** x-height gives lowercase a smaller visual rhythm. Small kana
scale their centerlines to **72%** around grid point **(12, 18)** before
expansion, so their weight stays constant and their feet stay near the
baseline. Precomposed voiced and semi-voiced kana reuse a mark at the same
upper-right position, raised one stroke width from the grid. Voiced kana keep
at least **64 units** clear between the mark and base. Combining marks have
zero advance and use the same shapes on the preceding kana cell.

かなの送り幅は **2048 ユニット**（1 em）で、Michroma の `H`（2184）と
`O`（2145）に近づけています。かなはベースラインからおおむね大文字の
高さ（**1536**）までを使います。小文字のエックスハイトは **1152** です。
小書きかなはグリッド座標 **(12, 18)** を基準に中心線を **72%** に縮小してから
幅を持たせるため、線幅とベースライン付近の位置を保ちます。濁点と半濁点を含む
合成済み文字では、共通の記号を右上の同じ位置に配置し、字形との間を
**64 ユニット**以上空けます。結合文字の送り幅はゼロで、直前のかなのマスに
同じ記号を配置します。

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
is approved. Start with **ゝ・ゟ・ヿ**, the historical **ゐ・ゑ**, and the
compact counters in **ぬ・ね・め・る**.

起動前に `lsof` でポートの空きを確認してください。Vitest のカバレッジ基準は
カバレッジが向上した場合に引き上げます。かなの承認には、人による校正が必要です。
まず **ゝ・ゟ・ヿ**、歴史的仮名の **ゐ・ゑ**、内側の空間が狭い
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
