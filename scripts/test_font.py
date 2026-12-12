import json
import math
from statistics import mean, median
import unittest
import unicodedata

from fontTools.misc.bezierTools import quadraticPointAtT
from fontTools.misc.roundTools import otRound
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import pathops
from PIL import Image, ImageChops, ImageDraw, ImageFont

from build_font import (
    ADVANCE, ALL_CODES, CAP_HEIGHT, COPYRIGHT, EM, FAMILY, FULLWIDTH_CODES,
    HIRAGANA_CODES, HORIZONTAL_STROKE, ITERATION_MARKS, KATAKANA_CODES,
    LICENSE, LICENSE_URL, MARK_NAMES, MARKS, PACKAGE, PUNCTUATION, ROOT, SIDE_BEARING,
    STEM, STYLE, UPSTREAM, VERSION, VERTICAL_STROKE, X_HEIGHT,
    centerlines, expand, fit_kana, glyph_name, kana_widths,
)
from kana import CAPITAL_GROUPS, HIRAGANA, KANA_GROUPS, KATAKANA, SMALL, VOICED_DRAWINGS, VOICED_MARK_OFFSETS
from pictures import GOJUON, KATAKANA_GOJUON, PAIR_ROWS

MARK_CLEARANCE = 64
OUTLINE_TOLERANCE = 3
KANA_LETTERS = "".join(
    char for char in map(chr, HIRAGANA_CODES + KATAKANA_CODES)
    if unicodedata.category(char) == "Lo"
)

# These crowns are assembled from unadorned vertical stems, like the top of
# Michroma's I or L. Each stem has a full flat cut of one stem weight.
STEM_CROWNS = "いぃしじとどばぱりヒビピリレ"

# The entries give the minimum span and maximum center offset of the specified
# third. A single isolated diagonal or stem naturally leaves open space.
UPPER_THIRD = {
    "く": (0.65, 0.18),                       # right-opening angle / 右側が開いた折れ線
    "ぐ": (0.80, 0.10),                       # space for dakuten / 濁点のための空間
    "し": (0.12, 0.45),                       # L-like stem / L と同じ縦線
    "とど": (0.79, 0.10),                     # a single stem above the bowl / 椀形の上の縦線
    "へヘハ": (0.50, 0.10),                   # converging diagonals / 上部に集まる斜線
    "ん": (0.65, 0.18),                       # arch below the upper diagonal / 斜線より下の弧
    "イ": (0.65, 0.18),                       # offset ends of a diagonal / 斜線の左右の端
    "ト": (0.27, 0.34),                       # stem above the arm / 腕より上の縦線
    "ノ": (0.41, 0.31),                       # one diagonal / 一本の斜線
    "ム": (0.40, 0.08),                       # open apex / 開いた頂部
    "ヿ": (0.70, 0.15),                       # arm below the upper bar / 上の横線より下の腕
}
LOWER_THIRD = {
    "くぐ": (0.65, 0.18),                     # right-opening angle / 右側が開いた折れ線
    "アソツナ": (0.38, 0.31),                 # leftward diagonal landing / 左に下りる斜線
    "イケゲジヅテデ": (0.39, 0.15),            # one lower stem or diagonal / 一本の下部の縦線・斜線
    "シン": (0.42, 0.21),                     # one rising diagonal / 一本の上り斜線
    "ノ": (0.41, 0.31),                       # one diagonal / 一本の斜線
    "フワヲ": (0.66, 0.18),                   # left-sloping open bowls / 左に下りる開いた形
    "マ": (0.55, 0.23),                       # descending right arm / 右に下りる腕
    "レ": (0.55, 0.23),                       # rising right arm / 右に上がる腕
    "ヿ": (0.63, 0.19),                       # arm above the lower bar / 下の横線より上の腕
}


def as_path(glyph_set, name):
    path = pathops.Path()
    glyph_set[name].draw(path.getPen(glyph_set, allow_open_paths=False))
    return path


def glyph_records(font):
    glyf = font.reader["glyf"]
    offsets = font["loca"].locations
    return {
        name: glyf[offsets[index]:offsets[index + 1]]
        for index, name in enumerate(font.getGlyphOrder())
    }


def edges(contour):
    for verb, points in contour:
        if verb == pathops.PathVerb.MOVE:
            start = current = points[0]
        elif verb == pathops.PathVerb.CLOSE:
            if current != start:
                yield pathops.PathVerb.LINE, (current, start)
        else:
            yield verb, (current, *points)
            current = points[-1]


def flat_runs(path, guide, tolerance):
    intervals = []
    for contour in path.contours:
        for verb, (start, *rest) in edges(contour):
            if verb != pathops.PathVerb.LINE:
                continue
            x, y = start
            end, end_y = rest[0]
            if y == end_y and abs(y - guide) <= tolerance:
                intervals.append((y, min(x, end), max(x, end)))
    runs = []
    for y, start, end in sorted(intervals):
        if runs and y == runs[-1][0] and start <= runs[-1][2]:
            _, previous_start, previous_end = runs[-1]
            runs[-1] = y, previous_start, max(previous_end, end)
        else:
            runs.append((y, start, end))
    return [end - start for _, start, end in runs]


def ink_band(path, low, high):
    left, _, right, _ = path.bounds
    band = pathops.Path()
    band.moveTo(left - 1, low)
    band.lineTo(left - 1, high)
    band.lineTo(right + 1, high)
    band.lineTo(right + 1, low)
    band.close()
    return pathops.op(path, band, pathops.PathOp.INTERSECTION).bounds[::2]


def interpolate(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def tangent_at(points, t):
    while len(points) > 2:
        points = tuple(interpolate(a, b, t) for a, b in zip(points, points[1:]))
    return points


def samples(points):
    for t in (0.2, 0.35, 0.5, 0.65, 0.8):
        a, b = tangent_at(points, t)
        length = math.dist(a, b)
        if length:
            yield interpolate(a, b, t), ((a[1] - b[1]) / length, (b[0] - a[0]) / length)


def cross_section(outline, center, normal):
    def limit(direction):
        low, high = 0, VERTICAL_STROKE
        for _ in range(12):
            distance = (low + high) / 2
            point = tuple(value + direction * distance * delta for value, delta in zip(center, normal))
            if outline.contains(point):
                low = distance
            else:
                high = distance
        return (low + high) / 2

    return limit(-1), limit(1)


def chords(points):
    if len(points) == 2:
        return [points]
    positions = [interpolate(*tangent_at(points, i / 24), i / 24) for i in range(25)]
    return list(zip(positions, positions[1:]))


def distance_to_line(point, line):
    a, b = line
    direction = tuple(y - x for x, y in zip(a, b))
    length = math.dist(a, b)
    if not length:
        return math.dist(point, a)
    projection = sum((x - y) * d for x, y, d in zip(point, a, direction)) / length ** 2
    return math.dist(point, interpolate(a, b, min(1, max(0, projection))))


def quarter_turns(path):
    """Measure the tangent extents and diagonal depth of orthogonal turns."""
    for contour in path.contours:
        segments = list(edges(contour))
        for index, (verb, incoming) in enumerate(segments):
            if verb != pathops.PathVerb.LINE:
                continue
            curves = []
            for offset in range(1, len(segments)):
                verb, outgoing = segments[(index + offset) % len(segments)]
                if verb != pathops.PathVerb.QUAD:
                    break
                curves.append(outgoing)
            if not curves or verb != pathops.PathVerb.LINE:
                continue
            ix, iy = (b - a for a, b in zip(*incoming))
            ox, oy = (b - a for a, b in zip(*outgoing))
            x, y = curves[0][0]
            dx, dy = (b - a for a, b in zip(curves[0][0], curves[-1][-1]))
            if min(abs(dx), abs(dy)) < 100:
                continue
            if iy == ox == 0 and ix * dx > 0 and oy * dy > 0:
                axis = 1
            elif ix == oy == 0 and iy * dy > 0 and ox * dx > 0:
                axis = 0
            else:
                continue
            for curve in curves:
                end_x, end_y = curve[-1]
                if (end_x - x) / dx + (end_y - y) / dy < 1:
                    continue
                low, high = 0, 1
                # Find where the curve crosses the diagonal of its tangent box.
                for _ in range(12):
                    t = (low + high) / 2
                    px, py = quadraticPointAtT(*curve, t)
                    progress = (px - x) / dx, (py - y) / dy
                    if sum(progress) < 1:
                        low = t
                    else:
                        high = t
                yield abs(dx), abs(dy), progress[axis], ix * oy - iy * ox < 0
                break


class FontTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = TTFont(UPSTREAM)
        cls.ttf = TTFont(ROOT / "fonts" / f"{STEM}.ttf")
        cls.web = TTFont(ROOT / "fonts" / f"{STEM}.woff2")

    @classmethod
    def tearDownClass(cls):
        for font in (cls.original, cls.ttf, cls.web):
            font.close()

    def test_character_coverage_and_upstream_glyph_bytes(self):
        charset = {
            *range(0x3041, 0x3097), *range(0x3099, 0x30A0), *range(0x30A1, 0x3100),
            *range(0xFF01, 0xFF5F), *map(ord, "、。「」『』（）〈〉《》【】〔〕〜！？：；…‥　"),
        }
        old_cmap = self.original.getBestCmap()
        old_records = glyph_records(self.original)
        for font in (self.ttf, self.web):
            with self.subTest(flavor=font.flavor):
                cmap = font.getBestCmap()
                self.assertFalse(charset - cmap.keys())
                self.assertFalse(set(range(0x4E00, 0xA000)) & cmap.keys())
                self.assertEqual({code: cmap[code] for code in old_cmap}, old_cmap)
                records = glyph_records(font)
                self.assertEqual({name: records[name] for name in old_records}, old_records)
                self.assertEqual(
                    {name: font["hmtx"][name] for name in old_records}, self.original["hmtx"].metrics,
                )

    def test_metrics_and_embedded_license(self):
        widths = kana_widths(self.original)
        names = {0: COPYRIGHT, 1: FAMILY, 2: STYLE, 4: f"{FAMILY} {STYLE}",
                 5: f"Version {VERSION}", 6: STEM, 8: PACKAGE["author"],
                 9: f"Vernon Adams, {PACKAGE['author']}", 13: LICENSE, 14: LICENSE_URL}
        for font in (self.ttf, self.web):
            with self.subTest(flavor=font.flavor):
                for name_id, expected in names.items():
                    records = [r.toUnicode() for r in font["name"].names if r.nameID == name_id]
                    self.assertTrue(records)
                    self.assertTrue(all(record == expected for record in records), records)
                self.assertEqual(font["head"].unitsPerEm, EM)
                self.assertEqual(font["hhea"].ascent, self.original["hhea"].ascent)
                self.assertEqual(font["hhea"].descent, self.original["hhea"].descent)
                self.assertEqual(font["OS/2"].sCapHeight, 1536)
                self.assertEqual(font["OS/2"].sxHeight, 1152)
                cmap, metrics = font.getBestCmap(), font["hmtx"]
                for code in ALL_CODES:
                    if code == 0x2026:
                        continue
                    if code == ord("・"):
                        self.assertEqual(metrics[cmap[code]][0], EM // 2)
                        continue
                    char = chr(code)
                    base = unicodedata.normalize("NFD", SMALL.get(char, char))[0]
                    advance = ADVANCE
                    if code in FULLWIDTH_CODES:
                        advance = EM
                    elif base in widths:
                        width = widths[base]
                        if char in SMALL:
                            width = otRound(width * X_HEIGHT / CAP_HEIGHT)
                        advance = width + 2 * SIDE_BEARING
                    self.assertEqual(metrics[cmap[code]][0], 0 if code in (0x3099, 0x309A) else advance)
                self.assertEqual(metrics["ellipsis.japanese"][0], ADVANCE)
                self.assertEqual(font["glyf"][cmap[0x3000]].numberOfContours, 0)
                self.assertTrue(font["OS/2"].ulCodePageRange1 & (1 << 17))

    def test_kana_fit_upstream_capital_and_lowercase_metrics(self):
        original_cmap = self.original.getBestCmap()
        originals = self.original.getGlyphSet()
        capitals = [original_cmap[ord(char)] for char in "HODGMN"]
        widths = [originals[name].width for name in capitals]
        cap_bounds = [as_path(originals, name).bounds for name in capitals]
        cap_height = self.original["OS/2"].sCapHeight
        def ink_width(char):
            left, _, right, _ = as_path(originals, original_cmap[ord(char)]).bounds
            return right - left

        box_widths = {
            char: mean(map(ink_width, group)) for char, group in KANA_GROUPS.items()
        }
        max_width = ink_width("O")
        left_bearings = [left for left, _, _, _ in cap_bounds]
        right_bearings = [width - bounds[2] for width, bounds in zip(widths, cap_bounds)]
        visible_gap = median(
            originals[first].width - as_path(originals, first).bounds[2] + as_path(originals, second).bounds[0]
            for first, second in ("HH", "HO", "OO")
        )
        self.assertAlmostEqual(2 * SIDE_BEARING, visible_gap, delta=1)
        x_height = as_path(originals, original_cmap[ord("x")]).bounds[3]
        for font in (self.ttf, self.web):
            cmap = font.getBestCmap()
            glyph_set = font.getGlyphSet()
            for char in KANA_LETTERS:
                small = char in SMALL
                target_height = x_height if small else cap_height
                base = unicodedata.normalize("NFD", SMALL.get(char, char))[0]
                target_width = box_widths[base] * target_height / cap_height
                name = cmap[ord(char)]
                with self.subTest(char=char, flavor=font.flavor):
                    left, baseline, right, top = as_path(glyph_set, name).bounds
                    advance = glyph_set[name].width
                    self.assertAlmostEqual(baseline, 0, delta=1)
                    self.assertAlmostEqual(top - baseline, target_height, delta=target_height * 0.02)
                    self.assertAlmostEqual(right - left, target_width, delta=target_width * (0.02 if small else 0.04))
                    self.assertLessEqual(right - left, max_width)
                    self.assertLessEqual(min(left_bearings), left)
                    self.assertLessEqual(left, max(left_bearings))
                    self.assertLessEqual(min(right_bearings), advance - right)
                    self.assertLessEqual(advance - right, max(right_bearings))
                    self.assertAlmostEqual(left, SIDE_BEARING, delta=2)
                    self.assertAlmostEqual(advance - right, SIDE_BEARING, delta=2)
            kana = glyph_name("の")
            gap = glyph_set[kana].width - as_path(glyph_set, kana).bounds[2] + as_path(glyph_set, kana).bounds[0]
            self.assertAlmostEqual(gap, visible_gap, delta=2)
            self.assertEqual(glyph_set["space"].width, originals["space"].width)

    def test_width_groups_cover_all_latin_references_and_kana(self):
        self.assertCountEqual("".join(group for group in CAPITAL_GROUPS if group != "IJ"),
                              "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
        bases = [unicodedata.normalize("NFD", SMALL.get(char, char))[0] for char in KANA_LETTERS]
        self.assertCountEqual("".join(CAPITAL_GROUPS.values()), set(bases))
        widths = kana_widths(self.original)
        left, _, right, _ = as_path(self.original.getGlyphSet(), "L").bounds
        self.assertEqual(widths["し"], right - left)
        self.assertLess(widths["り"], widths["は"])
        self.assertEqual(widths["り"], widths["リ"])
        original = self.original.getGlyphSet()
        h_left, _, h_right, _ = as_path(original, "H").bounds
        hh_gap = original["H"].width - h_right + h_left
        for char in "いりリ":
            self.assertAlmostEqual(widths[char] - 2 * VERTICAL_STROKE, hh_gap, delta=32)
        metadata = json.loads((ROOT / "font-data.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["kanaAdvances"], {
            char: self.ttf["hmtx"][glyph_name(char)][0] for char in KANA_LETTERS
        })

    def test_kana_have_flat_caps_and_baselines(self):
        o = as_path(self.original.getGlyphSet(), "O")
        _, bottom, _, top = o.bounds
        overshoot = max(-bottom, top - CAP_HEIGHT)
        glyph_set, glyphs = self.ttf.getGlyphSet(), self.ttf["glyf"]
        for char in KANA_LETTERS:
            name = glyph_name(char)
            if glyphs[name].isComposite():
                name = glyphs[name].components[0].glyphName
            ink = as_path(glyph_set, name)
            height = X_HEIGHT if char in SMALL else CAP_HEIGHT
            for guide in (0, height):
                minimum = 1.5 * HORIZONTAL_STROKE
                if char in SMALL:
                    minimum = HORIZONTAL_STROKE
                if guide == height and char in STEM_CROWNS:
                    minimum = VERTICAL_STROKE
                with self.subTest(char=char, guide=guide):
                    self.assertGreaterEqual(max(flat_runs(ink, guide, overshoot), default=0), minimum)

    def test_kana_fill_the_upper_and_lower_thirds(self):
        glyphs = self.ttf.getGlyphSet()
        for char in KANA_LETTERS:
            if char in SMALL:
                continue
            ink = as_path(glyphs, glyph_name(char))
            left, _, right, _ = ink.bounds
            width, center = right - left, (left + right) / 2
            for name, low, high, exceptions in (
                ("upper", 2 * CAP_HEIGHT / 3, CAP_HEIGHT, UPPER_THIRD),
                ("lower", 0, CAP_HEIGHT / 3, LOWER_THIRD),
            ):
                low_x, high_x = ink_band(ink, low, high)
                minimum_span, maximum_offset = next(
                    (limits for chars, limits in exceptions.items() if char in chars), (0.75, 0.08)
                )
                with self.subTest(char=char, band=name):
                    self.assertGreaterEqual((high_x - low_x) / width, minimum_span)
                    self.assertLessEqual(abs((low_x + high_x) / 2 - center) / width, maximum_offset)

    def test_kana_strokes_have_length_and_clear_corners(self):
        strokes = dict(self.kana_strokes())
        glyphs = self.ttf["glyf"]
        for char in KANA_LETTERS:
            small = char in SMALL
            base = unicodedata.normalize("NFD", SMALL.get(char, char))[0]
            name = glyph_name(char)
            if glyphs[name].isComposite():
                name = glyphs[name].components[0].glyphName
            height = X_HEIGHT if small else CAP_HEIGHT
            for number, contour in enumerate(strokes[name].contours, 1):
                minimum = 0.30
                if not small and base in "かけにこたなふらうえむツシソンミハホネ":
                    minimum = 0.35
                if base == "い" and number == 2:
                    minimum = 0.60
                if base in "りリ" and number == 1:
                    minimum = 0.55
                with self.subTest(char=char, stroke=number):
                    left, bottom, right, top = contour.bounds
                    self.assertGreaterEqual(max(right - left, top - bottom), height * minimum)
                    segments = list(edges(contour))
                    following = segments[1:]
                    if segments[-1][1][-1] == segments[0][1][0]:
                        following.append(segments[0])
                    for (first, before), (second, after) in zip(segments, following):
                        if first != pathops.PathVerb.LINE or second != pathops.PathVerb.LINE:
                            continue
                        ax, ay = (b - a for a, b in zip(*before))
                        bx, by = (b - a for a, b in zip(*after))
                        angle = math.degrees(math.atan2(abs(ax * by - ay * bx), ax * bx + ay * by))
                        self.assertFalse(5 <= angle <= 60, f"Shallow bend of {angle:.1f} degrees")

    def test_new_outlines_close_and_have_valid_bounds_and_winding(self):
        old_names = set(self.original.getGlyphOrder())
        glyph_set = self.ttf.getGlyphSet()
        head = self.ttf["head"]
        for name in self.ttf.getGlyphOrder():
            if name in old_names or name == "uni3000":
                continue
            with self.subTest(glyph=name):
                pen = DecomposingRecordingPen(glyph_set)
                glyph_set[name].draw(pen)
                verbs = [verb for verb, _ in pen.value]
                self.assertGreater(verbs.count("moveTo"), 0)
                implicit_starts = sum(verb == "qCurveTo" and points[-1] is None for verb, points in pen.value)
                self.assertEqual(verbs.count("moveTo") + implicit_starts, verbs.count("closePath"))
                self.assertNotIn("endPath", verbs)
                path = as_path(glyph_set, name)
                x_min, y_min, x_max, y_max = path.bounds
                self.assertLessEqual(head.xMin, x_min)
                self.assertLessEqual(head.yMin, y_min)
                self.assertGreaterEqual(head.xMax, x_max)
                self.assertGreaterEqual(head.yMax, y_max)
                self.assertLess(y_min, y_max)
                self.assertLess(x_min, x_max)
                if name not in {glyph_name("\u3099"), glyph_name("\u309a")}:
                    self.assertGreaterEqual(x_min, 0)
                    self.assertLessEqual(x_max, ADVANCE)
                contours = list(path.contours)
                for index, contour in enumerate(contours):
                    self.assertGreater(contour.area, 0)
                    point = contour.firstPoints[0]
                    nesting = sum(p.contains(point) for j, p in enumerate(contours) if index != j)
                    self.assertEqual(contour.clockwise, nesting % 2 == 0)

    def test_kana_turns_match_michroma_shoulders(self):
        original = self.original.getGlyphSet()
        cmap = self.original.getBestCmap()
        reference = [
            turn for char in "ODRCGU069" for turn in quarter_turns(as_path(original, cmap[ord(char)]))
        ]
        widths, heights = zip(*[(w, h) for w, h, _, outside in reference if outside and w >= 630])
        shoulders = {
            side: tuple(zip(*[(w, h, depth) for w, h, depth, outside in reference if outside == side]))
            for side in (False, True)
        }
        full_shoulders = {glyph_name(char) for char in "あおこしそちつてとのもらりるろゐ"}
        reference_span = as_path(original, cmap[ord("O")]).bounds
        for font in (self.ttf, self.web):
            outlines = font.getGlyphSet()
            for name, centerline in self.kana_strokes():
                with self.subTest(glyph=name, flavor=font.flavor):
                    path = as_path(outlines, name)
                    corners = []
                    for contour in centerline.contours:
                        segments = list(edges(contour))
                        for index, (verb, points) in enumerate(segments):
                            if verb == pathops.PathVerb.LINE:
                                continue
                            self.assertEqual(verb, pathops.PathVerb.CUBIC)
                            start, first, second, end = points
                            incoming = int(start[1] == first[1])
                            self.assertEqual(start[incoming], first[incoming])
                            self.assertEqual(second[1 - incoming], end[1 - incoming])
                            self.assertNotEqual(start[1 - incoming], first[1 - incoming])
                            self.assertNotEqual(second[incoming], end[incoming])
                            before = segments[index - 1][1]
                            after = segments[(index + 1) % len(segments)][1]
                            self.assertEqual(before[-2][incoming], start[incoming])
                            self.assertEqual(after[1][1 - incoming], end[1 - incoming])
                            curve = pathops.Path()
                            curve.moveTo(*start)
                            curve.cubicTo(*first, *second, *end)
                            shoulder = expand(curve, angular=True)
                            corners.extend(line for contour in shoulder.contours
                                           for kind, segment in edges(contour) if kind != pathops.PathVerb.LINE
                                           for line in chords(segment))
                    curves = [
                        points for contour in path.contours
                        for verb, points in edges(contour) if verb == pathops.PathVerb.QUAD
                    ]
                    self.assertEqual(bool(curves), bool(corners))
                    # Intersections can split shoulders. All the surviving
                    # curve pieces must still lie on one of the two pen edges
                    # of an orthogonal corner.
                    for points in curves:
                        for t in (0.15, 0.5, 0.85):
                            sample = quadraticPointAtT(*points, t)
                            self.assertTrue(
                                any(distance_to_line(sample, chord) <= OUTLINE_TOLERANCE for chord in corners),
                                f"Unexpected curve at {sample}",
                            )
                    turns = list(quarter_turns(path))
                    # The pen offset reduces the diagonal depth of compact
                    # counters and adds depth at their outside shoulders.
                    for width, height, depth, outside in turns:
                        ref_widths, ref_heights, depths = shoulders[outside]
                        tolerance = 0.03 if min(width, height) >= 400 else 0.075
                        self.assertGreaterEqual(depth, min(depths) - tolerance)
                        self.assertLessEqual(depth, max(depths) + tolerance)
                        self.assertLessEqual(width, max(ref_widths) + 120)
                        self.assertLessEqual(height, max(ref_heights) + 40)
                    if name in full_shoulders:
                        # A narrower box contracts the centerline shoulder,
                        # while the pen still adds a full stem to its width.
                        left, _, right, _ = path.bounds
                        span_ratio = (right - left - VERTICAL_STROKE) / (
                            reference_span[2] - reference_span[0] - VERTICAL_STROKE
                        )
                        minimum_width = (min(widths) - 80 - VERTICAL_STROKE) * span_ratio + VERTICAL_STROKE
                        self.assertTrue(any(
                            outside and minimum_width <= width <= max(widths) + 120
                            and min(heights) - 85 <= height <= max(heights) + 40
                            for width, height, _, outside in turns
                        ), "Missing a full-size Michroma shoulder")

    def test_katakana_turns_are_as_sharp_as_michroma_bar_letters(self):
        def curves(outlines, name):
            return [
                verb for verb, _ in as_path(outlines, name)
                if verb in (pathops.PathVerb.QUAD, pathops.PathVerb.CUBIC)
            ]

        original = self.original.getGlyphSet()
        for char in "EFTLZ":
            self.assertEqual(curves(original, char), [])
        for font in (self.ttf, self.web):
            outlines = font.getGlyphSet()
            for code in KATAKANA_CODES:
                char = chr(code)
                base = unicodedata.normalize("NFD", SMALL.get(char, char))[0]
                if base not in KATAKANA:
                    continue
                name = glyph_name(char)
                glyph = font["glyf"][name]
                body = glyph.components[0].glyphName if glyph.isComposite() else name
                with self.subTest(char=char, flavor=font.flavor):
                    self.assertEqual(curves(outlines, body), [])

    def test_ko_and_yo_have_continuous_right_corners(self):
        outlines = self.ttf.getGlyphSet()
        for char in "コゴヨョ":
            with self.subTest(char=char):
                name = glyph_name(char)
                glyph = self.ttf["glyf"][name]
                body = glyph.components[0].glyphName if glyph.isComposite() else name
                path = as_path(outlines, body)
                left, bottom, right, top = path.bounds
                for x in (left + 2, (left + right) / 2, right - 2):
                    self.assertTrue(path.contains((x, bottom + 2)))
                    self.assertTrue(path.contains((x, top - 2)))
                self.assertTrue(path.contains((right - 2, (bottom + top) / 2)))

    def kana_strokes(self):
        drawings = HIRAGANA | KATAKANA
        widths = kana_widths(self.original)
        specimens = [
            (glyph_name(char),
             centerlines(drawing) if char in ITERATION_MARKS
             else fit_kana(char, drawing, CAP_HEIGHT, width=widths[char])[0])
            for char, drawing in drawings.items()
        ]
        specimens += [
            (glyph_name(char), fit_kana(base, drawings[base], X_HEIGHT,
                                      width=otRound(widths[base] * X_HEIGHT / CAP_HEIGHT))[0])
            for char, base in SMALL.items()
        ]
        for char, drawing in MARKS.items():
            lines = centerlines(drawing, square_corners=True)
            shift = CAP_HEIGHT - expand(lines, angular=True, axis_caps=True).bounds[3]
            specimens.append((MARK_NAMES[char], lines.transform(translateY=shift)))
        components = self.ttf["glyf"]
        voiced_bodies = {}
        for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
            char = chr(code)
            pair = unicodedata.normalize("NFD", char)
            if len(pair) == 2:
                base = pair[0]
                name = components[glyph_name(char)].components[0].glyphName
                if name != glyph_name(base):
                    voiced_bodies[name] = base
        for name, base in voiced_bodies.items():
            specimens.append((name, fit_kana(base, VOICED_DRAWINGS[base], CAP_HEIGHT, width=widths[base])[0]))
        return specimens

    def test_open_stroke_sections_keep_michroma_contrast(self):
        original = self.original.getGlyphSet()
        h = as_path(original, "H")
        left, _, right, top = h.bounds
        i_left, _, i_right, _ = as_path(original, "I").bounds
        stem = i_right - i_left
        self.assertEqual(VERTICAL_STROKE, stem)
        self.assertAlmostEqual(sum(cross_section(h, (left + stem / 2, top / 4), (1, 0))), stem, delta=0.1)
        bar = sum(cross_section(h, ((left + right) / 2, top / 2), (0, 1)))
        self.assertAlmostEqual(HORIZONTAL_STROKE, bar, delta=0.1)

        specimens = self.kana_strokes() + [
            (glyph_name(char), centerlines(PUNCTUATION[char])) for char in "、。「」"
        ]
        glyph_set = self.ttf.getGlyphSet()
        for name, lines in specimens:
            with self.subTest(glyph=name):
                path = as_path(glyph_set, name)
                cuts = [
                    (*cross_section(path, center, normal),
                     math.hypot(stem * normal[0], bar * normal[1]) / 2)
                    for contour in lines.contours
                    for _, points in edges(contour)
                    for center, normal in samples(points)
                    if path.contains(center)
                ]
                # Read both edges from the installed outline. Crossings can
                # increase one edge distance, so require a clear cut away from them.
                self.assertTrue(
                    any(abs(a - radius) <= OUTLINE_TOLERANCE and abs(b - radius) <= OUTLINE_TOLERANCE
                        for a, b, radius in cuts),
                    "No clear cross-section at the expected weight",
                )

    def test_kana_strokes_have_flat_cuts_and_unvarying_weight(self):
        glyph_set = self.ttf.getGlyphSet()
        for name, centerline in self.kana_strokes():
            ink = as_path(glyph_set, name)
            strokes = [list(edges(contour)) for contour in centerline.contours]
            all_segments = [segment for stroke in strokes for _, segment in stroke]
            approximations = {segment: chords(segment) for segment in all_segments}
            for index, stroke in enumerate(strokes, 1):
                with self.subTest(glyph=name, stroke=index):
                    first, last = stroke[0][1], stroke[-1][1]
                    if first[0] != last[-1]:
                        for segment, tip, inside in (
                            (first, first[0], first[1]), (last, last[-1], last[-2]),
                        ):
                            dx, dy = (b - a for a, b in zip(tip, inside))
                            along = dx * HORIZONTAL_STROKE, dy * VERTICAL_STROKE
                            axis = int(abs(along[1]) >= abs(along[0]))
                            step = math.copysign(OUTLINE_TOLERANCE, (dx, dy)[axis])
                            radius = math.hypot(*along) / (2 * abs((dx, dy)[axis]))
                            for offset in (-0.8, 0, 0.8):
                                cut = list(tip)
                                cut[1 - axis] += offset * radius
                                cut[axis] += step
                                self.assertTrue(ink.contains(tuple(cut)), f"Thin terminal at {tip}")
                                cut[axis] -= 2 * step
                                if all(distance_to_line(cut, line) > VERTICAL_STROKE / 2 + OUTLINE_TOLERANCE
                                       for other in all_segments if other is not segment
                                       for line in approximations[other]):
                                    self.assertFalse(ink.contains(tuple(cut)), f"Uncut terminal at {tip}")

                    for verb, segment in stroke:
                        for point, normal in samples(segment):
                            radius = math.hypot(VERTICAL_STROKE * normal[0], HORIZONTAL_STROKE * normal[1]) / 2
                            # Junctions can add ink. Measure the unshared
                            # runs on both sides of the centerline.
                            if any(distance_to_line(point, line) <= VERTICAL_STROKE
                                   for other in all_segments if other is not segment
                                   for line in approximations[other]):
                                continue
                            if min(math.dist(point, tip) for tip in (segment[0], segment[-1])) < radius:
                                continue
                            weights = cross_section(ink, point, normal)
                            if verb == pathops.PathVerb.LINE:
                                for half in weights:
                                    self.assertAlmostEqual(half, radius, delta=OUTLINE_TOLERANCE)
                            else:
                                self.assertAlmostEqual(sum(weights), 2 * radius, delta=2 * OUTLINE_TOLERANCE)

    def test_named_kana_stems_are_vertical_and_bars_are_level(self):
        # Stroke numbers follow the drawing order. A stem that turns at the
        # bottom takes the bowl or foot to the baseline.
        full_height = {
            "い": (1,), "け": (1, 3), "た": (2,), "な": (2,), "に": (1,),
            "は": (1, 3), "ほ": (1,), "ま": (3,), "む": (2,), "も": (3,),
            "よ": (1,), "り": (2,), "リ": (2,),
        }
        shorter = {"い": (2,), "き": (3,), "さ": (2,), "ほ": (4,), "り": (1,), "リ": (1,)}
        horizontal = {
            "あ": (1,), "お": (1,), "か": (1,), "き": (1, 2), "さ": (1,), "た": (1, 3),
            "な": (1,), "は": (2,), "ほ": (2, 3), "ま": (1, 2), "も": (1, 2),
            "せ": (1,), "す": (1,), "よ": (2,), "ち": (1,), "ら": (1,), "を": (1,),
        }
        drawings = HIRAGANA | KATAKANA
        widths = kana_widths(self.original)
        for char in full_height.keys() | shorter.keys() | horizontal.keys():
            lines, _ = fit_kana(char, drawings[char], CAP_HEIGHT, width=widths[char])
            strokes = list(lines.contours)
            with self.subTest(glyph=char):
                for number in full_height.get(char, ()) + shorter.get(char, ()):
                    stroke = strokes[number - 1]
                    verb, (start, end) = next(edges(stroke))
                    self.assertEqual(verb, pathops.PathVerb.LINE)
                    self.assertEqual(start[0], end[0])
                    self.assertGreater(start[1] - end[1], CAP_HEIGHT / 3)
                    if number in full_height.get(char, ()):
                        _, bottom, _, top = expand(stroke, angular=True, axis_caps=True).bounds
                        self.assertAlmostEqual(bottom, 0, delta=2)
                        self.assertAlmostEqual(top, CAP_HEIGHT, delta=2)
                    elif char in "いりリ":
                        self.assertAlmostEqual(start[1], CAP_HEIGHT, delta=2)
                for number in horizontal.get(char, ()):
                    verb, (start, end) = next(edges(strokes[number - 1]))
                    self.assertEqual(verb, pathops.PathVerb.LINE)
                    self.assertEqual(start[1], end[1])
                    self.assertGreater(end[0] - start[0], VERTICAL_STROKE)

    def test_a_ru_and_ro_land_on_their_bowls(self):
        glyph_set = self.ttf.getGlyphSet()
        for char in "あるろ":
            with self.subTest(char=char):
                ink = as_path(glyph_set, glyph_name(char))
                _, bottom, _, top = ink.bounds
                self.assertEqual((bottom, top), (0, CAP_HEIGHT))
                self.assertGreaterEqual(max(flat_runs(ink, 0, 0)), 1.5 * HORIZONTAL_STROKE)
                if char in "るろ":
                    left, _, right, _ = ink.bounds
                    self.assertGreaterEqual(max(flat_runs(ink, CAP_HEIGHT, 0)), 0.98 * (right - left))
                    self.assertEqual(sum(not contour.clockwise for contour in ink.contours), int(char == "る"))
                    for side in (left, right):
                        vertical = [
                            abs(y1 - y2)
                            for contour in ink.contours
                            for verb, points in edges(contour)
                            if verb == pathops.PathVerb.LINE
                            for (x1, y1), (x2, y2) in (points,)
                            if x1 == x2 and abs(x1 - side) <= OUTLINE_TOLERANCE
                            and max(y1, y2) < CAP_HEIGHT / 2
                        ]
                        self.assertGreaterEqual(max(vertical, default=0), VERTICAL_STROKE)

    def test_flat_strokes_keep_their_gaps(self):
        glyph_set = self.ttf.getGlyphSet()
        for group, strokes in (("いぃりリこご", 2), ("たに", 3), ("ふ", 4)):
            for char in group:
                with self.subTest(glyph=char):
                    path = as_path(glyph_set, glyph_name(char))
                    marks = len(unicodedata.normalize("NFD", char)) == 2
                    self.assertEqual(sum(contour.clockwise for contour in path.contours), strokes + 2 * marks)

    def test_left_edge_stems_fill_the_column(self):
        glyph_set = self.ttf.getGlyphSet()
        for char in "けげにはばぱほぼぽ":
            with self.subTest(glyph=char):
                path = as_path(glyph_set, glyph_name(char))
                full_height_edges = set()
                for contour in path.contours:
                    for verb, points in edges(contour):
                        if verb == pathops.PathVerb.LINE:
                            a, b = points
                            if a[0] == b[0] and {a[1], b[1]} == {0, CAP_HEIGHT}:
                                full_height_edges.add(a[0])
                self.assertTrue({SIDE_BEARING, SIDE_BEARING + VERTICAL_STROKE} <= full_height_edges)

    def test_webfont_kana_outlines_match_the_installable_font(self):
        ttf, web = self.ttf.getGlyphSet(), self.web.getGlyphSet()
        for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
            char = chr(code)
            name = glyph_name(char)
            with self.subTest(glyph=char):
                self.assertEqual(list(as_path(ttf, name)), list(as_path(web, name)))

    def test_kana_sheets_list_all_46_in_gojuon_order(self):
        for drawings, rows, historical in (
            (HIRAGANA, GOJUON, "ゐゑゝゟ"),
            (KATAKANA, KATAKANA_GOJUON, "ヰヱヽヿ"),
        ):
            modern = "".join(char for char in drawings if char not in historical)
            listed = "".join(rows)
            self.assertEqual(len(set(listed)), 46)
            self.assertEqual(listed, modern)

    def test_handakuten_is_a_rounded_square_ring(self):
        for font in (self.ttf, self.web):
            path = as_path(font.getGlyphSet(), MARK_NAMES["\u309a"])
            outer, counter = sorted(path.contours, key=lambda contour: contour.area, reverse=True)
            left, bottom, right, top = outer.bounds
            self.assertAlmostEqual(right - left, top - bottom, delta=2)
            inner_left, inner_bottom, inner_right, inner_top = counter.bounds
            for edge in (inner_left - left, right - inner_right):
                self.assertAlmostEqual(edge, VERTICAL_STROKE, delta=1)
            for edge in (inner_bottom - bottom, top - inner_top):
                self.assertAlmostEqual(edge, HORIZONTAL_STROKE, delta=1)
            self.assertEqual(len(list(quarter_turns(outer))), 4)
            self.assertFalse(path.contains(((left + right) / 2, (bottom + top) / 2)))

    def test_japanese_dot_and_vowel_mark_match_michroma_punctuation(self):
        original = self.original.getGlyphSet()
        glyph_set = self.ttf.getGlyphSet()
        cap_height = as_path(original, "H").bounds[3]
        period = as_path(original, "period")
        dash = as_path(original, "endash")
        dot = as_path(glyph_set, glyph_name("・"))
        left, bottom, right, top = dot.bounds
        size = right - left
        period_size = period.bounds[2] - period.bounds[0]
        self.assertLessEqual(period_size, size)
        self.assertLessEqual(size, period_size * 1.2)
        self.assertEqual(top - bottom, size)
        self.assertEqual(left + right, glyph_set[glyph_name("・")].width)
        self.assertEqual(bottom + top, cap_height)
        self.assertLess(dot.area, size ** 2)
        self.assertGreater(dot.area, size ** 2 * 0.95)

        vowel = as_path(glyph_set, glyph_name("ー"))
        left, bottom, right, top = vowel.bounds
        self.assertEqual((left, right), (SIDE_BEARING, ADVANCE - SIDE_BEARING))
        self.assertEqual(top - bottom, dash.bounds[3] - dash.bounds[1])
        self.assertEqual(bottom + top, cap_height)
        self.assertEqual(vowel.area, (right - left) * (top - bottom))

    def test_voiced_kana_reuse_marks_without_overlap(self):
        glyphs = self.ttf["glyf"]
        glyph_set = self.ttf.getGlyphSet()
        for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
            character = chr(code)
            pair = unicodedata.normalize("NFD", character)
            if len(pair) != 2:
                continue
            base, mark = pair
            with self.subTest(glyph=character):
                components = glyphs[glyph_name(character)].components
                body, accent = [c.glyphName for c in components]
                self.assertEqual(accent, MARK_NAMES[mark])
                if base not in VOICED_DRAWINGS:
                    self.assertEqual(body, glyph_name(base))
                self.assertEqual(components[0].getComponentInfo()[1], (1, 0, 0, 1, 0, 0))
                transform = components[1].getComponentInfo()[1]
                self.assertEqual(transform[:4], (1, 0, 0, 1))
                first, second = (as_path(glyph_set, name) for name in (body, accent))
                second = second.transform(translateX=transform[4], translateY=transform[5])
                left, bottom, right, top = second.bounds
                body_right = glyph_set[glyph_name(character)].width - SIDE_BEARING
                inset, drop = VOICED_MARK_OFFSETS.get(character, (0, 0))
                self.assertGreaterEqual(left, SIDE_BEARING)
                self.assertGreaterEqual(bottom, 2 * CAP_HEIGHT / 3)
                self.assertEqual(right, body_right + inset)
                self.assertEqual(top, CAP_HEIGHT + drop)
                self.assertEqual(pathops.op(first, second, pathops.PathOp.INTERSECTION).area, 0)
                first.stroke(2 * MARK_CLEARANCE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
                first.convertConicsToQuads(0.25)
                self.assertEqual(pathops.op(first, second, pathops.PathOp.INTERSECTION).area, 0)
        for mark, name in MARK_NAMES.items():
            self.assertEqual(
                glyphs[glyph_name(mark)].components[0].getComponentInfo(),
                (name, (1, 0, 0, 1, -ADVANCE, 0)),
            )

    def test_decomposed_voiced_kana_use_the_same_glyphs(self):
        gsub = self.ttf["GSUB"].table
        script = next(r.Script for r in gsub.ScriptList.ScriptRecord if r.ScriptTag == "kana")
        features = gsub.FeatureList.FeatureRecord
        ligatures = {
            (first, *ligature.Component): ligature.LigGlyph
            for index in script.DefaultLangSys.FeatureIndex
            if features[index].FeatureTag == "ccmp"
            for lookup in features[index].Feature.LookupListIndex
            for table in gsub.LookupList.Lookup[lookup].SubTable
            for first, entries in getattr(table, "ligatures", {}).items()
            for ligature in entries
        }
        expected = {
            tuple(map(glyph_name, pair)): glyph_name(chr(code))
            for code in (*HIRAGANA_CODES, *KATAKANA_CODES)
            if len(pair := unicodedata.normalize("NFD", chr(code))) == 2
        }
        self.assertEqual(ligatures, expected)

    def test_similar_kana_stay_distinct_at_review_sizes(self):
        for size in (16, 42):
            font = ImageFont.truetype(ROOT / "fonts" / f"{STEM}.ttf", size, layout_engine=ImageFont.Layout.BASIC)

            def raster(char):
                canvas = Image.new("L", (2 * size, 2 * size))
                ImageDraw.Draw(canvas).text((0, size), char, font=font, anchor="ls", fill=255)
                return canvas

            for row in PAIR_ROWS:
                for group in row.split():
                    glyphs = group.split("/")
                    for index, char in enumerate(glyphs):
                        first = raster(char)
                        for other in glyphs[index + 1:]:
                            second = raster(other)
                            with self.subTest(char=char, other=other, size=size):
                                difference = sum(ImageChops.difference(first, second).get_flattened_data())
                                ink = max(sum(first.get_flattened_data()), sum(second.get_flattened_data()))
                                self.assertGreater(difference, 0.12 * ink)

    def test_japanese_ellipsis_is_language_specific(self):
        gsub = self.ttf["GSUB"].table
        features = gsub.FeatureList.FeatureRecord
        lookups = gsub.LookupList.Lookup
        for script in gsub.ScriptList.ScriptRecord:
            default = script.Script.DefaultLangSys
            japanese = next(
                (r.LangSys for r in script.Script.LangSysRecord if r.LangSysTag == "JAN "),
                default,
            )
            def substitutions(lang):
                return {
                    entry for i in lang.FeatureIndex if features[i].FeatureTag == "locl"
                    for index in features[i].Feature.LookupListIndex
                    for table in lookups[index].SubTable
                    for entry in table.mapping.items()
                }

            self.assertIn(("ellipsis", "ellipsis.japanese"), substitutions(japanese))
            if script.ScriptTag != "kana":
                self.assertNotIn(("ellipsis", "ellipsis.japanese"), substitutions(default))

    def test_japanese_brackets_retain_solid_and_hollow_forms(self):
        glyph_set = self.ttf.getGlyphSet()
        for character in "【】":
            self.assertEqual(len(list(as_path(glyph_set, glyph_name(character)).contours)), 1)
        for character in "『』":
            contours = list(as_path(glyph_set, glyph_name(character)).contours)
            self.assertEqual([contour.clockwise for contour in contours], [True, False])


if __name__ == "__main__":
    unittest.main()
