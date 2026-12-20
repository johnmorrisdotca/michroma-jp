"""Verify Microma JP outlines, metrics and kana shaping."""
import argparse
from pathlib import Path
import unicodedata

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from build_font import FONT_REVISION, POSTSCRIPT, package_version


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


def compare_baseline(font, baseline):
    cmap = font.getBestCmap()
    assert cmap == baseline.getBestCmap()
    assert font.getGlyphOrder() == baseline.getGlyphOrder()
    expected = set(MARKED) | set("ぃいきこさたにふりオカホ\u3099\u309b\uff9e")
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
    print(f"{len(changed)} changed outlines and {len(widths)} changed advances against 1.1.0.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Optional reference TTF from v1.1.0")
    args = parser.parse_args()
    font = TTFont(TTF, checkChecksums=2)
    web = TTFont(TTF.with_suffix(".woff2"), checkChecksums=2)
    version = package_version()
    for face in (font, web):
        assert abs(face["head"].fontRevision - FONT_REVISION) < 1 / 65536
        for index, label in ((3, f"{version};{POSTSCRIPT}"), (5, f"Version {version}")):
            names = {n.toUnicode() for n in face["name"].names if n.nameID == index}
            assert names == {label}, (index, names)
    assert font.getBestCmap() == web.getBestCmap()
    assert font["hmtx"].metrics == web["hmtx"].metrics
    for name in font.getGlyphOrder():
        assert outline(font, name) == outline(web, name), name
    check_marks(font)
    if args.baseline:
        compare_baseline(font, TTFont(args.baseline))
    print("TTF and WOFF2 match. All 58 marked forms share their base and shape correctly.")


if __name__ == "__main__":
    main()
