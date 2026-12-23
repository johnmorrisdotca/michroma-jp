#!/usr/bin/env python3
"""Build Microma JP from the pinned Michroma and M PLUS 2 releases."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

from fontTools.misc.transform import Transform
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.filterPen import DecomposingFilterPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, UNSCALED_COMPONENT_OFFSET
from fontTools.varLib.instancer import instantiateVariableFont

FAMILY = "Microma JP"
POSTSCRIPT = "MicromaJP-Regular"
ROOT = Path(__file__).resolve().parents[1]
# OpenType stores a numeric revision separately from the release string.
# Preserve it when only the package label changes.
FONT_REVISION = 1.600
ADVANCE = 2400
WIDTH = 2.4
HEIGHT = 1.90
BASELINE = 115
WEIGHT = 425

REVISION = "ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9"
SOURCES = {
    "Michroma-Regular.ttf": (
        "ofl/michroma/Michroma-Regular.ttf",
        "b62301163788bc5b7f8fcac0b74b184e34e1827e577b499ecb724da065098f87",
    ),
    "MPLUS2-Variable.ttf": (
        "ofl/mplus2/MPLUS2%5Bwght%5D.ttf",
        "2e4f45c2391355fb03195da4854ffbe85fea49bfdff5cc51020238083af6b75c",
    ),
}

# Coordinates in the 2048-unit output em, positive y toward the cap line.
# ロ keeps its two feet. コ and ヨ keep their open left edges.
DISPLAY_GLYPHS = {
    "ロ": (
        "M 192 25 V 1188 Q 192 1528 538 1528 H 1862 Q 2208 1528 2208 1188 "
        "V 25 H 2016 V 166 H 384 V 25 Z "
        "M 384 326 H 2016 V 1197 Q 2016 1368 1831 1368 H 569 "
        "Q 384 1368 384 1197 Z"
    ),
    "コ": (
        "M 236 1512 H 1848 Q 2186 1512 2186 1214 V 30 H 1994 V 151 H 236 "
        "V 311 H 1994 V 1201 Q 1994 1352 1825 1352 H 236 Z"
    ),
    "ヨ": (
        "M 265 1512 H 1848 Q 2186 1512 2186 1214 V 30 H 1994 V 151 H 236 "
        "V 311 H 1994 V 742 H 345 V 902 H 1994 V 1201 Q 1994 1352 1825 1352 "
        "H 265 Z"
    ),
    "ハ": (
        "M 203 113 Q 590 606 784 1428 L 969 1380 Q 775 554 368 23 Z "
        "M 1446 1380 L 1621 1452 L 2214 129 L 2038 61 Z"
    ),
    "ニ": "M 328 1340 H 2072 V 1500 H 328 Z M 210 53 H 2190 V 213 H 210 Z",
    "エ": (
        "M 325 1500 H 2075 V 1340 H 1296 V 213 H 2190 V 53 H 210 "
        "V 213 H 1104 V 1340 H 325 Z"
    ),
    "ー": "M 198 704 H 2202 V 864 H 198 Z",
    "・": (
        "M 1094 818 Q 1094 886 1162 886 H 1238 Q 1306 886 1306 818 V 750 "
        "Q 1306 682 1238 682 H 1162 Q 1094 682 1094 750 Z"
    ),
    "゠": "M 608 890 H 1792 V 1030 H 608 Z M 608 538 H 1792 V 678 H 608 Z",
    "ゟ": (
        "M 320 2 Q 790 516 1160 1540 L 1355 1494 Q 1296 1328 1228 1173 "
        "L 2067 988 L 2028 836 L 1160 1017 Q 1090 859 1003 710 "
        "Q 1191 803 1390 786 Q 1846 742 1846 416 Q 1846 62 1451 -24 "
        "Q 1110 -99 861 97 L 960 231 Q 1151 86 1416 132 "
        "Q 1654 184 1654 409 Q 1654 604 1366 632 Q 1094 653 854 482 "
        "Q 680 188 481 -93 Z"
    ),
    "ヿ": "M 380 1460 H 1980 V 18 H 1788 V 1300 H 380 Z",
}

RI_STROKES = (
    "M 232 1561 L 430 1550 Q 382 1323 382 1060 Q 382 834 415 645 H 215 Q 184 834 184 1061 Q 184 1328 232 1561 Z "
    "M 1560 1518 L 1758 1561 Q 1851 1257 1851 975 Q 1851 545 1544 292 "
    "Q 1232 56 620 33 L 587 183 Q 1131 207 1410 418 "
    "Q 1645 610 1645 981 Q 1645 1238 1560 1518 Z"
)

# The centre of ふ starts under a detached top stroke. Coordinates follow
# the spaced ふ glyph so the same drawing can serve the voiced forms.
FU_STROKES = (
    "M 698 1574 Q 1240 1537 1708 1430 L 1668 1294 "
    "Q 1189 1397 670 1434 Z "
    "M 1195 37 Q 1051 37 912.5 66 Q 774 95 660 151 L 732 286 "
    "Q 840 235 963.5 208.5 Q 1087 182 1208 183 Q 1320 185 1401 207.5 "
    "Q 1482 230 1526 271 Q 1570 312 1570 366 Q 1570 407 1545.5 443 "
    "Q 1521 479 1467 522 Q 1413 565 1323 625 Q 1231 687 1166 745.5 "
    "Q 1101 804 1066 864 Q 1031 924 1031 987 Q 1031 1120 1283 1240 "
    "L 1416 1119 Q 1250 1036 1250 995 Q 1250 951 1278 907.5 "
    "Q 1306 864 1363 816.5 Q 1420 769 1504 708 Q 1585 651 1649.5 595 "
    "Q 1714 539 1751.5 481.5 Q 1789 424 1789 356 Q 1789 262 1714.5 189.5 "
    "Q 1640 117 1506 77 Q 1372 37 1195 37 Z"
)

# Lower stroke contour, outer left point and start of the rising inner edge
# in the pinned, spaced kana. The original right terminals stay in place.
LOWER_TURNS = {
    "き": (1, 4, 15), "こ": (0, 4, 15), "に": (0, 4, 14),
    "さ": (0, 4, 15), "た": (2, 4, 15),
}

# Lower left corner of each accent in output units. All composed kana
# reuse their full-size, unshifted base and the same two combining marks.
MARK_ORIGINS = {
    "が": (1780, 1640), "ぎ": (1690, 1620), "ぐ": (1400, 850),
    "げ": (1810, 1600), "ご": (1450, 690), "ざ": (1710, 1570),
    "じ": (1200, 1070), "ず": (1840, 690), "ぜ": (1870, 1740),
    "ぞ": (1710, 1690), "だ": (1780, 1510), "ぢ": (1790, 1610),
    "づ": (1780, 1490), "で": (1710, 670), "ど": (1530, 1520),
    "ば": (1875, 1520), "び": (1840, 1420), "ぶ": (1950, 1390),
    "べ": (1660, 1050), "ぼ": (1720, 1700),
    "ゔ": (1640, 1510), "ゞ": (1420, 1090),
    "ガ": (1690, 1510), "ギ": (1800, 1520), "グ": (1790, 1590),
    "ゲ": (1770, 1500), "ゴ": (1640, 1660), "ザ": (1850, 1760),
    "ジ": (1770, 1490), "ズ": (1530, 1640), "ゼ": (1830, 1520),
    "ゾ": (1720, 1680), "ダ": (1790, 1600), "ヂ": (1800, 1740),
    "ヅ": (1720, 1680), "デ": (1730, 1690), "ド": (1140, 1090),
    "バ": (1740, 1300), "ビ": (1490, 1550), "ブ": (1680, 1620),
    "ベ": (1660, 1050), "ボ": (1810, 1540),
    "ヴ": (1580, 1500), "ヷ": (1590, 1630),
    "ヸ": (2080, 570), "ヹ": (1780, 1630), "ヺ": (1690, 1640),
    "ヾ": (1400, 1140),
}

# Use the same anchor for both marks on each base.
MARK_ORIGINS.update({
    circle: MARK_ORIGINS[ticks]
    for ticks, circle in zip("ばびぶべぼバビブベボ", "ぱぴぷぺぽパピプペポ", strict=True)
})

# The review proof moves existing points after spacing. The first number
# in each run indexes the pinned 1.1.0 outline. Keep the original curves,
# contour order, crossings and advance widths.
LOOP_POINTS = {
    "ぬ": [
        (0, [
            (1759, 0), (1629, 0), (1425, 83), (1308, 225), (1308, 320),
            (1308, 417), (1431, 569), (1645, 655), (1780, 655), (1927, 655),
            (2168, 552), (2385, 352), (2491, 224), (2359, 120), (2270, 239),
            (2090, 419), (1879, 512), (1769, 512), (1644, 512), (1495, 409),
            (1495, 322), (1495, 234), (1644, 133), (1769, 133), (1928, 133),
            (2151, 292), (2197, 426), (2179, 426), (2203, 476), (2217, 576),
            (2217, 666), (2217, 841), (1942, 1098),
        ]),
        (66, [
            (2089, 1208), (2412, 895), (2412, 668), (2412, 503),
            (2325, 279), (2144, 103), (1900, 0),
        ]),
    ],
    "ね": [
        (0, [
            (1669, 63), (1527, 63), (1311, 144), (1192, 292),
            (1192, 391), (1192, 488), (1308, 636), (1517, 718),
            (1654, 718), (1789, 718), (2030, 626), (2281, 419),
        ]),
        (14, [
            (2191, 251), (2027, 430), (1883, 535), (1740, 580), (1661, 580),
            (1533, 580), (1384, 479), (1384, 392), (1384, 304), (1537, 201),
            (1667, 201), (1816, 201), (2030, 341), (2144, 607),
        ]),
        (50, [(2347, 542), (2182, 231), (1876, 63)]),
    ],
}
VOICED_DISPLAY = {"ゴ": ("コ", "゙"), "バ": ("ハ", "゙"), "パ": ("ハ", "゚")}
SMALL_HIRAGANA = {"ゕ": "か", "ゖ": "け"}
SPACING_MARKS = {"゛": "゙", "゜": "゚", "ﾞ": "゙", "ﾟ": "゚"}
PUNCTUATION = "　、。々〈〉《》「」『』【】〔〕〖〗〘〙〚〛〜〝〟（）［］｛｝：；！？"
AINU_BASES = "クシストヌハヒフヘホムラリルレロ"

# Optical corrections in output units. Each entry moves the two complete
# contours of a dakuten or handakuten together, relative to its own base.
MARK_OFFSETS = {
    "が": (0, 24), "ぎ": (0, 416), "げ": (-20, 205), "ざ": (0, 400),
    "ず": (48, -48), "ぜ": (-20, 218), "ぞ": (0, 448), "だ": (0, 80),
    "ぢ": (120, 290), "づ": (-40, 162), "ど": (12, 24), "ば": (0, 182),
    "ぱ": (0, 320), "び": (0, 140), "ぴ": (20, 280), "ぶ": (168, 220),
    "ぷ": (160, 320), "ぼ": (0, 414), "ぽ": (0, 385), "ゔ": (160, 300),
    "ゞ": (48, 80),
    "ガ": (0, 240), "ギ": (48, 370), "グ": (-24, 300), "ゲ": (-36, 240),
    "ゴ": (0, 130), "ザ": (-80, 240), "ジ": (-20, 40), "ズ": (0, 324),
    "ゼ": (-60, 244), "ゾ": (0, 64), "ダ": (-24, 326), "ヂ": (80, 304),
    "ヅ": (-24, 60), "デ": (0, 420), "ビ": (0, 56), "ピ": (0, 200),
    "ブ": (0, 334), "プ": (0, 440), "ボ": (0, 380), "ポ": (0, 288),
    "ヴ": (-16, 240), "ヷ": (-60, 344), "ヸ": (204, -48), "ヹ": (0, 240),
    "ヺ": (-20, 240), "ainuSmallPu": (0, 280),
}
# Contour order is fixed by the pinned sources. Most marks are last.
MARK_START = {"げ": 2, "ぴ": 0, "ゞ": 0, "ガ": 0, "グ": 0, "ダ": 0}

DAKUTEN_START = MARK_START | {"ぐ": 0, "じ": 0, "べ": 0, "ド": 0, "ベ": 0}
# These historical kana need a little extra room above their top bar.
DAKUTEN_LIFT = {"ヹ": 55, "ヺ": 75}

# The visible strokes on each side determine the advance. Open diagonals
# need less space than vertical stems. Small kana retain extra breathing room.
SIDE_BEARINGS = {
    "イ": (82, 78), "ィ": (120, 112), "ノ": (100, 90),
    "ト": (184, 110), "ド": (184, 120), "ラ": (156, 140),
    "ス": (130, 130), "ズ": (130, 134), "ン": (112, 136),
    "ソ": (132, 136), "シ": (140, 136), "ツ": (134, 148),
    "ハ": (126, 126), "ヘ": (126, 126), "へ": (126, 126),
    "リ": (196, 196), "ロ": (192, 192), "レ": (188, 130),
    "ル": (132, 140), "ホ": (140, 140), "メ": (116, 118),
    "く": (140, 108), "し": (190, 126), "り": (184, 184),
}
SMALL_KANA = "ぁぃぅぇぉっゃゅょゎゕゖァィゥェォッャュョヮヵヶ"


def source_file(cache, file_name):
    remote, expected_hash = SOURCES[file_name]
    path = cache / file_name
    if not path.exists():
        url = f"https://raw.githubusercontent.com/google/fonts/{REVISION}/{remote}"
        with urlopen(url, timeout=45) as response:
            data = response.read()
        if sha256(data).hexdigest() != expected_hash:
            raise ValueError(f"Unexpected digest from {url}")
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f"Unexpected digest for {path}")
    return path


def transformed(pen, transform):
    return TransformPen(pen, transform)


def glyf_name(code_point):
    return f"uni{code_point:04X}"


def replace_contours(glyph, index, count, drawing):
    pen = TTGlyphPen(None)
    parse_path(drawing, pen)
    replacement = pen.glyph()
    splice_contours(glyph, index, count, replacement.coordinates,
                    replacement.flags, replacement.endPtsOfContours)


def splice_contours(glyph, index, count, points, flags, ends):
    start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
    end = glyph.endPtsOfContours[index + count - 1] + 1
    shift = len(points) - (end - start)
    glyph.coordinates = GlyphCoordinates(
        list(glyph.coordinates[:start]) + list(points)
        + list(glyph.coordinates[end:])
    )
    glyph.flags[start:end] = type(glyph.flags)("B", flags)
    glyph.endPtsOfContours = (
        glyph.endPtsOfContours[:index]
        + [start + offset for offset in ends]
        + [shift + offset for offset in glyph.endPtsOfContours[index + count:]]
    )
    glyph.numberOfContours = len(glyph.endPtsOfContours)


def contour_points(glyph, index):
    start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
    return glyph.coordinates[start:glyph.endPtsOfContours[index] + 1]


def x_span(points):
    xs = [x for x, _ in points]
    return min(xs), max(xs)


def fit_span(points, left, right):
    """Change a stroke's horizontal span without changing its vertical profile."""
    lo, hi = x_span(points)
    return [(left + round((x - lo) * (right - left) / (hi - lo)), y) for x, y in points]


def join_terminal(points, flags, height):
    """Meet a horizontal tangent and taper the height adjustment to the original tip."""
    tail = list(points)
    tip = next(i for i in range(1, len(tail)) if flags[i] & 1)
    if not flags[0] & 1 or tip < 2:
        raise ValueError("Expected a curve from the join to the terminal")
    lift = height - tail[0][1]
    for i in range(tip):
        x, y = tail[i]
        tail[i] = (x, y + round(lift * (tip - max(i, 1)) / (tip - 1)))
    return tail


class KanaOutlines:
    def __init__(self, donor):
        self.donor_cmap = donor.getBestCmap()
        self.donor_glyphs = donor.getGlyphSet()
        self.outlines = {}
        self.advances = {}

    def donor_shape(self, pen, letter, transform=Transform()):
        glyph = self.donor_glyphs[self.donor_cmap[ord(letter)]]
        stretch = Transform(WIDTH, 0, 0, HEIGHT, 0, BASELINE)
        destination = transformed(pen, transform.transform(stretch))
        glyph.draw(DecomposingFilterPen(destination, self.donor_glyphs))

    def existing_shape(self, pen, letter, transform):
        self.outlines[glyf_name(ord(letter))].draw(transformed(pen, transform), {})

    def voiced_display_shape(self, pen, letter):
        base, mark = VOICED_DISPLAY[letter]
        if base == "ハ":
            self.existing_shape(pen, base, Transform(0.92, 0, 0, 0.89, 20, 0))
            self.donor_shape(pen, mark, Transform(0.87, 0, 0, 0.87, 1720, 260))
        else:
            self.existing_shape(pen, base, Transform(0.92, 0, 0, 0.83, 20, 0))
            self.donor_shape(pen, mark, Transform(0.87, 0, 0, 0.87, 1660, 260))

    def add(self, letter, draw, advance=ADVANCE):
        name = glyf_name(ord(letter)) if len(letter) == 1 else letter
        pen = TTGlyphPen(None)
        draw(pen)
        self.outlines[name] = pen.glyph()
        self.advances[name] = advance

    def space_kana(self):
        for letter, offset in MARK_OFFSETS.items():
            name = glyf_name(ord(letter)) if len(letter) == 1 else letter
            glyph = self.outlines[name]
            index = MARK_START.get(letter, glyph.numberOfContours - 2)
            start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
            end = glyph.endPtsOfContours[index + 1] + 1
            dx, dy = offset
            for i in range(start, end):
                x, y = glyph.coordinates[i]
                glyph.coordinates[i] = x + dx, y + dy

        # Perform this after deriving the halfwidth and phonetic forms so
        # their alignments and fixed-width advances stay independent.
        for code in [*range(0x3041, 0x3097), *range(0x30A1, 0x30FB)]:
            letter = chr(code)
            name = glyf_name(code)
            glyph = self.outlines[name]
            glyph.recalcBounds({})
            margin = 200 if letter in SMALL_KANA else 164
            left, right = SIDE_BEARINGS.get(letter, (margin, margin))
            self.advances[name] = left + glyph.xMax - glyph.xMin + right
            glyph.coordinates.translate((left - glyph.xMin, 0))

    def compact_dakuten(self):
        # Keep the base and advance in their 1.1.0 positions. Anchor the
        # ticks at their lower edge so their tops come closer to the letter.
        for name, glyph in self.outlines.items():
            if not name.startswith("uni"):
                continue
            letter = chr(int(name[3:], 16))
            if unicodedata.normalize("NFKD", letter)[-1] != "\u3099":
                continue
            index = DAKUTEN_START.get(letter, glyph.numberOfContours - 2)
            start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
            end = glyph.endPtsOfContours[index + 1] + 1
            points = glyph.coordinates[start:end]
            xs, ys = zip(*points)
            center = (min(xs) + max(xs)) / 2
            bottom = min(ys)
            lift = DAKUTEN_LIFT.get(letter, 0)
            for i, (x, y) in enumerate(points, start):
                glyph.coordinates[i] = (
                    round(center + (x - center) * 0.66),
                    round(bottom + (y - bottom) * 0.59 + lift),
                )

    def populate(self):
        hiragana = range(0x3041, 0x30A0)
        katakana = range(0x30A0, 0x3100)
        standard = sorted({ord(c) for c in PUNCTUATION} | set(hiragana) | set(katakana))
        for code_point in standard:
            if not unicodedata.name(chr(code_point), None):
                continue
            letter = chr(code_point)
            if letter in DISPLAY_GLYPHS:
                self.add(letter, lambda pen: parse_path(
                    DISPLAY_GLYPHS[letter], Cu2QuPen(pen, max_err=2)
                ))
            elif letter in VOICED_DISPLAY:
                self.add(letter, lambda pen: self.voiced_display_shape(pen, letter))
            elif letter == "プ":
                # The source uses the circle to join two separated strokes.
                # Reuse the complete フ so lifting the circle leaves no break.
                def draw_pu(pen):
                    self.existing_shape(pen, "フ", Transform())
                    self.donor_shape(pen, "゚", Transform(dx=1710))
                self.add(letter, draw_pu)
            elif letter in SMALL_HIRAGANA:
                self.add(letter, lambda pen: self.donor_shape(
                    pen, SMALL_HIRAGANA[letter], Transform(0.76, 0, 0, 0.76, 288, 0)
                ))
            elif letter in "゙゚":
                self.add(letter, lambda pen: self.donor_shape(
                    pen, letter, Transform(dx=-690, dy=-60)
                ), advance=0)
            elif letter in SPACING_MARKS:
                self.add(letter, lambda pen: self.donor_shape(
                    pen, SPACING_MARKS[letter], Transform(dx=920)
                ))
            elif letter == "ヾ":
                def draw_voiced_iteration(pen):
                    self.donor_shape(pen, "ヽ", Transform(0.77, 0, 0, 0.77, 155, -5))
                    self.donor_shape(pen, "゙", Transform(dx=1330))
                self.add(letter, draw_voiced_iteration)
            else:
                self.add(letter, lambda pen: self.donor_shape(pen, letter))

        for offset, letter in enumerate(AINU_BASES):
            self.add(chr(0x31F0 + offset), lambda pen: self.existing_shape(
                pen, letter, Transform(0.73, 0, 0, 0.73, 324, 15)
            ))

        # Unicode compatibility characters used by legacy halfwidth inputs.
        for code_point in range(0xFF61, 0xFFA0):
            letter = chr(code_point)
            if letter in SPACING_MARKS:
                self.add(letter, lambda pen: self.donor_shape(
                    pen, SPACING_MARKS[letter], Transform(dx=105)
                ), advance=ADVANCE // 2)
            else:
                self.add(letter, lambda pen: self.existing_shape(
                    pen, unicodedata.normalize("NFKC", letter), Transform(0.5, 0, 0, 0.94, 0, 15)
                ), advance=ADVANCE // 2)

        def draw_ainu_p(pen):
            self.existing_shape(pen, "ㇷ", Transform(dx=-95))
            self.donor_shape(pen, "゚", Transform(0.75, 0, 0, 0.75, 1510, 35))

        self.add("ainuSmallPu", draw_ainu_p)
        self.space_kana()

    def apply_loop_review(self):
        for letter, runs in LOOP_POINTS.items():
            glyph = self.outlines[glyf_name(ord(letter))]
            for start, points in runs:
                for i, point in enumerate(points, start):
                    glyph.coordinates[i] = point

    def refine_hiragana(self):
        replace_contours(self.outlines[glyf_name(ord("り"))], 0, 1, RI_STROKES)
        replace_contours(self.outlines[glyf_name(ord("ふ"))], 0, 1, FU_STROKES)

        # Keep the curves from the first point to the inner tangent.
        # Closing here removes only the part that turns back up.
        for letter in "いぃ":
            glyph = self.outlines[glyf_name(ord(letter))]
            stop = glyph.endPtsOfContours[0] + 1
            glyph.coordinates = GlyphCoordinates(
                list(glyph.coordinates[:20]) + list(glyph.coordinates[stop:])
            )
            del glyph.flags[20:stop]
            glyph.endPtsOfContours = [end + 20 - stop for end in glyph.endPtsOfContours]

    def refine_katakana(self):
        # All sizes of HO end at the baseline with a straight vertical cut.
        for letter in "ホﾎㇹ":
            glyph = self.outlines[glyf_name(ord(letter))]
            old = contour_points(glyph, 0)
            bottom = min(y for x, y in old)
            left, right = old[14], old[15]
            points = [(left[0], bottom), left, right, (right[0], bottom)]
            splice_contours(glyph, 0, 1, points, [1] * 4, [3])

    def fit_ka_feet(self, source, flags):
        """Connect each KA upper stroke to the complete lowercase j foot."""
        # Use the full stroke weight for small katakana, as in ォ.
        # Each anchor gives the outer right edge and bottom of the foot.
        for letter, right, bottom, sx, sy in (
            ("か", 1724, 79, 1, 1), ("ゕ", 1385, 60, 0.76, 0.76),
            ("カ", 2081, 80, 1, 1), ("ヵ", 1738, 72, 1, 1),
            ("ｶ", 1057, 90, 0.5, 0.94),
        ):
            glyph = self.outlines[glyf_name(ord(letter))]
            foot = [
                (right + round((x - source[8][0]) * sx),
                 bottom + round((y - source[0][1]) * sy))
                for x, y in source
            ]
            if letter in "かゕ":
                # Retain the curved shoulder of the pinned hiragana outline.
                join = 656 if letter == "か" else 499
                top = ([(foot[5][0], join)] + list(glyph.coordinates[13:33])
                       + [(glyph.coordinates[32][0], join)])
                top_flags = [0] + list(glyph.flags[13:33]) + [0]
            else:
                # The first and last controls meet the foot vertically.
                top = {
                    "カ": [(1889, 613), (1908, 926), (1910, 1202), (164, 1202),
                          (164, 1347), (2111, 1347), (2111, 973), (2081, 624)],
                    "ヵ": [(1546, 570), (1564, 810), (1566, 955), (204, 955),
                          (204, 1099), (1762, 1099), (1762, 830), (1738, 580)],
                    "ｶ": [(961, 591), (971, 885), (972, 1145), (99, 1145),
                          (99, 1281), (1072, 1281), (1072, 930), (1057, 602)],
                }[letter]
                top_flags = [0, 0, 1, 1, 1, 1, 0, 0]
            points = foot[:6] + top + foot[8:]
            new_flags = list(flags[:6]) + top_flags + list(flags[8:])
            splice_contours(glyph, 0, 1, points, new_flags, [len(points) - 1])

    def fit_hiragana_bars(self):
        """Centre the bars on the existing bottom strokes, leaving both turns intact."""
        sa, ta, ki = (self.outlines[glyf_name(ord(c))] for c in "さたき")
        reference = contour_points(ta, 1)
        left, right = x_span(contour_points(sa, 0))
        lo, hi = x_span(reference)
        dx = round((left + right - lo - hi) / 2)
        old = contour_points(sa, 2)

        def mid_y(points):
            ys = [y for _, y in points]
            return (min(ys) + max(ys)) / 2

        dy = round(mid_y(old) - mid_y(reference))
        start = ta.endPtsOfContours[0] + 1
        splice_contours(sa, 2, 1, [(x + dx, y + dy) for x, y in reference],
                        ta.flags[start:start + len(reference)], [len(reference) - 1])

        # Keep the original difference in length between the two KI bars.
        left, right = x_span(contour_points(ki, 1))
        top, middle = contour_points(ki, 2), contour_points(ki, 3)
        a, b = x_span(top)
        c, d = x_span(middle)
        inset = round(((d - c) - (b - a)) / 2)
        bars = fit_span(top, left + inset, right - inset) + fit_span(middle, left, right)
        ki.coordinates[ki.endPtsOfContours[1] + 1:] = GlyphCoordinates(bars)

    def fit_se_corner(self, t):
        """Turn the t bend through 180 degrees and fit it to the angled bar of SE."""
        source = t.coordinates
        for letter, sx in (("セ", 1), ("ｾ", 0.5)):
            glyph = self.outlines[glyf_name(ord(letter))]
            low, high, end, right = contour_points(glyph, 1)
            diagonal = contour_points(glyph, 2)
            slope = (end[1] - high[1]) / (end[0] - high[0])
            thickness = high[1] - low[1] + slope * (low[0] - high[0])
            depth = thickness / (source[15][1] - source[0][1])

            # Fit the two axes independently. The outgoing stroke slopes left.
            # Compensate for its angle so that the join keeps its stroke weight.
            run = 0.85 * sx

            def turn(x, y):
                dx = (source[4][0] - x) * 1.125 * sx - run * y
                return dx, slope * dx - depth * y

            outside = [turn(x, y) for x, y in source[:5]]
            inside = [turn(x, y) for x, y in source[11:16]]
            x0 = right[0] - max(x for x, y in outside)
            y0 = high[1] + (x0 - high[0]) * slope
            outside = [(x0 + x, y0 + y) for x, y in outside]
            inside = [(x0 + x, y0 + y) for x, y in inside]

            def tangent(start, tip, control):
                # Intersect the outgoing tangent with the original tip tangent.
                a = run / (depth + slope * run)
                b = (control[0] - tip[0]) / (control[1] - tip[1])
                dy = (start[0] - tip[0] - a * (start[1] - tip[1])) / (b - a)
                return tip[0] + b * dy, tip[1] + dy

            outer = tangent(outside[-1], diagonal[-1], diagonal[-2])
            inner = tangent(inside[0], diagonal[0], diagonal[1])
            # One continuous contour replaces the two meeting at the old corner.
            stroke = [low, high] + outside + [outer, diagonal[-1], diagonal[0], inner] + inside
            flags = [1, 1] + list(t.flags[:5]) + [0, 1, 1, 0] + list(t.flags[11:16])
            points = [(round(x), round(y)) for x, y in stroke]
            splice_contours(glyph, 1, 2, points, flags, [len(points) - 1])

    def fit_mo_bars(self):
        """Use the widths and centre line of NI while keeping the t bend at full weight."""
        for letter, guide in (("モ", "ニ"), ("ﾓ", "ﾆ")):
            name, ref = glyf_name(ord(letter)), glyf_name(ord(guide))
            glyph, ni = self.outlines[name], self.outlines[ref]
            upper = x_span(contour_points(ni, 0))
            middle = x_span(contour_points(ni, 1))
            points = list(contour_points(glyph, 0))
            dx = round((sum(middle) - points[5][0] - points[10][0]) / 2)
            for i in range(16):
                x, y = points[i]
                points[i] = (x + dx, y)
            points[6:10] = fit_span(points[6:10], *upper)
            points[16:] = fit_span(points[16:], points[16][0] + dx, upper[1])
            bar = fit_span(contour_points(glyph, 1), *middle)
            glyph.coordinates = GlyphCoordinates(points + bar)
            self.advances[name] = self.advances[ref]

    def fit_rightward_turns(self, t):
        """Use the lower left corner of t where an upright turns to the right."""
        # Inner tangent of each source stroke, with its width and height scales.
        for letter, join, sx, sy in (
            ("せ", 13, 1, 1), ("セ", 13, 1, 1),
            ("ヒ", 13, 1, 1), ("モ", 17, 1, 1),
            ("ｾ", 13, 0.5, 0.94), ("ﾋ", 13, 0.5, 0.94),
            ("ﾓ", 17, 0.5, 0.94), ("ㇶ", 13, 0.73, 0.73),
        ):
            glyph = self.outlines[glyf_name(ord(letter))]
            old = contour_points(glyph, 0)
            flags = glyph.flags[:len(old)]
            bottom = old[0][1]
            left = old[5][0]
            # Copy the two curves verbatim in full size. Leave the crossbar
            # and upper stem in place and keep the original rise at the tip.
            corner = [
                (left + round((x - t.coordinates[4][0]) * sx),
                 bottom + round((y - t.coordinates[0][1]) * sy))
                for x, y in t.coordinates[:16]
            ]
            # The crossbar of MO is part of this same contour.
            top = list(old[6:join - 5])
            if len(top) != (6 if letter in "モﾓ" else 2):
                raise ValueError(f"Unexpected upper stroke in {letter}")
            top[-1] = (corner[11][0], top[-1][1])
            tail = join_terminal(old[join:], flags[join:], corner[15][1])
            points = corner[:5] + top + corner[11:16] + tail + [old[0]]
            new_flags = (list(t.flags[:5]) + list(flags[6:join - 5])
                         + list(t.flags[11:16]) + list(flags[join:]) + [flags[0]])
            splice_contours(glyph, 0, 1, points, new_flags, [len(points) - 1])

    def match_latin_turns(self, font):
        """Translate the quadratic descender curves from the pinned Latin outlines."""
        latin = font["glyf"]
        # The second contour of j includes its stem and both sides of the bend.
        # Keep the complete foot of j and adapt only the stem height.
        j = latin["j"]
        first = j.endPtsOfContours[0] + 1
        source = j.coordinates[first:]
        self.fit_ka_feet(source, j.flags[first:])
        self.fit_rightward_turns(latin["t"])
        self.fit_se_corner(latin["t"])
        self.fit_mo_bars()
        stem = (source[6][0] + source[7][0]) / 2
        floor = source[0][1]
        for letter, index, sx, sy in (
            ("け", 0, 1, 1), ("ゖ", 0, 0.76, 0.76), ("せ", 1, 1, 1),
            ("オ", 1, 1, 1), ("ォ", 1, 1, 1),
            ("ｵ", 1, 0.5, 0.94), ("ｫ", 1, 0.5, 0.94),
        ):
            glyph = self.outlines[glyf_name(ord(letter))]
            old = contour_points(glyph, index)
            top = max(y for x, y in old)
            bottom = min(y for x, y in old)
            centre = round(sum(x for x, y in old if y == top) / 2)
            points = [(centre + round((x - stem) * sx), bottom + round((y - floor) * sy))
                      for x, y in source]
            for i in (6, 7):
                points[i] = (points[i][0], top)
            splice_contours(glyph, index, 1, points, j.flags[first:], [len(points) - 1])

        # The first eleven points of g trace the outer and inner edges of
        # its lower left bend. Extend their horizontal tangents into the
        # existing upturn, keeping each kana's original end angle.
        g = latin["g"]
        bend = g.coordinates[:11]
        for letter, (index, left, join) in LOWER_TURNS.items():
            glyph = self.outlines[glyf_name(ord(letter))]
            old = contour_points(glyph, index)
            start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
            flags = glyph.flags[start:glyph.endPtsOfContours[index] + 1]
            if not (flags[0] & flags[left] & flags[join] & 1):
                raise ValueError(f"Unexpected lower stroke in {letter}")
            dx = old[left][0] - bend[5][0]
            dy = old[0][1] - bend[0][1]
            points = [(x + dx, y + dy) for x, y in bend]
            points.extend(join_terminal(old[join:], flags[join:], points[-1][1]))
            points.append(old[0])
            new_flags = list(g.flags[:11]) + list(flags[join:]) + [flags[0]]
            splice_contours(glyph, index, 1, points, new_flags, [len(points) - 1])

        self.fit_hiragana_bars()

    def fit_handakuten(self, thickness):
        """Centre a round handakuten in the dakuten box at the same height."""
        ticks = self.outlines[glyf_name(0x3099)]
        ticks.recalcBounds({})
        diameter = ticks.yMax - ticks.yMin
        left = (ticks.xMin + ticks.xMax - diameter) // 2

        def draw(pen):
            # Eight quadratic arcs per edge with opposite winding for the opening.
            for inset, direction in ((0, 1), (thickness, -1)):
                radius = diameter/2 - inset
                cx, cy = left + diameter/2, ticks.yMin + diameter/2
                diagonal = radius / 2**0.5
                tangent = radius * (2**0.5 - 1)
                x, y = radius, 0
                pen.moveTo((cx + x, cy))
                for _ in range(4):
                    def point(u, v):
                        return cx + (x*u + y*v)/radius, cy + direction*(y*u - x*v)/radius
                    pen.qCurveTo(point(radius, tangent), point(diagonal, diagonal))
                    pen.qCurveTo(point(tangent, radius), point(0, radius))
                    x, y = y, -x
                pen.closePath()

        self.add("\u309a", draw, advance=0)
        ring = self.outlines[glyf_name(0x309A)]
        ring.recalcBounds({})

        # Spacing and halfwidth marks inherit the same two contours.
        for c, reference in (("゜", "゛"), ("ﾟ", "ﾞ")):
            ref = self.outlines[glyf_name(ord(reference))]
            ref.recalcBounds({})
            offset = Transform(dx=ref.xMin-ticks.xMin, dy=ref.yMin-ticks.yMin)
            name = glyf_name(ord(c))
            self.add(c, lambda pen: self.existing_shape(pen, "\u309a", offset),
                     self.advances[name])

        # Preserve the small Ainu base and the centre of its original mark.
        pu = self.outlines["ainuSmallPu"]
        first = pu.numberOfContours - 2
        old = pu.coordinates[pu.endPtsOfContours[first-1]+1:]
        mid = sum(x_span(old)) / 2
        floor = min(y for _, y in old)
        cx = (ring.xMin + ring.xMax) / 2
        points = [(round(mid + .75*(x-cx)), round(floor + .75*(y-ring.yMin)))
                  for x, y in ring.coordinates]
        splice_contours(pu, first, 2, points, ring.flags, ring.endPtsOfContours)

    def fit_halfwidth_marks(self):
        """Replace the squeezed halfwidth full stop, comma and middle dot."""
        for c, mark, scale in (("｡", "ﾟ", 1), ("､", "ﾞ", 1.25)):
            old, new = self.outlines[glyf_name(ord(c))], self.outlines[glyf_name(ord(mark))]
            old.recalcBounds({})
            new.recalcBounds({})
            fit = Transform(scale, 0, 0, scale, old.xMin-scale*new.xMin, old.yMin-scale*new.yMin)
            self.add(c, lambda pen: self.existing_shape(pen, mark, fit), ADVANCE // 2)
        # One tick of the dakuten is the comma.
        comma = self.outlines[glyf_name(ord("､"))]
        tick = comma.endPtsOfContours[0] + 1
        comma.coordinates = GlyphCoordinates(comma.coordinates[:tick])
        del comma.flags[tick:]
        comma.endPtsOfContours = [tick - 1]
        comma.numberOfContours = 1

        dot = self.outlines[glyf_name(ord("・"))]
        dot.recalcBounds({})
        sy = 0.9 * (dot.xMax-dot.xMin) / (dot.yMax-dot.yMin)
        fit = Transform(0.9, 0, 0, sy, ADVANCE/4 - 0.45*(dot.xMin+dot.xMax), (0.94-sy)*(dot.yMin+dot.yMax)/2 + 15)
        self.add("･", lambda pen: self.existing_shape(pen, "・", fit), ADVANCE // 2)

    def compose_kana(self, *, ha_lift=0):
        ticks = self.outlines[glyf_name(0x3099)]
        mark_width = ticks.xMax - ticks.xMin
        for letter, (left, bottom) in MARK_ORIGINS.items():
            base, mark = unicodedata.normalize("NFD", letter)
            if base == "は":
                bottom += ha_lift
            base_name, mark_name = (glyf_name(ord(c)) for c in (base, mark))
            accent = self.outlines[mark_name]
            accent.recalcBounds({})
            pen = TTGlyphPen(self.outlines)
            pen.addComponent(base_name, Transform())
            pen.addComponent(mark_name, Transform(dx=left - ticks.xMin, dy=bottom - ticks.yMin))
            name = glyf_name(ord(letter))
            self.outlines[name] = pen.glyph()
            self.advances[name] = max(
                self.advances[base_name], left + mark_width + 140
            )

    def install(self, font):
        original_order = list(font.getGlyphOrder())
        if set(original_order) & self.outlines.keys():
            raise ValueError("The upstream Latin font already contains an added glyph name.")

        glyf = font["glyf"]
        for name, glyph in self.outlines.items():
            glyf[name] = glyph
        for name, glyph in self.outlines.items():
            glyph.recalcBounds(glyf)
            font["hmtx"][name] = (self.advances[name], getattr(glyph, "xMin", 0))

        font.setGlyphOrder(original_order + list(self.outlines))
        mapping = {int(name[3:], 16): name for name in self.outlines if name.startswith("uni")}
        for cmap in font["cmap"].tables:
            if cmap.isUnicode():
                cmap.cmap.update(mapping)
        return mapping


def install_combining_support(font, mapping):
    combinations = {
        (glyf_name(ord("ㇷ")), glyf_name(ord("゚"))): "ainuSmallPu",
    }
    for code_point, name in mapping.items():
        components = unicodedata.normalize("NFD", chr(code_point))
        if len(components) == 2 and components[-1] in "゙゚":
            key = tuple(mapping[ord(c)] for c in components)
            combinations[key] = name

    gsub = font["GSUB"].table
    lookup_index = len(gsub.LookupList.Lookup)
    gsub.LookupList.Lookup.append(buildLookup([buildLigatureSubstSubtable(combinations)]))
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    scripts = gsub.ScriptList
    default = next(rec for rec in scripts.ScriptRecord if rec.ScriptTag == "DFLT")
    feature_records = gsub.FeatureList.FeatureRecord
    default_ccmp_index = next(
        idx for idx in default.Script.DefaultLangSys.FeatureIndex
        if feature_records[idx].FeatureTag == "ccmp"
    )
    ccmp = feature_records[default_ccmp_index].Feature
    ccmp.LookupListIndex.append(lookup_index)
    ccmp.LookupCount = len(ccmp.LookupListIndex)

    kana = otTables.ScriptRecord()
    kana.ScriptTag = "kana"
    kana.Script = deepcopy(default.Script)
    kana.Script.DefaultLangSys.FeatureIndex = [default_ccmp_index]
    kana.Script.DefaultLangSys.FeatureCount = 1
    scripts.ScriptRecord.append(kana)
    scripts.ScriptRecord.sort(key=lambda record: record.ScriptTag)
    scripts.ScriptCount = len(scripts.ScriptRecord)

    classes = font["GDEF"].table.GlyphClassDef.classDefs
    classes.update({mapping[0x3099]: 3, mapping[0x309A]: 3, "ainuSmallPu": 2})


def capital_sharp_s(font):
    """Build a capital-height ẞ with the shoulder of ß and lower bowl of B."""
    glyf = font["glyf"]
    bowl = glyf["B"].coordinates
    shoulder = glyf["germandbls"].coordinates.copy()
    shoulder.translate((bowl[0][0] - shoulder[0][0], 0))
    pen = TTGlyphPen(None)
    pen.moveTo(bowl[0])
    pen.lineTo(shoulder[1])
    pen.qCurveTo(*shoulder[2:5])
    pen.qCurveTo(*shoulder[5:7])

    # Parallel diagonal edges connect the cap bar to the open lower bowl.
    pen.lineTo((1824, 1536))
    pen.lineTo((1824, 1376))
    pen.lineTo((1168, 896))
    pen.lineTo((1279, 896))
    pen.qCurveTo((1465, 896), (1723, 850), (1895, 746), (1984, 572), bowl[12])
    pen.qCurveTo(*bowl[13:18])
    pen.lineTo((640, 0))
    pen.lineTo((640, 160))
    pen.lineTo(bowl[30])
    pen.qCurveTo(*bowl[31:36])
    pen.qCurveTo(*bowl[36:41])
    pen.lineTo((928, 736))
    pen.lineTo((928, 896))
    pen.lineTo((1584, 1376))

    pen.lineTo(shoulder[57])
    pen.qCurveTo(*shoulder[58:60])
    pen.qCurveTo(*shoulder[60:63])
    pen.qCurveTo(*shoulder[63:65])
    pen.lineTo((384, 0))
    pen.closePath()
    name = font.getBestCmap()[ord("ẞ")]
    glyf[name] = pen.glyph()
    font["hmtx"][name] = font["hmtx"]["B"]
    font["GDEF"].table.GlyphClassDef.classDefs[name] = 1


def double_graves(font):
    """Place two copies of Michroma's grave at each letter's top anchor."""
    cmap, glyf = font.getBestCmap(), font["glyf"]
    marks = font["GPOS"].table.LookupList.Lookup[2].SubTable[0]
    grave = cmap[0x0300]
    mark = marks.MarkArray.MarkRecord[marks.MarkCoverage.glyphs.index(grave)]
    accent = glyf[grave]
    mid_x = (accent.xMin + accent.xMax) / 2
    mid_y = (accent.yMin + accent.yMax) / 2

    for letter in "ȀȁȄȅȈȉȌȍȐȑȔȕ":
        base, _ = unicodedata.normalize("NFD", letter)
        base_name = cmap[ord("ı" if base == "i" else base)]
        record = marks.BaseArray.BaseRecord[marks.BaseCoverage.glyphs.index(base_name)]
        anchor = record.BaseAnchor[mark.Class]
        advance, _ = font["hmtx"][base_name]
        shift = 0
        # Steepen each stroke slightly to keep the two cuts distinct. On I/i
        # reserve enough side space for adjacent pairs, including Ȉȉ.
        sx, sy, shear, offset = 13/16, 29/32, 5/32, 224
        if base in "Ii":
            sx, sy, shear, offset = 3/4, 7/8, 1/4, 184
            shift, advance = (832 - advance) // 2, 832

        x = round(anchor.XCoordinate + shift - sx * mid_x - shear * mid_y)
        y = round(anchor.YCoordinate - mark.MarkAnchor.YCoordinate + (1 - sy) * accent.yMin)
        pen = TTGlyphPen(glyf)
        pen.addComponent(base_name, (1, 0, 0, 1, shift, 0))
        for dx in (-offset, offset):
            pen.addComponent(grave, (sx, 0, shear, sy, x + dx, y))
        name = cmap[ord(letter)]
        glyph = pen.glyph()
        for component in glyph.components[1:]:
            component.flags |= UNSCALED_COMPONENT_OFFSET
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        font["hmtx"][name] = advance, glyph.xMin


def package_version():
    version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError("Expected a MAJOR.MINOR.PATCH version in package.json")
    return version


def install_names(font, donor, version):
    names = font["name"]
    platforms = {(rec.platformID, rec.platEncID, rec.langID) for rec in names.names}
    copyright_notice = "\n".join([names.getDebugName(0), donor["name"].getDebugName(0)])
    replacements = {
        0: copyright_notice,
        1: FAMILY,
        2: "Regular",
        3: f"{version};{POSTSCRIPT}",
        4: f"{FAMILY} Regular",
        5: f"Version {version}",
        6: POSTSCRIPT,
        10: "Based on Michroma by Vernon Adams and M PLUS 2 by the M+ FONTS Project.",
        16: FAMILY,
        17: "Regular",
    }
    names.names = [
        record for record in names.names if record.nameID not in {*replacements, 7, 8, 9, 11, 12}
    ]
    for platform in platforms:
        for name_id, value in replacements.items():
            names.setName(value, name_id, *platform)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".font-sources"))
    parser.add_argument("--output", type=Path, default=Path(f"{POSTSCRIPT}.ttf"))
    revisions = parser.add_mutually_exclusive_group()
    revisions.add_argument("--original", action="store_true",
                           help="Reproduce the archived proof before loop and mark adjustments.")
    revisions.add_argument("--ticks-only", action="store_true",
                           help="Reproduce the archived proof with loop changes and compact ticks.")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)

    font = TTFont(source_file(args.cache, "Michroma-Regular.ttf"), recalcTimestamp=False)
    donor = TTFont(source_file(args.cache, "MPLUS2-Variable.ttf"))
    donor = instantiateVariableFont(donor, {"wght": WEIGHT}, inplace=True)

    outlines = KanaOutlines(donor)
    outlines.populate()
    # The two archived proof modes reproduce the original files byte for byte.
    version, revision = "1.100", 1.100
    if not args.original:
        version, revision = "1.110", 1.110
        outlines.apply_loop_review()
        outlines.compact_dakuten()
        if not args.ticks_only:
            version, revision = package_version(), FONT_REVISION
            outlines.refine_hiragana()
            outlines.refine_katakana()
            outlines.match_latin_turns(font)
            outlines.fit_handakuten(thickness=76)
            outlines.fit_halfwidth_marks()
            outlines.compose_kana()
            capital_sharp_s(font)
            double_graves(font)
    mapping = outlines.install(font)
    install_combining_support(font, mapping)
    install_names(font, donor, version)
    font["head"].fontRevision = revision
    font["OS/2"].recalcUnicodeRanges(font)
    font.save(args.output)


if __name__ == "__main__":
    main()
