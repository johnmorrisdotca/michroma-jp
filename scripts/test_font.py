import math
from statistics import median
import unittest
import unicodedata

from fontTools.misc.bezierTools import quadraticPointAtT
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import pathops
from PIL import Image, ImageChops, ImageDraw, ImageFont

from build_font import (
    ADVANCE, ALL_CODES, CAP_HEIGHT, COPYRIGHT, EM, FAMILY, FULLWIDTH_CODES,
    HIRAGANA_CODES, HORIZONTAL_STROKE, ITERATION_MARKS, KATAKANA_CODES,
    LICENSE, LICENSE_URL, MARK_NAMES, MARKS, PACKAGE, PUNCTUATION, ROOT, SIDE_BEARING,
    SMALL_ADVANCE, SMALL_INK_WIDTH, STEM, STYLE, UPSTREAM, VERSION, VERTICAL_STROKE, X_HEIGHT,
    centerlines, expand, fit_kana, glyph_name,
)
from kana import HIRAGANA, KATAKANA, SMALL, VOICED_DRAWINGS, VOICED_HEIGHTS
from pictures import PAIR_ROWS

MARK_CLEARANCE = 64


def as_path(glyph_set, name):
    path = pathops.Path()
    glyph_set[name].draw(path.getPen(glyph_set, allow_open_paths=False))
    return path


def glyph_records(font):
    glyf = font.getTableData("glyf")
    offsets = font["loca"].locations
    return {
        name: glyf[offsets[index]:offsets[index + 1]]
        for index, name in enumerate(font.getGlyphOrder())
    }


def samples(path):
    """Generate tangent normals away from the joins of the drawing's segments."""
    current = None
    start = None
    for verb, points in path:
        if verb == pathops.PathVerb.MOVE:
            current = start = points[0]
            continue
        if verb == pathops.PathVerb.CLOSE:
            points = (start,)
        control = (current, *points)
        current = points[-1]
        for t in (0.2, 0.35, 0.5, 0.65, 0.8):
            curve = control
            while len(curve) > 2:
                curve = tuple(
                    (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    for a, b in zip(curve, curve[1:])
                )
            a, b = curve
            length = math.dist(a, b)
            if length:
                yield (
                    (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                    ((a[1] - b[1]) / length, (b[0] - a[0]) / length),
                )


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


def quarter_turns(path):
    """Measure the tangent extents and diagonal depth of orthogonal turns."""
    for contour in path.contours:
        edges = []
        for verb, points in contour:
            if verb == pathops.PathVerb.MOVE:
                start = current = points[0]
            elif verb == pathops.PathVerb.CLOSE:
                if current != start:
                    edges.append((pathops.PathVerb.LINE, (current, start)))
            else:
                edges.append((verb, (current, *points)))
                current = points[-1]
        for index, (verb, incoming) in enumerate(edges):
            if verb != pathops.PathVerb.LINE:
                continue
            curves = []
            for offset in range(1, len(edges)):
                verb, outgoing = edges[(index + offset) % len(edges)]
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
                    advance = EM if code in FULLWIDTH_CODES else SMALL_ADVANCE if chr(code) in SMALL else ADVANCE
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
        ink_width = median(right - left for left, _, right, _ in cap_bounds)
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
            for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
                char = chr(code)
                if unicodedata.category(char) != "Lo":
                    continue
                small = char in SMALL
                target_height = x_height if small else cap_height
                target_width = ink_width * target_height / cap_height
                name = cmap[code]
                with self.subTest(char=char, flavor=font.flavor):
                    left, baseline, right, top = as_path(glyph_set, name).bounds
                    advance = glyph_set[name].width
                    self.assertAlmostEqual(baseline, 0, delta=1)
                    self.assertAlmostEqual(top - baseline, target_height, delta=target_height * 0.02)
                    self.assertAlmostEqual(right - left, target_width, delta=target_width * (0.02 if small else 0.1))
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

    def test_hiragana_turns_match_michroma_shoulders(self):
        original = self.original.getGlyphSet()
        cmap = self.original.getBestCmap()
        reference = [
            turn for char in "ODRCGU069" for turn in quarter_turns(as_path(original, cmap[ord(char)]))
        ]
        widths, heights = zip(*[(w, h) for w, h, _, outside in reference if outside and w >= 630])
        depths = {
            side: [depth for _, _, depth, outside in reference if outside == side]
            for side in (False, True)
        }
        for font in (self.ttf, self.web):
            outlines = font.getGlyphSet()
            for char, drawing in HIRAGANA.items():
                if "Q" not in drawing:
                    continue
                with self.subTest(char=char, flavor=font.flavor):
                    path = as_path(outlines, glyph_name(char))
                    self.assertTrue(any(verb == pathops.PathVerb.QUAD for verb, _ in path))
                    turns = list(quarter_turns(path))
                    # The pen offset reduces the diagonal depth of compact
                    # counters and adds depth at their outside shoulders.
                    for width, height, depth, outside in turns:
                        tolerance = 0.03 if min(width, height) >= 400 else 0.075
                        self.assertGreaterEqual(depth, min(depths[outside]) - tolerance)
                        self.assertLessEqual(depth, max(depths[outside]) + tolerance)
                    if char in "あおこしそちつてとのもらりるろゐ":
                        self.assertTrue(any(
                            outside and min(widths) - 80 <= width <= max(widths) + 120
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

        drawings = HIRAGANA | KATAKANA
        specimens = [
            (glyph_name(char),
             centerlines(drawing) if char in ITERATION_MARKS else fit_kana(char, drawing, CAP_HEIGHT)[0])
            for char, drawing in drawings.items()
        ]
        specimens += [
            (glyph_name(char), fit_kana(base, drawings[base], X_HEIGHT, width=SMALL_INK_WIDTH)[0])
            for char, base in SMALL.items()
        ]
        for char, drawing in MARKS.items():
            lines = centerlines(drawing, square_corners=True)
            shift = CAP_HEIGHT - expand(lines, axis_caps=True).bounds[3]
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
                    voiced_bodies[name] = base, VOICED_HEIGHTS.get(char, CAP_HEIGHT)
        for name, (base, height) in voiced_bodies.items():
            drawing = VOICED_DRAWINGS.get(base, drawings[base])
            specimens.append((name, fit_kana(base, drawing, height)[0]))
        specimens += [
            (glyph_name(char), centerlines(PUNCTUATION[char]))
            for char in "、。「」"
        ]
        glyph_set = self.ttf.getGlyphSet()
        for name, lines in specimens:
            with self.subTest(glyph=name):
                path = as_path(glyph_set, name)
                cuts = [
                    (*cross_section(path, center, normal),
                     math.hypot(stem * normal[0], bar * normal[1]) / 2)
                    for center, normal in samples(lines)
                    if path.contains(center)
                ]
                # Read both edges from the installed outline. Crossings can
                # increase one edge distance, so require a clear cut away from them.
                self.assertTrue(
                    any(abs(a - radius) <= 3 and abs(b - radius) <= 3 for a, b, radius in cuts),
                    "No clear cross-section at the expected weight",
                )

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
                if base not in VOICED_DRAWINGS and character not in VOICED_HEIGHTS:
                    self.assertEqual(body, glyph_name(base))
                for component in components:
                    self.assertEqual(component.getComponentInfo()[1], (1, 0, 0, 1, 0, 0))
                first, second = (as_path(glyph_set, name) for name in (body, accent))
                left, bottom, right, top = second.bounds
                self.assertGreaterEqual(left, SIDE_BEARING)
                self.assertGreaterEqual(bottom, 2 * CAP_HEIGHT / 3)
                self.assertLessEqual(right, ADVANCE - SIDE_BEARING)
                self.assertEqual(top, CAP_HEIGHT)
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
