# Contributing

Use Python 3.12 in a virtual environment. The font build uses only the two
[pinned sources](NOTICE.md). The first build downloads them and verifies their
digests. Later builds can run offline using the same `.font-sources` directory.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_font.py --output fonts/MicromaJP-Regular.ttf
python -m fontTools.ttLib.woff2 compress -o fonts/MicromaJP-Regular.woff2 fonts/MicromaJP-Regular.ttf
python scripts/build_bold.py
python scripts/check_font.py
```

Bold uses the built Regular font, the pinned M PLUS 2 variable font and the
drawings in `scripts/bold_drawings.py`. Run `python scripts/characters.py --bold`
to update its character sheets. To refresh the PNG proofs, install Inkscape
and run `python studies/bold/build.py` from the repository root.

## Checking changes

Use Node 24 and the pnpm version in `package.json` for the package checks.
Run these from the same virtual environment.

```sh
pnpm install --frozen-lockfile
pnpm check
```

- Edit the build script, then run `pnpm build`. Preserve the Latin drawings and
  spacing, including the 1.4.0 corrections to ẞ and the double-grave letters.
  Include the desktop and web fonts in the same commit.
- Check kana in words and at display size. Show before and after on the same
  baseline at one scale. Check the related small, halfwidth and voiced forms.
  A person reviews the proof before the drawing is accepted.
- Keep both licence notices with the fonts. Record any changes to sources in
  [NOTICE.md](NOTICE.md). Report security problems [privately](SECURITY.md).

## Character reference

Run `python scripts/characters.py` after a font or version change. The script
draws the [character sheets](https://github.com/johnmorrisdotca/michroma-jp/blob/main/docs/characters/README.md) from the built TTF
and writes the searchable CSV. If coverage changes, update the sheet ranges,
the index and the totals in both READMEs. `pnpm check` verifies the generated
files against the font.

## Demo

Run `pnpm build:demo` to build the static site in `dist/demo/` using the
committed fonts and character index. The output includes its font downloads,
licence notices, the single-weight stylesheets and the pages in `examples/`.
The demo links to those examples and does not repeat them. The build uses the family frame from
the shared package. `pnpm check:demo` builds the site and compares the
character grid with the generated Regular and Bold CSV indexes.

## デモ

`pnpm build:demo` を実行すると、収録済みのフォントと文字一覧から
`dist/demo/` にデモページを生成します。フォント、ライセンス文書、太さごとのスタイルシート、
`examples/` のページも出力します。使用例はデモに書き写さず、リンクで開きます。
ページの枠組みには共通パッケージを使っています。`pnpm check:demo` ではデモを生成し、
ページの文字一覧を Regular と Bold の CSV と照合します。

## Package data and demo

`pnpm build` generates metadata.json and unicode.json after building all four font files.
`pnpm check` compares both files with the release fonts, tests stylesheet imports in a
clean TypeScript consumer, and checks the demo against the two character indexes.
Open `dist/demo/index.html` after `pnpm build:demo` to test the offline build.
Try mixed text, the 16 px kana marks, both languages and the CSS copy button.

## Versions

Use `MAJOR.MINOR.PATCH` in `package.json`. The build reads it for the font
version strings. The numeric OpenType revision is a separate fixed-point field.
Keep that field unchanged when correcting only a release label.

- A patch fixes packaging, metadata or documentation.
- A minor release adds public features or coverage, or revises drawings or spacing. List the
  affected characters in the changelog.
- A major release changes a supported file path or family name, or removes
  character coverage.

Add user-visible changes under **Unreleased**. At release time, give the entry
the same version as the manifest and its actual date, refresh the specimen,
then rebuild and check both fonts. The maintainer tags the verified commit as
`vMAJOR.MINOR.PATCH`. The tag, manifest and embedded version strings in both
fonts must agree. Update the character reference links in both READMEs.
Attach the two fonts, both licence notices, the character PDF and the ZIP
of PNG sheets with its CSV index to the release.
