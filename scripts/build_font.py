"""Extend the pinned Michroma TrueType without redrawing its original glyphs."""

from bisect import bisect_right
import copy
import json
import math
from pathlib import Path
from statistics import mean
import unicodedata

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup, buildSingleSubstSubtable
from fontTools.pens.basePen import BasePen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.woff2 import WOFF2FlavorData
import pathops

from kana import CAPITAL_GROUPS, HIRAGANA, KANA_GROUPS, KATAKANA, SMALL, VOICED_DRAWINGS, VOICED_HEIGHTS, VOICED_MARK_OFFSETS, VOICED_WIDTHS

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
INK_WIDTH = 1888  # Rounded median ink width of O, D, G, H, M and N.
SIDE_BEARING = 162  # Half the median gap of HH, HO and OO.
ADVANCE = INK_WIDTH + 2 * SIDE_BEARING
CAP_HEIGHT = 1536
X_HEIGHT = 1152
VERTICAL_STROKE = 192
HORIZONTAL_STROKE = 160
MARK_CLEARANCE = 64
MARK_STEP = 16
DOT_SIZE = 224
DOT_ADVANCE = EM // 2
DOT_RADIUS = 24
GRID_X = 86
GRID_Y = 80
GRID_TOP = 1520
CURVE_ERROR = 1.0
# The pen offset makes outside corners rounder than their centerlines.
# This handle gives the ink the upper-right shoulder profile of O, D, R and S.
CORNER_HANDLE = 0.86
ITERATION_MARKS = "ゝヽ"

HIRAGANA_CODES = (*range(0x3041, 0x3097), *range(0x3099, 0x30A0))
KATAKANA_CODES = tuple(range(0x30A1, 0x3100))
FULLWIDTH_CODES = tuple(range(0xFF01, 0xFF5F))
DAKUTEN = "\u3099"
HANDAKUTEN = "\u309a"
MARKS = {
    DAKUTEN: "M17.8 0L18.9 3 M20.7 0L21.8 3",
    HANDAKUTEN: "M19.43 0.8H19.97Q21.37 0.8 21.37 2.3V3.3Q21.37 4.8 19.97 4.8"
               "H19.43Q18.03 4.8 18.03 3.3V2.3Q18.03 0.8 19.43 0.8Z",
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


def kana_widths(font):
    cmap, glyphs = font.getBestCmap(), font["glyf"]
    widths = {
        chr(code): glyphs[name].xMax - glyphs[name].xMin
        for code, name in cmap.items()
        if ord("A") <= code <= ord("Z") or ord("0") <= code <= ord("9")
    }
    groups = {group: otRound(mean(widths[char] for char in group)) for group in CAPITAL_GROUPS}
    return {char: groups[group] for char, group in KANA_GROUPS.items()}


class CenterlinePen(BasePen):
    """Read the drawings and construct the broad hiragana shoulders."""

    def __init__(self, path, square_corners):
        super().__init__()
        self.path = path
        self.square_corners = square_corners

    def _moveTo(self, point):
        self.path.moveTo(*point)

    def _lineTo(self, point):
        self.path.lineTo(*point)

    def _curveToOne(self, first, second, end):
        self.path.cubicTo(*first, *second, *end)

    def _qCurveToOne(self, control, end):
        if self.square_corners:
            start = self._getCurrentPoint()
            first = tuple(a + (b - a) * CORNER_HANDLE for a, b in zip(start, control))
            second = tuple(a + (b - a) * CORNER_HANDLE for a, b in zip(end, control))
            self.path.cubicTo(*first, *second, *end)
        else:
            self.path.quadTo(*control, *end)

    def _closePath(self):
        self.path.close()


def centerlines(drawing, center=ADVANCE / 2, *, square_corners=False):
    strokes = pathops.Path()
    parse_path(drawing, CenterlinePen(strokes, square_corners))
    return strokes.transform(
        scaleX=GRID_X,
        scaleY=-GRID_Y,
        translateX=center - 12 * GRID_X,
        translateY=GRID_TOP,
    )


def align_terminal(ink, point, tangent, width, stretch=1):
    """Turn a diagonal butt cap into a horizontal or vertical cut."""
    dx, dy = (b - a for a, b in zip(point, tangent))
    if not dx or not dy:
        return ink
    length = math.hypot(dx, dy)
    unit = (dx / length, dy / length)
    normal = (-unit[1] * width / 2, unit[0] * width / 2)
    axis = 0 if abs(dx) > abs(dy) * stretch else 1
    for sign in (-1, 1):
        edge = tuple(a + sign * b for a, b in zip(point, normal))
        shift = -sign * normal[axis] / unit[axis]
        corner = tuple(a + shift * b for a, b in zip(edge, unit))
        wedge = pathops.Path()
        wedge.moveTo(*point)
        wedge.lineTo(*edge)
        wedge.lineTo(*corner)
        wedge.close()
        operation = pathops.PathOp.UNION if shift < 0 else pathops.PathOp.DIFFERENCE
        ink = pathops.op(ink, wedge, operation)
    return ink


def expand(strokes, *, angular=False, axis_caps=False):
    # Stretch the pen across the stems and keep the original centerline.
    vertical, horizontal = VERTICAL_STROKE, HORIZONTAL_STROKE
    scaled = strokes.transform(scaleY=vertical / horizontal)
    join = pathops.LineJoin.MITER_JOIN if angular else pathops.LineJoin.ROUND_JOIN
    if not axis_caps:
        scaled.stroke(vertical, pathops.LineCap.BUTT_CAP, join, 4)
        ink = scaled.transform(scaleY=horizontal / vertical)
        ink.convertConicsToQuads(CURVE_ERROR / 2)
        return ink

    ink = pathops.Path()
    for contour in scaled.contours:
        segments = list(contour)
        contour.stroke(vertical, pathops.LineCap.BUTT_CAP, join, 2)
        contour.convertConicsToQuads(CURVE_ERROR / 2)
        if segments[-1][0] != pathops.PathVerb.CLOSE:
            start = segments[0][1][0]
            first = segments[1][1][0]
            last_segment = segments[-1][1]
            last = last_segment[-2] if len(last_segment) > 1 else segments[-2][1][-1]
            end = last_segment[-1]
            contour = align_terminal(contour, start, first, vertical)
            contour = align_terminal(contour, end, last, vertical)
        ink.addPath(contour)
    ink = ink.transform(scaleY=horizontal / vertical)
    # The oval pen thins a slanted bar. Michroma draws its diagonals at the
    # full stem weight, so each run of straight diagonals is laid again with a
    # round pen and trimmed to the edges of the bars it joins.
    far = 4 * EM
    for contour in strokes.contours:
        segments = list(contour)
        is_open = segments[-1][0] != pathops.PathVerb.CLOSE
        nodes = [(None, segments[0][1][0])]
        nodes += [(verb, points[-1]) for verb, points in segments[1:] if points]
        slanted = [
            verb == pathops.PathVerb.LINE
            and abs(point[0] - nodes[index - 1][1][0]) > 1
            and abs(point[1] - nodes[index - 1][1][1]) > 1
            for index, (verb, point) in enumerate(nodes)
        ]
        index = 1
        while index < len(nodes):
            if not slanted[index]:
                index += 1
                continue
            first = index
            while index + 1 < len(nodes) and slanted[index + 1]:
                index += 1
            run = [nodes[k][1] for k in range(first - 1, index + 1)]
            trims = []
            for end, inner, neighbour in (
                (0, 1, nodes[first - 2][1] if first >= 2 else None),
                (-1, -2, nodes[index + 1][1] if index + 1 < len(nodes) and nodes[index + 1][0] == pathops.PathVerb.LINE else None),
            ):
                point, other = run[end], run[inner]
                if neighbour is None or (end == 0 and nodes[first - 1][0] not in (None, pathops.PathVerb.LINE)):
                    continue
                length = math.hypot(point[0] - other[0], point[1] - other[1])
                reach = tuple(a + (a - b) * 2 * vertical / length for a, b in zip(point, other))
                level = abs(neighbour[1] - point[1]) < 1
                if not level and abs(neighbour[0] - point[0]) >= 1:
                    continue
                run[end] = reach
                if level:
                    edge = point[1] + math.copysign(horizontal / 2, point[1] - other[1])
                    trims.append((-far, edge, far, edge + math.copysign(far, point[1] - other[1])))
                else:
                    edge = point[0] + math.copysign(vertical / 2, point[0] - other[0])
                    trims.append((edge, -far, edge + math.copysign(far, point[0] - other[0]), far))
                    cap = point[1] + math.copysign(horizontal / 2, point[1] - neighbour[1])
                    trims.append((-far, cap, far, cap + math.copysign(far, point[1] - neighbour[1])))
            bar = pathops.Path()
            bar.moveTo(*run[0])
            for point in run[1:]:
                bar.lineTo(*point)
            bar.stroke(vertical, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
            if is_open and first == 1:
                bar = align_terminal(bar, run[0], run[1], vertical, vertical / horizontal)
            if is_open and index == len(nodes) - 1:
                bar = align_terminal(bar, run[-1], run[-2], vertical, vertical / horizontal)
            for left, bottom, right, top in trims:
                box = pathops.Path()
                box.moveTo(left, bottom)
                box.lineTo(right, bottom)
                box.lineTo(right, top)
                box.lineTo(left, top)
                box.close()
                bar = pathops.op(bar, box, pathops.PathOp.DIFFERENCE)
            ink = pathops.op(ink, bar, pathops.PathOp.UNION)
            index += 1
    return ink


def fit_kana(char, drawing, height, *, width=INK_WIDTH):
    strokes = centerlines(drawing, square_corners=char in HIRAGANA)
    # Fit the centerlines before applying the pen so both sizes keep the same
    # weight. Diagonal caps can change the required allowance as they turn.
    ink = expand(strokes, angular=True, axis_caps=True)
    for _ in range(8):
        left, bottom, right, top = strokes.bounds
        ink_left, ink_bottom, ink_right, ink_top = ink.bounds
        if max(abs(width - (ink_right - ink_left)), abs(height - (ink_top - ink_bottom))) < 0.1:
            break
        strokes = strokes.transform(
            scaleX=1 + (width - (ink_right - ink_left)) / (right - left),
            scaleY=1 + (height - (ink_top - ink_bottom)) / (top - bottom),
        )
        ink = expand(strokes, angular=True, axis_caps=True)
    shift = {"translateX": SIDE_BEARING - ink.bounds[0], "translateY": -ink.bounds[1]}
    return strokes.transform(**shift), ink.transform(**shift)


def glyph_path(glyphs, name):
    path = pathops.Path()
    glyphs[name].draw(path.getPen(allow_open_paths=False), glyphs)
    return path


def outline(strokes):
    strokes.simplify(clockwise=True)
    pen = TTGlyphPen()
    strokes.draw(Cu2QuPen(pen, CURVE_ERROR))
    return pen.glyph()


def centered_bar(width, height, advance, radius=0):
    left = otRound((advance - width) / 2)
    bottom = (CAP_HEIGHT - height) // 2
    right, top = left + width, bottom + height
    path = pathops.Path()
    drawing = (
        f"M{left + radius} {bottom}H{right - radius}Q{right} {bottom} {right} {bottom + radius}"
        f"V{top - radius}Q{right} {top} {right - radius} {top}H{left + radius}"
        f"Q{left} {top} {left} {top - radius}V{bottom + radius}"
        f"Q{left} {bottom} {left + radius} {bottom}Z"
    ) if radius else f"M{left} {bottom}H{right}V{top}H{left}Z"
    parse_path(drawing, CenterlinePen(path, square_corners=True))
    return outline(path)


def component(glyphs, *parts):
    pen = TTGlyphPen(glyphs)
    for name, scale, x, y in parts:
        pen.addComponent(name, (scale, 0, 0, scale, x, y))
    return pen.glyph()


def add_japanese_substitutions(font, compositions):
    """Compose voiced kana and select the centered ellipsis in Japanese runs."""
    gsub = font["GSUB"].table
    lookups = gsub.LookupList.Lookup
    composition_index = len(lookups)
    lookups.append(buildLookup([buildLigatureSubstSubtable(compositions)]))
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
    ccmp_index = next(i for i, record in enumerate(features) if record.FeatureTag == "ccmp")
    for record in features:
        if record.FeatureTag == "ccmp":
            record.Feature.LookupListIndex.append(composition_index)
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
    kana.Script.DefaultLangSys.FeatureIndex = [ccmp_index, index]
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
    widths = kana_widths(font)
    for char, drawing in kana.items():
        if char in ITERATION_MARKS:
            ink = expand(centerlines(drawing), angular=True, axis_caps=True)
            advance = ADVANCE
        else:
            width = widths[char]
            _, ink = fit_kana(char, drawing, CAP_HEIGHT, width=width)
            advance = width + 2 * SIDE_BEARING
        map_char(char, outline(ink), advance)
    for char, base in SMALL.items():
        width = otRound(widths[base] * X_HEIGHT / CAP_HEIGHT)
        _, ink = fit_kana(base, kana[base], X_HEIGHT, width=width)
        map_char(char, outline(ink), width + 2 * SIDE_BEARING)

    for mark, drawing in MARKS.items():
        name = MARK_NAMES[mark]
        ink = expand(centerlines(drawing, square_corners=True), angular=True, axis_caps=True)
        ink = ink.transform(translateY=CAP_HEIGHT - ink.bounds[3])
        insert(name, outline(ink), 0)
        map_char(mark, component(glyphs, (name, 1, -ADVANCE, 0)), 0)
        map_char(chr(ord(mark) + 2), component(glyphs, (name, 1, -800, 0)))
    voiced_bodies = {}
    compositions = {}
    for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
        char = chr(code)
        pair = unicodedata.normalize("NFD", char)
        if len(pair) == 2 and pair[1] in MARK_NAMES:
            base, mark = pair
            body = glyph_name(base)
            width = widths.get(base, INK_WIDTH)
            advance = width + 2 * SIDE_BEARING
            if base in VOICED_DRAWINGS:
                if base not in voiced_bodies:
                    voiced_bodies[base] = f"{glyph_name(char)}.base"
                    body_width = otRound(width * VOICED_WIDTHS.get(base, 1))
                    body_height = otRound(CAP_HEIGHT * VOICED_HEIGHTS.get(base, 1))
                    _, ink = fit_kana(base, VOICED_DRAWINGS[base], body_height, width=body_width)
                    insert(voiced_bodies[base], outline(ink), advance)
                body = voiced_bodies[base]
            accent = MARK_NAMES[mark]
            x, y = VOICED_MARK_OFFSETS.get(char, (0, 0))
            x += SIDE_BEARING + width - glyphs[accent].xMax
            # Where the letter still reaches into the corner, the mark moves
            # right until it stands clear, and the advance grows with it.
            if char not in VOICED_MARK_OFFSETS:
                guard = glyph_path(glyphs, body)
                halo = glyph_path(glyphs, body)
                halo.stroke(2 * MARK_CLEARANCE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
                halo.convertConicsToQuads(0.25)
                guard = pathops.op(guard, halo, pathops.PathOp.UNION)
                sign = glyph_path(glyphs, accent)
                while pathops.op(guard, sign.transform(translateX=x, translateY=y), pathops.PathOp.INTERSECTION).area:
                    x += MARK_STEP
                advance = max(advance, x + glyphs[accent].xMax + SIDE_BEARING)
            map_char(char, component(glyphs, (body, 1, 0, 0), (accent, 1, x, y)), advance)
            compositions[glyph_name(base), glyph_name(mark)] = glyph_name(char)

    for char, drawing in PUNCTUATION.items():
        advance = EM if ord(char) in FULLWIDTH_CODES else ADVANCE
        glyph = outline(expand(centerlines(drawing, advance / 2)))
        if char == "…":
            insert("ellipsis.japanese", glyph)
        else:
            map_char(char, glyph, advance)
    map_char("・", centered_bar(DOT_SIZE, DOT_SIZE, DOT_ADVANCE, DOT_RADIUS), DOT_ADVANCE)
    map_char("ー", centered_bar(INK_WIDTH, HORIZONTAL_STROKE, ADVANCE))
    map_char("　", TTGlyphPen().glyph())
    for code in FULLWIDTH_CODES:
        if code in additions:
            continue
        base = original_cmap[code - 0xFEE0]
        glyph = glyphs[base]
        width = glyph.xMax - glyph.xMin
        scale = min(1, (EM - 128) / width)
        shift = otRound((EM - scale * (glyph.xMin + glyph.xMax)) / 2)
        map_char(chr(code), component(glyphs, (base, scale, shift, 0)), EM)

    missing = set(ALL_CODES) - additions.keys() - original_cmap.keys()
    if missing:
        raise ValueError(f"Missing drawing for {', '.join(f'U+{code:04X}' for code in sorted(missing))}")
    if additions.keys() & original_cmap.keys():
        raise ValueError("Japanese additions overlap the upstream cmap")
    for cmap in font["cmap"].tables:
        if cmap.isUnicode():
            cmap.cmap.update(additions)
    font.setGlyphOrder(order)
    add_japanese_substitutions(font, compositions)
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
        "kanaAdvances": {
            chr(code): metrics[additions[code]][0]
            for code in (*HIRAGANA_CODES, *KATAKANA_CODES)
            if unicodedata.category(chr(code)) == "Lo"
        },
        "metrics": {
            "advance": ADVANCE,
            "capHeight": font["OS/2"].sCapHeight,
            "inkWidth": INK_WIDTH,
            "stroke": VERTICAL_STROKE,
            "crossbar": HORIZONTAL_STROKE,
            "upm": font["head"].unitsPerEm,
            "xHeight": font["OS/2"].sxHeight,
        },
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
