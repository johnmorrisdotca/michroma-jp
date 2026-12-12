import json
import math
import re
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
    GRID_X, GRID_Y, HIRAGANA_CODES, HORIZONTAL_STROKE, ITERATION_MARKS, KATAKANA_CODES,
    LICENSE, LICENSE_URL, MARK_NAMES, MARKS, PACKAGE, ROOT, SIDE_BEARING,
    STEM, STYLE, UPSTREAM, VERSION, VERTICAL_STROKE, X_HEIGHT,
    centerlines, expand, fit_kana, glyph_name, kana_widths,
)
from kana import CAPITAL_GROUPS, HIRAGANA, KANA_GROUPS, KATAKANA, SMALL, VOICED_DRAWINGS, VOICED_MARK_OFFSETS, VOICED_WIDTHS
from pictures import GOJUON, KATAKANA_GOJUON, PAIR_ROWS

MARK_CLEARANCE = 64
MARK_ROOM = 320  # The most a mark set beside its letter may add.
KANA_LETTERS = "".join(
    char for char in map(chr, HIRAGANA_CODES + KATAKANA_CODES)
    if unicodedata.category(char) == "Lo"
)

# These crowns are assembled from unadorned vertical stems, like the top of
# Michroma's I or L. Each stem has a full flat cut of one stem weight.
# The entries give the minimum span and maximum center offset of the specified
# third. A single isolated diagonal or stem naturally leaves open space.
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
                    beside = char != base and base in VOICED_WIDTHS
                    if beside:
                        self.assertGreaterEqual(metrics[cmap[code]][0], advance)
                        self.assertLessEqual(metrics[cmap[code]][0], advance + MARK_ROOM)
                        continue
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
                    if char != base and base in VOICED_WIDTHS:
                        self.assertGreaterEqual(right - left, target_width * 0.96)
                        self.assertLessEqual(right - left, target_width + MARK_ROOM)
                    else:
                        self.assertAlmostEqual(
                            right - left, target_width, delta=target_width * (0.02 if small else 0.04)
                        )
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
        for char in "りリ":
            self.assertAlmostEqual(widths[char] - 2 * VERTICAL_STROKE, hh_gap, delta=32)
        metadata = json.loads((ROOT / "font-data.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["kanaAdvances"], {
            char: self.ttf["hmtx"][glyph_name(char)][0] for char in KANA_LETTERS
        })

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
                    self.assertLessEqual(x_max, ADVANCE + MARK_ROOM)
                contours = list(path.contours)
                for index, contour in enumerate(contours):
                    self.assertGreater(contour.area, 0)
                    point = contour.firstPoints[0]
                    nesting = sum(p.contains(point) for j, p in enumerate(contours) if index != j)
                    self.assertEqual(contour.clockwise, nesting % 2 == 0)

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

    def test_kana_centerlines_are_bars_square_corners_and_clear_turns(self):
        scale = (GRID_X, GRID_Y)
        for char, drawing in (*HIRAGANA.items(), *KATAKANA.items(), *VOICED_DRAWINGS.items()):
            if char in "ゐゑゝゟヰヱヽヿ":
                continue
            with self.subTest(char=char):
                self.assertRegex(drawing, r"^[MHVLQZ0-9. ]+$")
                for stroke in drawing.split("M")[1:]:
                    numbers = iter(re.findall(r"[HVLQZ]|[0-9.]+", stroke))
                    point = (float(next(numbers)), float(next(numbers)))
                    heading, length, shoulder = None, 0, False
                    for command in numbers:
                        if command == "Z":
                            continue
                        if command == "H":
                            legs = [(float(next(numbers)), point[1])]
                        elif command == "V":
                            legs = [(point[0], float(next(numbers)))]
                        elif command == "L":
                            legs = [(float(next(numbers)), float(next(numbers)))]
                        else:
                            corner = (float(next(numbers)), float(next(numbers)))
                            end = (float(next(numbers)), float(next(numbers)))
                            # A turn is Michroma's shoulder: one level leg and one upright leg.
                            self.assertTrue(
                                (corner[0] == point[0] and corner[1] == end[1])
                                or (corner[1] == point[1] and corner[0] == end[0])
                            )
                            legs = [corner, end]
                        for index, target in enumerate(legs):
                            step = tuple((b - a) * unit for a, b, unit in zip(point, target, scale))
                            length += math.hypot(*step)
                            if heading is not None and not (command == "Q" and index == 1):
                                turn = math.degrees(abs(math.atan2(
                                    heading[0] * step[1] - heading[1] * step[0],
                                    heading[0] * step[0] + heading[1] * step[1],
                                )))
                                # A stroke runs straight into a shoulder and never kinks.
                                smooth = command == "Q" or shoulder
                                self.assertTrue(turn < 1 if smooth else turn >= 40, (command, turn))
                            heading, point = step, target
                        shoulder = command == "Q"
                    self.assertGreaterEqual(length, 0.2 * CAP_HEIGHT)

    def test_diagonals_carry_the_full_stem_weight(self):
        path = as_path(self.ttf.getGlyphSet(), glyph_name("ノ"))
        band = pathops.Path()
        band.moveTo(-EM, 0.45 * CAP_HEIGHT)
        band.lineTo(2 * EM, 0.45 * CAP_HEIGHT)
        band.lineTo(2 * EM, 0.55 * CAP_HEIGHT)
        band.lineTo(-EM, 0.55 * CAP_HEIGHT)
        band.close()
        run = pathops.op(path, band, pathops.PathOp.INTERSECTION).area / (0.1 * CAP_HEIGHT)
        left, bottom, right, top = path.bounds
        slope = math.atan2(top - bottom, right - left - run)
        self.assertAlmostEqual(run * math.sin(slope), VERTICAL_STROKE, delta=6)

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
