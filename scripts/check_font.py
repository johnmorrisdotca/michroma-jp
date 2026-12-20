"""Verify Microma JP outlines, metrics and kana shaping."""
import argparse
from pathlib import Path
import unicodedata

from fontTools.ttLib import TTFont
import uharfbuzz as hb


ROOT = Path(__file__).resolve().parents[1]
TTF = ROOT / "fonts" / "MicromaJP-Regular.ttf"
MARKED = {
    chr(cp): unicodedata.normalize("NFD", chr(cp))
    for cp in range(0x3041, 0x3100)
    if len(unicodedata.normalize("NFD", chr(cp))) == 2
}


def outline(font, name):
    return font["glyf"][name].getCoordinates(font["glyf"])


def check_marks(font):
    shaper = hb.Font(hb.Face(TTF.read_bytes()))
    cmap = font.getBestCmap()
    assert len(MARKED) == 58
    for letter, pair in MARKED.items():
        name = cmap[ord(letter)]
        base, mark = font["glyf"][name].components
        assert base.getComponentInfo() == (cmap[ord(pair[0])], (1, 0, 0, 1, 0, 0)), letter
        assert mark.glyphName == cmap[ord(pair[1])], letter
        for text in (letter, pair):
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(shaper, buf)
            assert [g.codepoint for g in buf.glyph_infos] == [font.getGlyphID(name)], text
    for letter, count in (("り", 2), ("ふ", 4)):
        assert font["glyf"][cmap[ord(letter)]].numberOfContours == count, letter
    ticks = font["glyf"][cmap[0x3099]]
    assert (ticks.xMax - ticks.xMin, ticks.yMax - ticks.yMin) == (523, 354)


def check_turns(font):
    """Check the shape of both edges of each full-size bend relative to its start."""
    def segment(letter, contour, offset, count):
        coord, ends, flags = outline(font, font.getBestCmap()[ord(letter)])
        start = (ends[contour - 1] + 1 if contour else 0) + offset
        x0, y0 = coord[start]
        return [
            (coord[i][0] - x0, coord[i][1] - y0, flags[i] & 1)
            for i in range(start, start + count)
        ]

    # The straight return and both edges of the bend belong together.
    # The intervening stroke varies from a plain stem to the full KA crossbar.
    def foot(c, index):
        _, ends, _ = outline(font, font.getBestCmap()[ord(c)])
        count = ends[index] - (ends[index - 1] if index else -1)
        points = segment(c, index, 0, count)
        return points[:6] + points[-4:]

    ref = foot("j", 1)
    for c in "けげかがカガヵオォ":
        assert foot(c, int(c in "オォ")) == ref, c
    for c, sx, sy in (("ゖ", 0.76, 0.76), ("ゕ", 0.76, 0.76),
                       ("ｶ", 0.5, 0.94), ("ｵ", 0.5, 0.94)):
        for (x, y, flag), (u, v, scaled_flag) in zip(ref, foot(c, int(c == "ｵ")), strict=True):
            assert abs(u - x * sx) <= 1 and abs(v - y * sy) <= 1 and flag == scaled_flag, c

    for c, index in (("き", 1), ("こ", 0), ("に", 0), ("さ", 0), ("た", 2)):
        assert segment(c, index, 0, 11) == segment("g", 0, 0, 11), c


def compare_baseline(font, baseline):
    cmap = font.getBestCmap()
    assert cmap == baseline.getBestCmap()
    assert font.getGlyphOrder() == baseline.getGlyphOrder()
    expected = set(MARKED) | set("ぃいかきけこさたにふりゕゖォオカホヵｵｶ\u3099\u309b\uff9e")
    changed = {
        chr(cp) for cp, name in cmap.items()
        if outline(font, name) != outline(baseline, name)
    }
    assert changed == expected, changed ^ expected
    widths = {
        chr(cp) for cp, name in cmap.items()
        if font["hmtx"][name][0] != baseline["hmtx"][name][0]
    }
    assert widths == set(MARKED) - set("ゞヾ"), widths
    print(f"{len(changed)} changed outlines and {len(widths)} changed advances against 1.100.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Optional 1.100 reference TTF from commit 372b9c1")
    args = parser.parse_args()
    font = TTFont(TTF, checkChecksums=2)
    web = TTFont(TTF.with_suffix(".woff2"), checkChecksums=2)
    assert font.getBestCmap() == web.getBestCmap()
    assert font["hmtx"].metrics == web["hmtx"].metrics
    for name in font.getGlyphOrder():
        assert outline(font, name) == outline(web, name), name
    check_marks(font)
    check_turns(font)
    if args.baseline:
        compare_baseline(font, TTFont(args.baseline))
    print("TTF and WOFF2 match. All 58 marked forms share their base and shape correctly.")


if __name__ == "__main__":
    main()
