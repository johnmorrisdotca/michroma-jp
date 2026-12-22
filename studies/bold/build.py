"""Render comparisons from both built fonts with OpenType spacing applied."""
from pathlib import Path
import subprocess

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb


HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[1] / "fonts"
SAMPLES = {
    "horizon": ("HORIZON", "ホライズン"),
    "hayabusa": ("Hayabusa", "はやぶさ"),
    "turns": ("g さ  ya", "きこにさた"),
    "loops": ("なぬねはほまよ", "はばぱ ほぼぽ"),
}


def line(font, text, x, y, size, color, spacing=0, right=False):
    """Render the actual contours at one scale for both weights."""
    scale = size / font["head"].unitsPerEm
    glyphs = font.getGlyphSet()
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font.shaper, buffer)
    commands = []
    run = 0
    for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True):
        if not info.codepoint:
            raise ValueError(f"Missing glyph in {text}")
        glyph = glyphs[font.getGlyphName(info.codepoint)]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        commands.append(f'<path transform="translate({run+pos.x_offset} {pos.y_offset})" d="{pen.getCommands()}"/>')
        run += pos.x_advance + spacing
    width = (run - spacing) * scale
    if right:
        x -= width
    if x + width > 1300 or x < 48:
        raise ValueError(f"Text outside sheet: {text} {width}")
    return (f'<g fill="{color}" transform="translate({x} {y}) scale({scale} {-scale})">'
            + "".join(commands) + "</g>")


def compare(regular, bold, pair, output):
    ink, paper, accent = "#101f2d", "#faf9f5", "#b5411e"
    size = 138 if output.stem == "loops" else 162
    first = 208 if output.stem == "turns" else size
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
                line(face, pair[0], 56, y + 205, first, ink),
                line(face, pair[1], 56, y + 413, size, ink)]
    output.write_text("\n".join(svg + ["</svg>"]), encoding="utf-8")


def load(weight):
    path = FONTS / f"MicromaJP-{weight}.ttf"
    font = TTFont(path)
    font.shaper = hb.Font(hb.Face(path.read_bytes()))
    return font


if __name__ == "__main__":
    regular, bold = load("Regular"), load("Bold")
    folder = HERE / "dist"
    folder.mkdir(exist_ok=True)
    for slug, pair in SAMPLES.items():
        svg = folder / f"{slug}.svg"
        compare(regular, bold, pair, svg)
        subprocess.run(["inkscape", str(svg), "--export-width=2040",
                        f"--export-filename={HERE / (slug + '.png')}"], check=True)
