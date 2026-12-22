"""Build a limited Bold font and the two comparison sheets."""
import argparse
from io import BytesIO
from pathlib import Path
from shutil import copyfile
import subprocess
from unicodedata import normalize

import uharfbuzz as hb

from fontTools import subset
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont, woff2
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple

from outlines import DRAWINGS


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "fonts/MicromaJP-Regular.ttf"
SAMPLES = [("HORIZON", "ホライズン"), ("Hayabusa", "はやぶさ")]
FONT = "MicromaJPStudy-Bold.ttf"


def build_bold():
    font = TTFont(SOURCE, recalcTimestamp=False)
    # Preserve the lettering and licences for the subset, drop unused features.
    options = subset.Options()
    options.hinting = False
    options.name_IDs = ["*"]
    options.layout_features = []
    options.glyph_names = True
    selected = subset.Subsetter(options=options)
    selected.populate(text=" ズぶ" + "".join(DRAWINGS))
    selected.subset(font)
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    for char, (advance, path) in DRAWINGS.items():
        name = cmap[ord(char)]
        pen = TTGlyphPen(None)
        parse_path(path, pen)
        glyph = pen.glyph()
        if char in "ホイスはやさ":
            glyph.flags[0] |= flagOverlapSimple
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        font["hmtx"][name] = (advance, glyph.xMin)

    for char, dx, dy, width in [("ズ", 2224, 560, 2280), ("ぶ", 2620, 310, 2690)]:
        name = cmap[ord(char)]
        mark = glyf[name].components[1]
        mark.x, mark.y = dx, dy
        glyf[name].recalcBounds(glyf)
        font["hmtx"][name] = (width, glyf[name].xMin)

    family = "Microma JP Study"
    labels = {1: family, 2: "Bold", 3: "0.1.0;MicromaJPStudy-Bold",
              4: family + " Bold", 5: "Version 0.1.0", 6: FONT[:-4], 16: family, 17: "Bold"}
    for record in font["name"].names:
        if record.nameID in labels:
            record.string = labels[record.nameID].encode(record.getEncoding())
    font["OS/2"].usWeightClass = 700
    font["OS/2"].fsSelection = (font["OS/2"].fsSelection & ~64) | 32
    font["head"].macStyle |= 1
    font["head"].fontRevision = 0.1
    font["OS/2"].recalcAvgCharWidth(font)
    return font


def verify(regular, bold):
    """Check the saved font, including voicing marks entered separately."""
    if bold["OS/2"].usWeightClass != 700 or bold["head"].unitsPerEm != regular["head"].unitsPerEm:
        raise ValueError("Unexpected weight or scale")
    for char in "HIO":
        bounds = []
        for font in (regular, bold):
            glyph = font["glyf"][font.getBestCmap()[ord(char)]]
            bounds.append((glyph.yMin, glyph.yMax))
        if bounds[0] != bounds[1]:
            raise ValueError(f"Vertical metrics changed for {char}")

    # HarfBuzz needs the decoded sfnt for web fonts.
    data = BytesIO()
    bold.flavor = None
    bold.save(data)
    face = hb.Font(hb.Face(data.getvalue()))
    for pair in SAMPLES:
        for word in pair:
            names = [bold.getBestCmap()[ord(c)] for c in word]
            expected = [(bold.getGlyphID(g), bold["hmtx"][g][0]) for g in names]
            for form in ("NFC", "NFD"):
                buffer = hb.Buffer()
                buffer.add_str(normalize(form, word))
                buffer.guess_segment_properties()
                hb.shape(face, buffer)
                run = [(info.codepoint, pos.x_advance)
                       for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions)]
                if run != expected:
                    raise ValueError(f"Shaping differs from proof for {word} ({form})")


def line(font, text, x, y, size, color, spacing=0, right=False):
    """Render the actual contours at one scale for both weights."""
    scale = size / font["head"].unitsPerEm
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    commands = []
    run = 0
    for char in text:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        commands.append(f'<path transform="translate({run} 0)" d="{pen.getCommands()}"/>')
        run += glyph.width + spacing
    width = (run - spacing) * scale
    if right:
        x -= width
    if x + width > 1300 or x < 48:
        raise ValueError(f"Text outside sheet: {text} {width}")
    return (f'<g fill="{color}" transform="translate({x} {y}) scale({scale} {-scale})">'
            + "".join(commands) + "</g>")


def compare(regular, bold, pair, output):
    ink, paper, accent = "#101f2d", "#faf9f5", "#b5411e"
    size = 162
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1300">',
        f'<rect width="1360" height="1300" fill="{paper}"/>',
        f'<rect width="1360" height="148" fill="{ink}"/>',
        line(regular, "MICROMA JP", 66, 92, 46, paper, 96),
        line(regular, "WEIGHT STUDY", 1065, 85, 22, "#ff946e", 152, right=True),
        '<g transform="translate(1200 74) rotate(-25)" fill="none" stroke-width="2.5">'
        '<circle r="42" stroke="#91a3ad"/>'
        '<ellipse rx="86" ry="19" stroke="#ff855e"/><circle cx="86" r="7" fill="#ff855e"/></g>',
        '<path stroke="#b8c7c9" stroke-width="2" d="M68 724h1224"/>',
    ]
    for y, face, label, weight in [(240, regular, "REGULAR", "400"), (816, bold, "BOLD", "700")]:
        svg += [line(regular, label, 68, y, 27, accent, 190),
                line(regular, weight, 1292, y, 27, accent, 100, right=True),
                line(face, pair[0], 56, y + 205, size, ink),
                line(face, pair[1], 56, y + 413, size, ink)]
    output.write_text("\n".join(svg + ["</svg>"]), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "dist")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for notice in ("OFL-Michroma.txt", "OFL-M-PLUS-2.txt"):
        copyfile(HERE.parents[1] / notice, args.output / notice)
    regular = TTFont(SOURCE)
    target = args.output / FONT
    build_bold().save(target)
    bold = TTFont(target, checkChecksums=2)
    verify(regular, bold)
    web = target.with_suffix(".woff2")
    woff2.compress(target, web)
    verify(regular, TTFont(web, checkChecksums=2))
    for pair in SAMPLES:
        svg = args.output / (pair[0].lower() + ".svg")
        compare(regular, bold, pair, svg)
        subprocess.run(["inkscape", str(svg), "--export-width=2040",
                        f"--export-filename={svg.with_suffix('.png')}"], check=True)


if __name__ == "__main__":
    main()
