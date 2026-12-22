"""Build the GitHub character reference directly from the release outlines."""
import argparse
import csv
from html import escape
from io import StringIO
import unicodedata

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from build_font import FAMILY, POSTSCRIPT, ROOT, package_version


DEST = ROOT / "docs" / "characters"
# Keep related blocks together and split long runs at a Unicode row boundary.
SHEETS = [
    ("hiragana", "Hiragana", [(0x3040, 0x309F)]),
    ("katakana", "Katakana", [(0x30A0, 0x30FF)]),
    ("extensions", "Small and halfwidth kana", [(0x31F0, 0x31FF), (0xFF61, 0xFF9F)]),
    ("japanese-marks", "Japanese punctuation", [(0x3000, 0x303F), (0xFF01, 0xFF60)]),
    ("basic-latin", "Basic Latin", [(0x0020, 0x007E)]),
    ("latin-1", "Latin-1 Supplement", [(0x00A0, 0x00FF)]),
    ("extended-1", "Extended Latin I", [(0x0100, 0x014F)]),
    ("extended-2", "Extended Latin II", [(0x0150, 0x01FF)]),
    ("extended-3", "Extended Latin III", [(0x0200, 0x024F), (0x1E00, 0x1EFF), (0xFB00, 0xFB06)]),
    ("symbols", "Marks and symbols", [(0x0250, 0x03FF), (0x2000, 0x25FF)]),
    ("additional", "Additional glyphs", []),
]
WIDTH, MARGIN, HEADER, ROW = 1280, 40, 184, 150
INK, PAPER, ORANGE, MUTED = "#101f2d", "#faf9f5", "#ff855e", "#435c69"


def outline(glyphs, name):
    pen = SVGPathPen(glyphs)
    glyphs[name].draw(pen)
    return pen.getCommands()


def heading(font, text, size, y, color):
    """Set the headings in Microma JP even when the reader has no font installed."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    x = 0
    paths = []
    for char in text:
        name = cmap[ord(char)]
        if char != " ":
            paths.append(f'<path transform="translate({x} 0)" d="{outline(glyphs, name)}"/>')
        x += glyphs[name].width
    scale = size / font["head"].unitsPerEm
    return (f'<g fill="{color}" transform="translate({MARGIN} {y}) scale({scale} {-scale})">'
            + "".join(paths) + '</g>')


def sheet(font, number, title, entries):
    glyphs = font.getGlyphSet()
    scale = 60 / font["head"].unitsPerEm
    encoded = entries[0][0] is not None
    columns = 10 if encoded else 6
    cell = (WIDTH - 2 * MARGIN) / columns
    row = col = 0
    cells = []
    for cp, name in entries:
        glyph = font["glyf"][name]
        label = f"U+{cp:04X}" if encoded else name
        desc = label + " " + unicodedata.name(chr(cp)) if encoded else name
        # Wide glyphs take a second cell. Every outline keeps the same scale.
        ink_width = (glyph.xMax - glyph.xMin) * scale if glyph.numberOfContours else 0
        span = 2 if ink_width > cell - 16 else 1
        if col + span > columns:
            row, col = row + 1, 0
            if not encoded:
                columns = 8
                cell = (WIDTH - 2 * MARGIN) / columns
        x = MARGIN + (col + span / 2) * cell
        y = HEADER + row * ROW
        cells.append(f'<g transform="translate({x:g} {y})"><title>{escape(desc)}</title>')
        if not encoded:
            cells.append('<path stroke="#c0cbc9" stroke-width="1.5" d="M-52 98h104"/>')
        if glyph.numberOfContours:
            mid = (glyph.xMin + glyph.xMax) / 2
            cells.append(f'<path transform="translate(0 98) scale({scale} {-scale}) '
                         f'translate({-mid:g} 0)" d="{outline(glyphs, name)}"/>')
        else:
            half = glyphs[name].width * scale / 2
            cells.append(f'<path stroke="#b5411e" stroke-width="2" '
                         f'd="M{-half} 50v16m0 -8H{half}m0 -8v16"/>')
        cells.append(f'<text y="137" fill="{MUTED}" font-size="18">{label}</text></g>')
        col += span

    end = HEADER + (row + 1) * ROW
    height = end + 40
    count = f'{len(entries)} {"characters" if encoded else "glyphs"}'
    rules = "".join(f"M{MARGIN} {y}h{WIDTH-2*MARGIN}" for y in range(HEADER, end + 1, ROW))
    style = font["name"].getDebugName(2).upper()
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" fill="{INK}" font-family="monospace" text-anchor="middle">',
        f'<title>{FAMILY} · {title} · {count}</title>',
        f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
        f'<rect width="{WIDTH}" height="{HEADER - 16}"/>',
        heading(font, f"MICROMA JP   /   {style} {package_version()}", 20, 51, ORANGE),
        heading(font, title, 50, 121, PAPER),
        f'<text x="1040" y="52" fill="{ORANGE}" font-size="21" text-anchor="end">'
        f'{number:02} / {len(SHEETS):02}</text>',
        f'<text x="1040" y="120" fill="{PAPER}" font-size="22" text-anchor="end">{count}</text>',
        '<g transform="translate(1158 84) rotate(-25)" fill="none" stroke-width="2">'
        '<circle r="45" stroke="#91a3ad"/>'
        f'<ellipse rx="84" ry="20" stroke="{ORANGE}"/><circle cx="84" r="7" fill="{ORANGE}"/></g>',
        f'<path d="{rules}" stroke="#c0cbc9" stroke-width="1.5"/>',
        *cells, '</svg>', '',
    ])


def generate(font):
    cmap = font.getBestCmap()
    assigned = set(cmap.values())
    points, names = [], set()
    index = StringIO()
    writer = csv.writer(index, lineterminator="\n", quoting=csv.QUOTE_ALL)
    writer.writerow(["Character", "Unicode", "Name", "Sheet", "Glyph"])
    for i, (slug, title, ranges) in enumerate(SHEETS, 1):
        entries = [(cp, glyph) for cp, glyph in sorted(cmap.items())
                   if any(lo <= cp <= hi for lo, hi in ranges)]
        if not ranges:
            # Group the four numerators and four denominators on one baseline.
            extra = [name for name in font.getGlyphOrder() if name not in assigned]
            extra.sort(key=lambda n: 1 if n.endswith(".numr") else 2 if n.endswith(".dnom") else 0)
            entries = [(None, name) for name in extra]
        for cp, name in entries:
            names.add(name)
            if cp is None:
                fields = ["", "", "", title, name]
            else:
                points.append(cp)
                fields = [chr(cp), f"U+{cp:04X}", unicodedata.name(chr(cp)), title, name]
            writer.writerow(fields)
        yield slug + ".svg", sheet(font, i, title, entries)
    if sorted(points) != sorted(cmap) or names != set(font.getGlyphOrder()):
        raise ValueError("Check for missing glyphs, unmapped blocks or overlapping sheet ranges.")
    yield "index.csv", index.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the committed reference.")
    parser.add_argument("--bold", action="store_true", help="Use the Bold companion")
    args = parser.parse_args()
    dest = DEST / "bold" if args.bold else DEST
    postscript = "MicromaJP-Bold" if args.bold else POSTSCRIPT
    font = TTFont(ROOT / "fonts" / f"{postscript}.ttf")
    pages = dict(generate(font))
    if args.check:
        existing = {file.name for file in dest.glob("*.svg")}
        if existing != pages.keys() - {"index.csv"}:
            raise SystemExit("Check for missing or obsolete character sheets.")
        guide = (dest / "README.md").read_text(encoding="utf-8")
        home = (ROOT / "README.md").read_text(encoding="utf-8")
        version = package_version()
        for suffix in (() if args.bold else (".pdf", "-PNG.zip")):
            asset = f"/releases/download/v{version}/Microma-JP-{version}-characters{suffix}"
            if asset not in guide:
                raise SystemExit(f"Update the character reference download link for {asset}.")
        for name in ("README.md", "index.csv"):
            if f"/blob/v{version}/docs/characters/{name}" not in home:
                raise SystemExit(f"Update the link to {name} in the main README.")
        total, mapped = len(font.getGlyphOrder()), len(font.getBestCmap())
        for text in (guide, home):
            if f"{total} glyphs" not in text or str(mapped) not in text:
                raise SystemExit("Update the character and glyph counts in both READMEs.")
        for name, content in pages.items():
            if (dest / name).read_text(encoding="utf-8") != content or f"({name})" not in guide:
                raise SystemExit(f"Update docs/characters/{name} and its reference link.")
    else:
        dest.mkdir(parents=True, exist_ok=True)
        for name, content in pages.items():
            (dest / name).write_text(content, encoding="utf-8")
    print(f"{len(font.getBestCmap())} characters and {len(font.getGlyphOrder())} glyphs covered.")


if __name__ == "__main__":
    main()
