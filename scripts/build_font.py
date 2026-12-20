#!/usr/bin/env python3
"""Build Microma JP from the pinned Michroma and M PLUS 2 releases."""
import argparse
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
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
from fontTools.varLib.instancer import instantiateVariableFont

FAMILY = "Microma JP"
POSTSCRIPT = "MicromaJP-Regular"
VERSION = "1.110"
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
# The review proof moves existing points after spacing. The first number
# in each run indexes the pinned 1.100 outline. Keep the original curves,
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
        # Keep the base and advance in their 1.100 positions. Anchor the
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

    def install(self, font):
        original_order = list(font.getGlyphOrder())
        if set(original_order) & self.outlines.keys():
            raise ValueError("The upstream Latin font already contains an added glyph name.")

        glyf = font["glyf"]
        for name, glyph in self.outlines.items():
            glyf[name] = glyph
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
    parser.add_argument("--original", action="store_true",
                        help="Build the original 1.100 before loop and mark adjustments.")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)

    font = TTFont(source_file(args.cache, "Michroma-Regular.ttf"), recalcTimestamp=False)
    donor = TTFont(source_file(args.cache, "MPLUS2-Variable.ttf"))
    donor = instantiateVariableFont(donor, {"wght": WEIGHT}, inplace=True)

    outlines = KanaOutlines(donor)
    outlines.populate()
    if not args.original:
        outlines.apply_loop_review()
        outlines.compact_dakuten()
    mapping = outlines.install(font)
    install_combining_support(font, mapping)
    version = "1.100" if args.original else VERSION
    install_names(font, donor, version)
    font["head"].fontRevision = float(version)
    font["OS/2"].recalcUnicodeRanges(font)
    font.save(args.output)


if __name__ == "__main__":
    main()
