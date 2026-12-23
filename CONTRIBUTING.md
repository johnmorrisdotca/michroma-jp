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

## Demo and documentation

`pnpm site` builds the demo, the builder and the embed page into `site/` from the
committed fonts and character index. `pnpm dev` serves it on port 9325.
`pnpm docs:site` adds the documentation from `docs/guides/`; each English guide
has a Japanese twin in `docs/guides/ja/`. The builder reads
`demo/builder-data.js`, which `pnpm build` writes from the fonts.

`pnpm test:demo` runs the browser tests on port 9326. `pnpm test:usage` runs
every example against the package as npm packs it, and holds the guides' code
blocks to the examples. `pnpm screenshots` retakes the README's pictures.

## デモとドキュメント

`pnpm site` は、リポジトリにあるフォントと文字一覧から、デモ、文字組みツール、埋め込みページを
`site/` に作ります。`pnpm dev` はポート9325で表示します。`pnpm docs:site` は
`docs/guides/` からドキュメントを作ります。英語の各ガイドには、`docs/guides/ja/` に
日本語版があります。文字組みツールは `demo/builder-data.js` を読み込みます。
このファイルは `pnpm build` がフォントから書き出します。

`pnpm test:demo` はブラウザーのテストをポート9326で実行します。`pnpm test:usage` は、
npm で配るのと同じ中身のパッケージを使ってすべての使用例を実行し、ガイドのコードが使用例と
同じであることを確かめます。`pnpm screenshots` は README の画像を撮り直します。

## Package data

`pnpm build` generates metadata.json and unicode.json after building all four font files.
`pnpm check` compares both files with the release fonts, tests stylesheet imports in a
clean TypeScript consumer, checks the site against the two character indexes and runs the
family's standard check. The release ZIP is the folder `pnpm site` writes, zipped before
the documentation is added.

## Versions

Use `MAJOR.MINOR.PATCH` in `package.json`. The build reads it for the font
version strings. The numeric OpenType revision is a separate fixed-point field.
Keep that field unchanged when correcting only a release label. `CITATION.cff` carries the version, the release date and the keywords of `package.json`.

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
