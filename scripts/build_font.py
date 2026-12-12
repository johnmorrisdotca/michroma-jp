"""Extend the pinned Michroma TrueType without redrawing its original glyphs."""

from bisect import bisect_right
import copy
import json
from pathlib import Path
import unicodedata

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildSingleSubstSubtable
from fontTools.pens.basePen import BasePen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.woff2 import WOFF2FlavorData
import pathops

from kana import HIRAGANA, KATAKANA, SMALL

ROOT = Path(__file__).resolve().parents[1]
IDENTITY = json.loads((ROOT / "font.json").read_text(encoding="utf-8"))
FAMILY = IDENTITY["family"]
STYLE = IDENTITY["style"]
STEM = f"{FAMILY.replace(' ', '')}-{STYLE}"
PACKAGE = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
VERSION = PACKAGE["version"]
FONT_BUILD_OPTIONS = {"fontTools.ttLib.tables.otBase:USE_HARFBUZZ_REPACKER": False}

UPSTREAM = ROOT / "upstream" / "Michroma-Regular.ttf"
COPYRIGHT = (ROOT / "OFL.txt").read_text(encoding="utf-8").split("\n\n", 1)[0]
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org/open-font-license-official-text/"

EM = 2048
ADVANCE = 2207  # Median advance of H, O, M, N and D.
CAP_HEIGHT = 1536
X_HEIGHT = 1152
VERTICAL_STROKE = 192
HORIZONTAL_STROKE = 160
MARK_VERTICAL = 144
MARK_HORIZONTAL = 120
PERIOD_SIZE = 192
DOT_ADVANCE = EM // 2
DASH_WIDTH = otRound(ADVANCE * 832 / 1088)
GRID_X = 86
GRID_Y = 80
GRID_TOP = 1520
KANA_CENTER = ADVANCE / 2 - 32  # Balance the bearings across the kana set.
SMALL_WIDTH = 0.76
CURVE_ERROR = 1.0
CURVE_SHOULDER = 1.0
ITERATION_MARKS = "ゝヽ"

HIRAGANA_CODES = (*range(0x3041, 0x3097), *range(0x3099, 0x30A0))
KATAKANA_CODES = tuple(range(0x30A1, 0x3100))
FULLWIDTH_CODES = tuple(range(0xFF01, 0xFF5F))
DAKUTEN = "\u3099"
HANDAKUTEN = "\u309a"
MARKS = {
    DAKUTEN: "M19.55 0.3L20.65 2.8 M22.3 0.3L23.4 2.8",
    HANDAKUTEN: "M21 0.66H21.9Q22.9 0.66 22.9 1.75V2.2"
               "Q22.9 3.3 21.9 3.3H21Q20 3.3 20 2.2V1.75Q20 0.66 21 0.66Z",
}
MARK_NAMES = {DAKUTEN: "dakuten.kana", HANDAKUTEN: "handakuten.kana"}

PUNCTUATION = {
    "、": "M2.2 14.5C3.9 15.4 5.5 16.7 6.5 17.9",
    "。": "M4.7 13.3H5.7Q7.8 13.3 7.8 15.3V16Q7.8 18 5.7 18H4.7"
         "Q2.6 18 2.6 16V15.3Q2.6 13.3 4.7 13.3Z",
    "「": "M21.5 0.8H12.6V10.8",
    "」": "M2.5 18H11.4V8",
    "『": "M21.3 0.6H11.5V11.5H15.2V4.2H21.3Z",
    "』": "M2.7 18.4H12.5V7.5H8.8V14.8H2.7Z",
    "（": "M16.5 0.6Q12.4 3.2 12.4 9.5Q12.4 15.8 16.5 18.4",
    "）": "M7.5 0.6Q11.6 3.2 11.6 9.5Q11.6 15.8 7.5 18.4",
    "〈": "M18.2 0.6L12.3 9.5L18.2 18.4",
    "〉": "M5.8 0.6L11.7 9.5L5.8 18.4",
    "《": "M20.5 0.6L14.6 9.5L20.5 18.4 M15.7 0.6L9.8 9.5L15.7 18.4",
    "》": "M3.5 0.6L9.4 9.5L3.5 18.4 M8.3 0.6L14.2 9.5L8.3 18.4",
    "【": "M17.5 0.6H11.8V18.4H17.5 M13.6 0.6V18.4 M16 1.1L13.6 5.5 M16 17.9L13.6 13.5 "
          "M17.2 1.2C14.1 4.2 13.6 6.8 13.6 9.5C13.6 12.2 14.1 14.8 17.2 17.8",
    "】": "M6.5 0.6H12.2V18.4H6.5 M10.4 0.6V18.4 M8 1.1L10.4 5.5 M8 17.9L10.4 13.5 "
          "M6.8 1.2C9.9 4.2 10.4 6.8 10.4 9.5C10.4 12.2 9.9 14.8 6.8 17.8",
    "〔": "M18 0.6L12.1 4V15L18 18.4",
    "〕": "M6 0.6L11.9 4V15L6 18.4",
    "〜": "M2.2 10.8Q4.2 6.2 7.5 6.2C11.4 6.2 12.6 12.1 16.5 12.1Q19.8 12.1 21.8 7.5",
    "！": "M12 0.6V12.2 M10.9 17H13.1",
    "？": "M5.1 4.6Q5.1 1.1 10.3 1.1H13.5Q18.9 1.1 18.9 5"
          "Q18.9 7.2 15.1 8.8Q12 10.2 12 12.2 M10.9 17H13.1",
    "：": "M10.9 6.1H13.1 M10.9 13H13.1",
    "；": "M10.9 6.1H13.1 M12.8 12.2Q12.8 15.1 10.5 17",
    "…": "M4.9 9.5H7.1 M10.9 9.5H13.1 M16.9 9.5H19.1",
    "‥": "M7.9 9.5H10.1 M13.9 9.5H16.1",
    "｟": "M18.8 0.6Q14.7 3.2 14.7 9.5Q14.7 15.8 18.8 18.4"
          "M14.3 0.6Q10.2 3.2 10.2 9.5Q10.2 15.8 14.3 18.4",
    "｠": "M5.2 0.6Q9.3 3.2 9.3 9.5Q9.3 15.8 5.2 18.4"
          "M9.7 0.6Q13.8 3.2 13.8 9.5Q13.8 15.8 9.7 18.4",
}
ALL_CODES = tuple(sorted({
    *HIRAGANA_CODES, *KATAKANA_CODES, *FULLWIDTH_CODES, 0x3000,
    *(ord(char) for char in PUNCTUATION),
}))


def glyph_name(char):
    return f"uni{ord(char):04X}"


class CenterlinePen(BasePen):
    """Keep curve handle tension common while allowing local proportions."""

    def __init__(self, path):
        super().__init__()
        self.path = path

    def _moveTo(self, point):
        self.path.moveTo(*point)

    def _lineTo(self, point):
        self.path.lineTo(*point)

    def _curveToOne(self, first, second, end):
        start = self._getCurrentPoint()
        a = self._handle(start, first)
        b = self._handle(end, second)
        self.path.cubicTo(*a, *b, *end)

    def _qCurveToOne(self, control, end):
        start = self._getCurrentPoint()
        center = tuple((a + b) / 2 for a, b in zip(start, end))
        self.path.quadTo(*self._handle(center, control), *end)

    def _closePath(self):
        self.path.close()

    @staticmethod
    def _handle(anchor, control):
        return tuple(a + (c - a) * CURVE_SHOULDER for a, c in zip(anchor, control))


def centerlines(drawing, center=KANA_CENTER):
    strokes = pathops.Path()
    parse_path(drawing, CenterlinePen(strokes))
    return strokes.transform(
        scaleX=GRID_X,
        scaleY=-GRID_Y,
        translateX=center - 12 * GRID_X,
        translateY=GRID_TOP,
    )


def expand(strokes, vertical=VERTICAL_STROKE, horizontal=HORIZONTAL_STROKE):
    # Stretch the pen across the stems and keep the original centerline.
    ink = strokes.transform(scaleY=vertical / horizontal)
    ink.stroke(vertical, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    ink = ink.transform(scaleY=horizontal / vertical)
    ink.convertConicsToQuads(CURVE_ERROR / 2)
    return ink


def fit_kana(drawing, height):
    strokes = centerlines(drawing)
    if height == X_HEIGHT:
        strokes = strokes.transform(
            scaleX=SMALL_WIDTH,
            translateX=ADVANCE / 2 * (1 - SMALL_WIDTH),
        )
    _, bottom, _, top = strokes.bounds
    _, ink_bottom, _, ink_top = expand(strokes).bounds
    # Fit before stroking so both sizes keep the same pen. The difference in
    # bounds allows for the stroke caps and shoulders at each extreme.
    span = top - bottom
    allowance = (ink_top - ink_bottom) - span
    strokes = strokes.transform(scaleY=(height - allowance) / span)
    ink = expand(strokes)
    baseline_shift = -ink.bounds[1]
    return strokes.transform(translateY=baseline_shift), ink.transform(translateY=baseline_shift)


def outline(strokes):
    strokes.simplify(clockwise=True)
    pen = TTGlyphPen()
    strokes.draw(Cu2QuPen(pen, CURVE_ERROR))
    return pen.glyph()


def centered_bar(width, height, advance):
    left = otRound((advance - width) / 2)
    bottom = (CAP_HEIGHT - height) // 2
    pen = TTGlyphPen()
    pen.moveTo((left, bottom))
    pen.lineTo((left, bottom + height))
    pen.lineTo((left + width, bottom + height))
    pen.lineTo((left + width, bottom))
    pen.closePath()
    return pen.glyph()


def component(glyphs, *parts):
    pen = TTGlyphPen(glyphs)
    for name, scale, x in parts:
        pen.addComponent(name, (scale, 0, 0, scale, x, 0))
    return pen.glyph()


def add_japanese_ellipsis(font):
    """Use the centered ellipsis for Japanese runs and keep Michroma's for Latin."""
    gsub = font["GSUB"].table
    lookups = gsub.LookupList.Lookup
    lookup = buildLookup([buildSingleSubstSubtable({"ellipsis": "ellipsis.japanese"})])
    feature = otTables.FeatureRecord()
    feature.FeatureTag = "locl"
    feature.Feature = otTables.Feature()
    feature.Feature.FeatureParams = None
    feature.Feature.LookupListIndex = [len(lookups)]
    lookups.append(lookup)

    features = gsub.FeatureList.FeatureRecord
    index = bisect_right([record.FeatureTag for record in features], "locl")
    features.insert(index, feature)
    scripts = gsub.ScriptList.ScriptRecord
    for record in scripts:
        script = record.Script
        for lang in [script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)]:
            if lang is None:
                continue
            if lang.ReqFeatureIndex != 0xFFFF and lang.ReqFeatureIndex >= index:
                lang.ReqFeatureIndex += 1
            lang.FeatureIndex = [i + (i >= index) for i in lang.FeatureIndex]
        if record.ScriptTag in {"DFLT", "latn"}:
            japanese = otTables.LangSysRecord()
            japanese.LangSysTag = "JAN "
            japanese.LangSys = copy.deepcopy(script.DefaultLangSys)
            japanese.LangSys.FeatureIndex.append(index)
            script.LangSysRecord.append(japanese)
            script.LangSysRecord.sort(key=lambda r: r.LangSysTag)

    kana = otTables.ScriptRecord()
    kana.ScriptTag = "kana"
    kana.Script = otTables.Script()
    kana.Script.LangSysRecord = []
    kana.Script.DefaultLangSys = otTables.LangSys()
    kana.Script.DefaultLangSys.LookupOrder = None
    kana.Script.DefaultLangSys.ReqFeatureIndex = 0xFFFF
    kana.Script.DefaultLangSys.FeatureIndex = [index]
    scripts.append(kana)
    scripts.sort(key=lambda r: r.ScriptTag)


def build():
    font = TTFont(UPSTREAM, recalcTimestamp=False, cfg=FONT_BUILD_OPTIONS)
    order = list(font.getGlyphOrder())
    original_cmap = dict(font.getBestCmap())
    glyphs = font["glyf"]
    glyphs.padding = 4
    metrics = font["hmtx"].metrics
    additions = {}

    def insert(name, glyph, advance=ADVANCE):
        if name in glyphs:
            raise ValueError(f"Refusing to replace existing glyph {name}")
        glyphs[name] = glyph
        glyph.recalcBounds(glyphs)
        metrics[name] = (advance, getattr(glyph, "xMin", 0))
        order.append(name)

    def map_char(char, glyph, advance=ADVANCE):
        name = glyph_name(char)
        insert(name, glyph, advance)
        additions[ord(char)] = name

    kana = HIRAGANA | KATAKANA
    for char, drawing in kana.items():
        ink = expand(centerlines(drawing)) if char in ITERATION_MARKS else fit_kana(drawing, CAP_HEIGHT)[1]
        map_char(char, outline(ink))
    for char, base in SMALL.items():
        map_char(char, outline(fit_kana(kana[base], X_HEIGHT)[1]))

    for mark, drawing in MARKS.items():
        name = MARK_NAMES[mark]
        insert(name, outline(expand(centerlines(drawing), MARK_VERTICAL, MARK_HORIZONTAL)), 0)
        map_char(mark, component(glyphs, (name, 1, -ADVANCE)), 0)
        map_char(chr(ord(mark) + 2), component(glyphs, (name, 1, -800)))
    for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
        pair = unicodedata.normalize("NFD", chr(code))
        if len(pair) == 2 and pair[1] in MARK_NAMES:
            base, mark = pair
            map_char(chr(code), component(glyphs, (glyph_name(base), 1, 0), (MARK_NAMES[mark], 1, 0)))

    for char, drawing in PUNCTUATION.items():
        advance = EM if ord(char) in FULLWIDTH_CODES else ADVANCE
        glyph = outline(expand(centerlines(drawing, advance / 2)))
        if char == "…":
            insert("ellipsis.japanese", glyph)
        else:
            map_char(char, glyph, advance)
    map_char("・", centered_bar(PERIOD_SIZE, PERIOD_SIZE, DOT_ADVANCE), DOT_ADVANCE)
    map_char("ー", centered_bar(DASH_WIDTH, HORIZONTAL_STROKE, ADVANCE))
    map_char("　", TTGlyphPen().glyph())
    for code in FULLWIDTH_CODES:
        if code in additions:
            continue
        base = original_cmap[code - 0xFEE0]
        glyph = glyphs[base]
        width = glyph.xMax - glyph.xMin
        scale = min(1, (EM - 128) / width)
        shift = otRound((EM - scale * (glyph.xMin + glyph.xMax)) / 2)
        map_char(chr(code), component(glyphs, (base, scale, shift)), EM)

    missing = set(ALL_CODES) - additions.keys() - original_cmap.keys()
    if missing:
        raise ValueError(f"Missing drawing for {', '.join(f'U+{code:04X}' for code in sorted(missing))}")
    if additions.keys() & original_cmap.keys():
        raise ValueError("Japanese additions overlap the upstream cmap")
    for cmap in font["cmap"].tables:
        if cmap.isUnicode():
            cmap.cmap.update(additions)
    font.setGlyphOrder(order)
    add_japanese_ellipsis(font)
    font["head"].fontRevision = float(".".join(VERSION.split(".")[:2]))
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcCodePageRanges(font)
    font["OS/2"].updateFirstAndLastCharIndex(font)

    names = font["name"]
    names.removeNames(nameID=7)
    replacements = {
        0: COPYRIGHT,
        1: FAMILY,
        2: STYLE,
        3: f"{VERSION};{STEM}",
        4: f"{FAMILY} {STYLE}",
        5: f"Version {VERSION}",
        6: STEM,
        8: PACKAGE["author"],
        9: f"{names.getDebugName(9)}, {PACKAGE['author']}",
        13: LICENSE,
        14: LICENSE_URL,
    }
    for record in names.names:
        if record.nameID in replacements:
            record.string = replacements[record.nameID]

    target = ROOT / "fonts"
    target.mkdir(exist_ok=True)
    font.save(target / f"{STEM}.ttf")
    font.flavor = "woff2"
    # Retain raw TrueType glyph encoding in the compressed distribution too.
    font.flavorData = WOFF2FlavorData(transformedTables=set())
    font.save(target / f"{STEM}.woff2")
    (ROOT / "index.css").write_text(
        f'@font-face {{\n  font-family: "{FAMILY}";\n  font-style: normal;\n'
        f'  font-weight: 400;\n  font-display: swap;\n'
        f'  src: url("./fonts/{STEM}.woff2") format("woff2");\n}}\n',
        encoding="utf-8",
    )
    (ROOT / "font-data.json").write_text(json.dumps({
        "hiragana": "".join(map(chr, HIRAGANA_CODES)),
        "katakana": "".join(map(chr, KATAKANA_CODES)),
        "punctuation": "".join(dict.fromkeys(
            "　" + "".join(c for c in PUNCTUATION if ord(c) not in KATAKANA_CODES)
            + "".join(map(chr, FULLWIDTH_CODES)),
        )),
        "metrics": {
            "advance": ADVANCE,
            "capHeight": font["OS/2"].sCapHeight,
            "stroke": VERTICAL_STROKE,
            "crossbar": HORIZONTAL_STROKE,
            "upm": font["head"].unitsPerEm,
            "xHeight": font["OS/2"].sxHeight,
        },
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
