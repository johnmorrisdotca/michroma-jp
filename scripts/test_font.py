import math
from statistics import median
import unittest
import unicodedata

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import pathops

from build_font import (
    ADVANCE, ALL_CODES, CAP_HEIGHT, COPYRIGHT, EM, FAMILY, FULLWIDTH_CODES,
    HIRAGANA_CODES, HORIZONTAL_STROKE, ITERATION_MARKS, KATAKANA_CODES, LICENSE,
    LICENSE_URL, MARK_HORIZONTAL, MARK_NAMES, MARK_VERTICAL, MARKS, PACKAGE,
    PUNCTUATION, ROOT, STEM, STYLE, UPSTREAM, VERSION, VERTICAL_STROKE, X_HEIGHT,
    centerlines, fit_kana, glyph_name,
)
from kana import HIRAGANA, KATAKANA, SMALL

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
                    advance = EM if code in FULLWIDTH_CODES else ADVANCE
                    self.assertEqual(metrics[cmap[code]][0], 0 if code in (0x3099, 0x309A) else advance)
                self.assertEqual(metrics["ellipsis.japanese"][0], ADVANCE)
                self.assertEqual(font["glyf"][cmap[0x3000]].numberOfContours, 0)
                self.assertTrue(font["OS/2"].ulCodePageRange1 & (1 << 17))

    def test_kana_fit_upstream_capital_and_lowercase_metrics(self):
        original_cmap = self.original.getBestCmap()
        originals = self.original.getGlyphSet()
        capitals = [original_cmap[ord(char)] for char in "HOMND"]
        widths = [originals[name].width for name in capitals]
        cap_bounds = [as_path(originals, name).bounds for name in capitals]
        cap_height = median(top for _, _, _, top in cap_bounds)
        ink_width = median(right - left for left, _, right, _ in cap_bounds)
        left_bearing = median(left for left, _, _, _ in cap_bounds)
        right_bearing = median(width - bounds[2] for width, bounds in zip(widths, cap_bounds))
        x_height = as_path(originals, original_cmap[ord("x")]).bounds[3]
        for font in (self.ttf, self.web):
            cmap = font.getBestCmap()
            glyph_set = font.getGlyphSet()
            full_sizes = []
            for code in (*HIRAGANA_CODES, *KATAKANA_CODES):
                char = chr(code)
                if unicodedata.category(char) != "Lo":
                    continue
                small = "LETTER SMALL" in unicodedata.name(char)
                target = x_height if small else cap_height
                name = cmap[code]
                with self.subTest(char=char, flavor=font.flavor):
                    left, baseline, right, top = as_path(glyph_set, name).bounds
                    advance = glyph_set[name].width
                    self.assertAlmostEqual(baseline, 0, delta=4)
                    self.assertAlmostEqual(top - baseline, target, delta=target * 0.025)
                    self.assertLessEqual(min(widths), advance)
                    self.assertLessEqual(advance, max(widths))
                    if not small:
                        full_sizes.append((right - left, left, advance - right))
            kana_width, kana_left, kana_right = (median(values) for values in zip(*full_sizes))
            with self.subTest(flavor=font.flavor):
                self.assertAlmostEqual(kana_width, ink_width, delta=ink_width * 0.1)
                self.assertAlmostEqual(kana_left, left_bearing, delta=VERTICAL_STROKE / 4)
                self.assertAlmostEqual(kana_right, right_bearing, delta=VERTICAL_STROKE / 4)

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
            (glyph_name(char), centerlines(drawing) if char in ITERATION_MARKS else fit_kana(drawing, CAP_HEIGHT)[0],
             stem, bar)
            for char, drawing in drawings.items()
        ]
        specimens += [
            (glyph_name(char), fit_kana(drawings[base], X_HEIGHT)[0], stem, bar)
            for char, base in SMALL.items()
        ]
        specimens += [
            (MARK_NAMES[char], centerlines(drawing), MARK_VERTICAL, MARK_HORIZONTAL)
            for char, drawing in MARKS.items()
        ]
        specimens += [
            (glyph_name(char), centerlines(PUNCTUATION[char], ADVANCE / 2), stem, bar)
            for char in "、。「」"
        ]
        glyph_set = self.ttf.getGlyphSet()
        for name, lines, vertical, horizontal in specimens:
            with self.subTest(glyph=name):
                path = as_path(glyph_set, name)
                cuts = [
                    (*cross_section(path, center, normal),
                     math.hypot(vertical * normal[0], horizontal * normal[1]) / 2)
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
        for char, width, height in (
            ("・", period.bounds[2] - period.bounds[0], period.bounds[3] - period.bounds[1]),
            ("ー", (dash.bounds[2] - dash.bounds[0]) * ADVANCE / original["endash"].width,
             dash.bounds[3] - dash.bounds[1]),
        ):
            with self.subTest(char=char):
                path = as_path(glyph_set, glyph_name(char))
                left, bottom, right, top = path.bounds
                self.assertAlmostEqual(right - left, width, delta=1)
                self.assertEqual(top - bottom, height)
                self.assertAlmostEqual(left + right, glyph_set[glyph_name(char)].width, delta=1)
                self.assertEqual(bottom + top, cap_height)
                self.assertEqual(path.area, (right - left) * (top - bottom))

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
                names = (glyph_name(base), MARK_NAMES[mark])
                components = glyphs[glyph_name(character)].components
                self.assertEqual([c.glyphName for c in components], list(names))
                for component in components:
                    self.assertEqual(component.getComponentInfo()[1], (1, 0, 0, 1, 0, 0))
                first, second = (as_path(glyph_set, name) for name in names)
                left, bottom, right, top = second.bounds
                self.assertGreaterEqual(left, 0)
                self.assertGreaterEqual(bottom, 0)
                self.assertLessEqual(right, ADVANCE)
                self.assertLessEqual(top, CAP_HEIGHT)
                self.assertEqual(pathops.op(first, second, pathops.PathOp.INTERSECTION).area, 0)
                first.stroke(2 * MARK_CLEARANCE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
                first.convertConicsToQuads(0.25)
                self.assertEqual(pathops.op(first, second, pathops.PathOp.INTERSECTION).area, 0)
        for mark, name in MARK_NAMES.items():
            self.assertEqual(
                glyphs[glyph_name(mark)].components[0].getComponentInfo(),
                (name, (1, 0, 0, 1, -ADVANCE, 0)),
            )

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
