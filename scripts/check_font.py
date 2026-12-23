"""Verify Microma JP outlines, metrics and kana shaping."""
import argparse
from pathlib import Path
import unicodedata

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from build_font import FONT_REVISION, POSTSCRIPT, package_version


ROOT = Path(__file__).resolve().parents[1]
TTF = ROOT / "fonts" / "MicromaJP-Regular.ttf"
DOUBLE_GRAVES = "ȀȁȄȅȈȉȌȍȐȑȔȕ"
MARKED = {
    chr(cp): unicodedata.normalize("NFD", chr(cp))
    for cp in range(0x3041, 0x3100)
    if len(unicodedata.normalize("NFD", chr(cp))) == 2
}


def outline(font, name):
    return font["glyf"][name].getCoordinates(font["glyf"])


def check_latin(font, path=TTF):
    cmap, glyf = font.getBestCmap(), font["glyf"]
    sharp = cmap[ord("ẞ")]
    cap = glyf[sharp]
    assert cap.numberOfContours == 1 and (cap.yMin, cap.yMax) == (0, glyf["B"].yMax)
    assert font["hmtx"][sharp] == font["hmtx"]["B"]
    assert outline(font, sharp) != outline(font, ".notdef")

    shaper = hb.Font(hb.Face(path.read_bytes()))
    for letter in DOUBLE_GRAVES:
        name = cmap[ord(letter)]
        decomposed = unicodedata.normalize("NFD", letter)
        base, first, second = glyf[name].components
        assert base.glyphName == cmap[ord(decomposed[0].replace("i", "ı"))], letter
        assert first.glyphName == second.glyphName == cmap[0x0300], letter
        assert first.transform == second.transform and first.y == second.y, letter
        assert first.x < second.x, letter
        coords, ends, _ = outline(font, name)
        accents = coords[ends[-3] + 1:]
        assert min(y for _, y in accents) > glyf[base.glyphName].yMax, letter
        assert max(x for x, _ in accents) <= font["hmtx"][name][0], letter
        assert min(x for x, _ in accents) >= 0, letter
        for text in (letter, decomposed):
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(shaper, buf)
            assert [g.codepoint for g in buf.glyph_infos] == [font.getGlyphID(name)], text


def check_marks(font, path=TTF):
    shaper = hb.Font(hb.Face(path.read_bytes()))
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
    bold = font["OS/2"].usWeightClass == 700
    size = (647, 403) if bold else (523, 354)
    assert (ticks.xMax - ticks.xMin, ticks.yMax - ticks.yMin) == size
    diameter = size[1]
    thickness = 117 if bold else 76
    for cp in (0x3099, 0x309B, 0xFF9E):
        ticks, ring = (font["glyf"][cmap[n]] for n in (cp, cp + 1))
        assert (ticks.yMin, ticks.yMax) == (ring.yMin, ring.yMax)
        assert abs(ticks.xMin + ticks.xMax - ring.xMin - ring.xMax) <= 1
        assert ring.xMax - ring.xMin == ring.yMax - ring.yMin == diameter
        assert ring.numberOfContours == 2
        inner = ring.coordinates[ring.endPtsOfContours[0] + 1:]
        for axis, lo, hi in ((0, ring.xMin, ring.xMax), (1, ring.yMin, ring.yMax)):
            values = [pt[axis] for pt in inner]
            assert min(values) - lo == hi - max(values) == thickness

    for voiced, semi in zip("ばびぶべぼバビブベボ", "ぱぴぷぺぽパピプペポ", strict=True):
        a, b = cmap[ord(voiced)], cmap[ord(semi)]
        first, second = (font["glyf"][name].components[1] for name in (a, b))
        assert (first.x, first.y) == (second.x, second.y), semi
        assert font["hmtx"][a][0] == font["hmtx"][b][0], semi

    buf = hb.Buffer()
    buf.add_str("ㇷ゚")
    buf.guess_segment_properties()
    hb.shape(shaper, buf)
    assert [g.codepoint for g in buf.glyph_infos] == [font.getGlyphID("ainuSmallPu")]
    coords, ends, _ = outline(font, "ainuSmallPu")
    outer = coords[ends[-3] + 1:ends[-2] + 1]
    for axis in zip(*outer):
        assert abs(max(axis) - min(axis) - diameter * 0.75) <= 1


def check_turns(font):
    """Compare both edges of each turn, allowing rounding only in scaled forms."""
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

    def compare(c, ref, actual):
        if c in "ゕゖ":
            sx, sy = 0.76, 0.76
        elif c == "ㇶ":
            sx, sy = 0.73, 0.73
        elif 0xFF61 <= ord(c) <= 0xFF9F:
            sx, sy = 0.5, 0.94
        else:
            assert actual == ref, c
            return
        for (x, y, flag), (u, v, scaled_flag) in zip(ref, actual, strict=True):
            assert abs(u - x * sx) <= 1 and abs(v - y * sy) <= 1 and flag == scaled_flag, c

    for c in "けげかがカガヵオォせぜゕゖｶｵｫ":
        compare(c, foot("j", 1), foot(c, int(c in "オォせぜｵｫ")))

    for c in "せぜセゼヒビピモｾﾋﾓㇶ":
        compare(c, segment("t", 0, 0, 5), segment(c, 0, 0, 5))
        compare(c, segment("t", 0, 11, 5), segment(c, 0, 11 if c in "モﾓ" else 7, 5))

    for c, index in (("き", 1), ("こ", 0), ("に", 0), ("さ", 0), ("た", 2)):
        assert segment(c, index, 0, 11) == segment("g", 0, 0, 11), c


def check_variants(font):
    """Smaller forms must retain the contour structure of their full-size bases."""
    cmap = font.getBestCmap()
    pairs = {cp: unicodedata.normalize("NFKC", chr(cp)) for cp in range(0xFF61, 0xFF9E) if chr(cp) not in "｡､"}
    pairs.update(enumerate("クシストヌハヒフヘホムラリルレロ", 0x31F0))
    for cp, base in pairs.items():
        assert outline(font, cmap[cp])[1:] == outline(font, cmap[ord(base)])[1:], chr(cp)
    # The halfwidth full stop is the handakuten's ring, and the comma is one tick of the dakuten.
    assert outline(font, cmap[ord("｡")])[1:] == outline(font, cmap[ord("ﾟ")])[1:]
    comma, dakuten = outline(font, cmap[ord("､")]), outline(font, cmap[ord("ﾞ")])
    assert comma[1] == dakuten[1][:1] and comma[2] == dakuten[2][:len(comma[2])]
    for c in "｡･ﾟ":
        coords, _, _ = outline(font, cmap[ord(c)])
        xs, ys = zip(*coords)
        assert abs((max(xs)-min(xs)) - (max(ys)-min(ys))) <= 1, c
    for c in "ホﾎㇹ":
        coords, ends, _ = outline(font, cmap[ord(c)])
        assert ends[0] == 3, c
        a, b, p, q = coords[:4]
        assert a[0] == b[0] and p[0] == q[0] and a[1] == q[1] and b[1] == p[1], c


def check_bars(font):
    cmap = font.getBestCmap()

    def stroke(c, index):
        coords, ends, flags = outline(font, cmap[ord(c)])
        start = ends[index - 1] + 1 if index else 0
        return [(coords[i][0], coords[i][1], flags[i] & 1) for i in range(start, ends[index] + 1)]

    def span(points):
        xs = [x for x, y, flag in points]
        return min(xs), max(xs)

    def relative(points):
        x0, y0, _ = points[0]
        return [(x - x0, y - y0, flag) for x, y, flag in points]

    assert relative(stroke("さ", 2)) == relative(stroke("た", 1))
    assert span(stroke("き", 3)) == span(stroke("き", 1))
    for letter, bottom in (("さ", 0), ("き", 1)):
        left, right = span(stroke(letter, bottom))
        lo, hi = span(stroke(letter, 2))
        assert left < lo < hi < right and lo - left == right - hi, letter

    for letter, guide in (("モ", "ニ"), ("ﾓ", "ﾆ")):
        stem = stroke(letter, 0)
        assert span(stem[6:10]) == span(stroke(guide, 0)), letter
        assert span(stroke(letter, 1)) == span(stroke(guide, 1)), letter
        assert stem[5][0] + stem[10][0] == font["hmtx"][cmap[ord(letter)]][0], letter

    # The bar and diagonal of SE meet in one stroke. At each transition
    # the two tangents must agree to within coordinate rounding.
    for letter in "セｾ":
        p = stroke(letter, 1)
        assert len(p) == 16, letter
        for i in (2, 6, 11, 15):
            x, y, on_curve = p[i]
            a, b, _ = p[i - 1]
            c, d, _ = p[(i + 1) % len(p)]
            u, v = x - a, y - b
            w, z = c - x, d - y
            assert on_curve and u*w + v*z > 0, letter
            assert abs(u*z - v*w) <= abs(u) + abs(v) + abs(w) + abs(z), letter


def compare_baseline(font, baseline):
    cmap = font.getBestCmap()
    assert cmap == baseline.getBestCmap()
    assert font.getGlyphOrder() == baseline.getGlyphOrder()
    expected = set(MARKED) | set("ぃいかきけこさせたにふりゕゖォオカセヒホモヵㇶㇹｫｵｶｾﾋﾎﾓ\u3099\u309a\u309b\u309c\uff9e\uff9f")
    expected.update(DOUBLE_GRAVES + "ẞ")
    changed = {
        chr(cp) for cp, name in cmap.items()
        if outline(font, name) != outline(baseline, name)
    }
    assert changed == expected, changed ^ expected
    widths = {
        chr(cp) for cp, name in cmap.items()
        if font["hmtx"][name][0] != baseline["hmtx"][name][0]
    }
    assert widths == (set(MARKED) - set("ゞヾ")) | set("モẞȈȉ"), widths
    print(f"{len(changed)} changed outlines and {len(widths)} changed advances against 1.1.0.")


def check_bold(regular):
    from fontTools.pens.areaPen import AreaPen

    path = TTF.with_name("MicromaJP-Bold.ttf")
    bold = TTFont(path, checkChecksums=2)
    web = TTFont(path.with_suffix(".woff2"), checkChecksums=2)
    for face in (bold, web):
        assert face.getBestCmap() == regular.getBestCmap()
        assert face.getGlyphOrder() == regular.getGlyphOrder()
        assert face["name"].getDebugName(1) == regular["name"].getDebugName(1)
        assert face["name"].getDebugName(2) == "Bold"
        assert face["name"].getDebugName(5) == "Version " + package_version()
        assert face["name"].getDebugName(6) == "MicromaJP-Bold"
        assert face["OS/2"].usWeightClass == 700 and face["head"].macStyle & 1
        assert face["OS/2"].fsSelection & 96 == 32
        assert face["head"].unitsPerEm == regular["head"].unitsPerEm
        assert face["hmtx"].metrics == bold["hmtx"].metrics
    regular_set, bold_set = regular.getGlyphSet(), bold.getGlyphSet()
    for name in bold.getGlyphOrder():
        assert outline(bold, name) == outline(web, name), name
        # Zero-width combining marks must stay zero-width. Include unencoded
        # alternatives and ligatures when checking the increase in ink.
        assert bool(bold["hmtx"][name][0]) == bool(regular["hmtx"][name][0]), name
        if regular["glyf"][name].numberOfContours:
            light, heavy = AreaPen(regular_set), AreaPen(bold_set)
            regular_set[name].draw(light)
            bold_set[name].draw(heavy)
            assert abs(heavy.value) > abs(light.value), name

    check_latin(bold, path)
    check_marks(bold, path)
    check_variants(bold)
    check_turns(bold)
    check_bars(bold)
    for c in "HIWNO":
        old, new = regular["glyf"][c], bold["glyf"][c]
        assert (old.yMin, old.yMax) == (new.yMin, new.yMax), c
    # A matching g curve alone is insufficient if the inner lip flattens.
    bend = bold["glyf"]["g"].coordinates
    assert bend[5][1] - bend[10][1] >= 140
    assert bend[6][1] == bend[5][1]
    assert bold["glyf"]["y"].numberOfContours == 1
    shaper = hb.Font(hb.Face(path.read_bytes()))
    buf = hb.Buffer()
    buf.add_str("ya")
    buf.guess_segment_properties()
    hb.shape(shaper, buf)
    advance = buf.glyph_positions[0].x_advance
    assert advance < bold["hmtx"]["y"][0]
    assert advance + bold["glyf"]["a"].xMin > bold["glyf"]["y"].xMax
    print("Bold matches Regular coverage. Both formats preserve the shared turns and marks.")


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
    check_latin(font)
    check_marks(font)
    check_turns(font)
    check_variants(font)
    check_bars(font)
    check_bold(font)
    if args.baseline:
        compare_baseline(font, TTFont(args.baseline))
    print("TTF and WOFF2 match. All 58 marked forms share their base and shape correctly.")


if __name__ == "__main__":
    main()
