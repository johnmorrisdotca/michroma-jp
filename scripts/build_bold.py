"""Build the Bold companion from the released Regular and pinned variable kana."""
import argparse
from math import hypot
from pathlib import Path
from unicodedata import normalize

from fontTools.misc.transform import Transform
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont, woff2
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, USE_MY_METRICS

from bold_drawings import DRAWINGS, LOOP_EDITS
from build_font import (AINU_BASES, DISPLAY_GLYPHS, FAMILY, LOWER_TURNS,
                        ROOT, SPACING_MARKS, KanaOutlines, contour_points,
                        glyf_name, package_version, source_file, splice_contours)

POSTSCRIPT = "MicromaJP-Bold"


def drawing(char):
    width, path = DRAWINGS[char]
    pen = TTGlyphPen(None)
    parse_path(path, pen)
    glyph = pen.glyph(dropImpliedOnCurves=char in "gjt")
    glyph.recalcBounds({})
    return glyph, width


def expand(glyph, dx, dy, keep_height=True):
    """Move the two edges along their normals, intersecting adjacent tangents.

    The two axes have separate contrast targets. Limit the miter at acute
    points and keep each Latin alignment zone at its original height.
    """
    y0, y1 = glyph.yMin, glyph.yMax
    start = 0
    for end in glyph.endPtsOfContours:
        points = glyph.coordinates[start:end+1]
        normals = []
        for i, (x, y) in enumerate(points):
            a, b = points[i-1]
            size = hypot(x-a, y-b) or 1
            normals.append(((b-y)/size, (x-a)/size))
        for i, (x, y) in enumerate(points):
            u, v = normals[i]
            a, b = normals[(i+1) % len(points)]
            divisor = max(0.32, 1 + u*a + v*b)
            xx = x + dx * (u+a) / divisor
            yy = y + dy * (v+b) / divisor
            if keep_height:
                yy = y0 + (yy-y0+dy) * (y1-y0) / (y1-y0+2*dy)
            glyph.coordinates[start+i] = round(xx), round(yy)
        start = end+1
    glyph.recalcBounds({})


def latin_details(name, c, g):
    """Tune short strokes, joins and punctuation after expanding the stems."""
    pts = g.coordinates
    if name in ("question", "questiondown"):
        for i in (0, g.endPtsOfContours[0]):
            x, y = pts[i]
            pts[i] = x, y + (95 if c == "?" else -95)
    if name in ("quotedblleft", "quotedblright", "quotedbl", "quotedblbase",
                "guillemotright", "guillemotleft"):
        # Double punctuation needs enough space for each side to read separately.
        right = max(range(2), key=lambda i: min(x for x, y in contour_points(g, i)))
        dx = 188 if c in "«»" else 118
        start = 0 if not right else g.endPtsOfContours[0]+1
        for i in range(start, g.endPtsOfContours[right]+1):
            x, y = pts[i]
            pts[i] = x+dx, y
    if c in ("X", "x", "K", "¥"):
        for i, (x, y) in enumerate(pts):
            if abs(y-g.yMax)<50:
                pts[i] = x, g.yMax
            if abs(y)<50:
                pts[i] = x, 0
    if c == "6":
        pts[30], pts[31] = (461, 839), (520, 929)
    if c == "Æ":
        pts[-1] = pts[-2][0], pts[-1][1]
    if c == "æ":
        pts[14], pts[15] = (1090, 700), (1250, 635)
        pts[25], pts[26], pts[27] = (500, 884), (500, 821), (164, 821)
    if c == "đ":
        for i in (15, 16, 28):
            pts[i] = (pts[19][0], pts[i][1])
    if c == "ħ":
        pts[11], pts[12] = (369, 950), (484, 1104)
        for i in range(13, 18):
            x, y = pts[i]
            pts[i] = x, y-100 if i<16 else y-60
    if c == "ŋ":
        pts[15], pts[16] = (505, 0), (167, 0)
        pts[19], pts[20] = (505, 1020), (547, 1090)
    if c == "ø":
        pts[36], pts[37] = (862, 919), (852, 919)
    if name == "uni0307":
        pts[:] = GlyphCoordinates([(55, 1288), (55, 1536), (393, 1536), (393, 1288)])
    if c == "ŉ":
        for i in range(4):
            pts[i] = pts[i][0]-140, pts[i][1]
    if c == "ȷ":
        j, _ = drawing("j")
        g.coordinates = GlyphCoordinates(j.coordinates[4:])
        g.flags, g.endPtsOfContours = j.flags[4:], [11]
    if c in ("p", "q", "d", "þ"):
        # Reuse b's shoulder and bowl with a reflected or extended stem.
        b, _ = drawing("b")
        p = b.coordinates
        if c in ("p", "q", "þ"):
            p[4] = 110, -384
            p[3] = 443, -384
        if c in ("p", "q"):
            p[5], p[6] = (110, 1152), (448, 1152)
        if c in ("q", "d"):
            for i, (x, y) in enumerate(p):
                p[i] = 1728-x, y
            for lo, hi in zip([-1]+b.endPtsOfContours, b.endPtsOfContours):
                p[lo+1:hi+1] = GlyphCoordinates(reversed(p[lo+1:hi+1]))
                b.flags[lo+1:hi+1] = b.flags[lo+1:hi+1][::-1]
        g.coordinates, g.flags = p, b.flags
        g.endPtsOfContours, g.numberOfContours = b.endPtsOfContours, b.numberOfContours


def fit_edges(g, width, minimum):
    left = max(minimum-g.xMin, 0)
    right = max(minimum+g.xMax-width, 0)
    if left:
        if g.isComposite():
            for part in g.components:
                part.x += left
        else:
            g.coordinates.translate((left, 0))
    return width+left+right, left


def latin(font):
    glyf, metrics = font['glyf'], font['hmtx']
    cmap = font.getBestCmap()
    chars = {n: chr(cp) for cp, n in cmap.items()}
    original = dict(metrics.metrics)
    shift = {}
    inverted = "ȂȃȆȇȊȋȎȏȒȓȖȗ"
    names = font.getGlyphOrder()[:font.getGlyphID("uni3000")]
    for name in names:
        g = glyf[name]
        if g.numberOfContours <= 0:
            continue
        c = chars.get(name, "")
        if c and c in inverted:
            continue
        width = original[name][0]
        if c in DRAWINGS:
            g, new_width = drawing(c)
            glyf[name] = g
        else:
            # Avoid crowding the small apertures of diacritics, fractions and symbols.
            dx, dy, extra = 79, 78, 84
            if c.islower() or name == "a.ss01":
                dx, dy, extra = 73, 68, 88
            if c.isdigit() or name in ("germandbls", "AE", "OE", "ae", "oe"):
                dx, dy = 72, 65
            if not width or name.endswith(".alt"):
                dx, dy, extra = 38, 33, 0
            elif name.endswith(".dnom") or g.yMax-g.yMin < 900:
                dx, dy, extra = 45, 39, 66
            elif not c.isalpha() and not c.isdigit() and name != "R.ss02":
                dx, dy = 56, 52
            if c in ("ı", "l", "ȷ"):
                dx, dy, extra = 73, 68, 144
            if name in ("period", "colon", "semicolon", "comma", "periodcentered"):
                dx, dy, extra = 66, 61, 126
            if c in ("©", "§", "ħ", "ð", "đ"):
                dx, dy = 39, 34
            if c == "®":
                dx, dy = 26, 23
            if name == "uni0304":
                dy = 43
            expand(g, dx, dy, keep_height=g.yMax-g.yMin > 520 or (not width and name != "uni0304"))
            new_width = width + extra
            g.coordinates.translate((extra//2, 0))
            g.recalcBounds(glyf)
        latin_details(name, c, g)
        g.recalcBounds(glyf)
        shift[name] = (new_width-width)//2
        if new_width and c not in ("j", "ȷ", "⁄", "y"):
            minimum = 55 if c in "«»“”„\"'" else 46
            new_width, left = fit_edges(g, new_width, minimum)
            shift[name] += left
            g.recalcBounds(glyf)
        metrics[name] = new_width, g.xMin

    # The original inverted breve letters are flattened copies. Use the
    # actual Bold base and combining mark so both ways of typing them match.
    for c, base in zip(inverted, "AaEeIıOoRrUu", strict=True):
        name, base_name = cmap[ord(c)], cmap[ord(base)]
        mark = cmap[0x311]
        accent = glyf[mark]
        old = glyf[name]
        mid = old.coordinates[old.endPtsOfContours[-2]+1][0] + shift[base_name]
        pen = TTGlyphPen(glyf)
        pen.addComponent(base_name, Transform())
        pen.addComponent(mark, Transform(dx=mid-(accent.xMin+accent.xMax)//2,
                                         dy=old.yMax-accent.yMax))
        glyf[name] = pen.glyph()
        glyf[name].recalcBounds(glyf)
        new_width, _ = fit_edges(glyf[name], metrics[base_name][0], 40)
        glyf[name].recalcBounds(glyf)
        metrics[name] = new_width, glyf[name].xMin

    for name in names:
        g = glyf[name]
        if not g.isComposite() or chars.get(name, " ") in inverted:
            continue
        # A ligature's following letters move with the preceding advances.
        # A mark follows the centre of its base and keeps zero advance.
        width = original[name][0]
        delta = 0
        anchor = 0
        for part in sorted(g.components, key=lambda p: p.x):
            n = part.glyphName
            if original[n][0]:
                part.x += delta
                anchor = delta + shift.get(n, 0)
                delta += metrics[n][0] - original[n][0]
        for part in g.components:
            if not original[part.glyphName][0]:
                part.x += anchor
        g.recalcBounds(glyf)
        if name in ("lcaron", "dcaron"):
            g.components[-1].x += 120
            g.recalcBounds(glyf)
        new_width, _ = fit_edges(g, width+delta, 44) if width else (0, 0)
        g.recalcBounds(glyf)
        for part in g.components:
            if metrics[part.glyphName][0] != new_width:
                part.flags &= ~USE_MY_METRICS
        metrics[name] = new_width, g.xMin
        shift[name] = delta//2

    # Retain mark attachment for combinations outside the precomposed set.
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for table in lookup.SubTable:
                for name, base in zip(table.BaseCoverage.glyphs, table.BaseArray.BaseRecord):
                    for anchor in base.BaseAnchor:
                        if anchor:
                            anchor.XCoordinate += shift.get(name, 0)


def stroke(glyph, index, points, flags):
    splice_contours(glyph, index, 1, points, flags, [len(points)-1])


def feet(kana, j):
    """Join full-size j turns to both KA shoulders and the upright stems."""
    first = j.endPtsOfContours[0]+1
    ref, flags = j.coordinates[first:], list(j.flags[first:])
    for c in "かカヵけオォせ":
        glyph = kana.outlines[glyf_name(ord(c))]
        i = int(c in "オォせ")
        old = contour_points(glyph, i)
        bottom, top = min(y for x, y in old), max(y for x, y in old)
        right = max(x for x, y in old if y == top)
        if c == "か":
            right = old[32][0]
        elif c in "カヵ":
            right -= 26
        p = [(right+x-ref[8][0], bottom+y-ref[0][1]) for x, y in ref]
        if c == "か":
            middle = [(p[5][0], 655)] + list(old[13:33]) + [(right, 655)]
            on = [0] + list(glyph.flags[13:33]) + [0]
        elif c in "カヵ":
            lower = old[17][1]
            middle = [(p[5][0], lower-200), (p[5][0]+26, lower),
                      old[17], old[18], old[19], (right+26, lower-150),
                      (right, lower-280)]
            on = [0, 1, 1, 1, 1, 0, 0]
        else:
            middle = [(p[6][0], top), (right, top)]
            on = [1, 1]
        stroke(glyph, i, p[:6]+middle+p[8:], flags[:6]+on+flags[8:])


def lips(kana, g):
    """Translate the complete g turn and keep the original right terminal."""
    for c, (i, left, join) in LOWER_TURNS.items():
        glyph = kana.outlines[glyf_name(ord(c))]
        old = contour_points(glyph, i)
        start = glyph.endPtsOfContours[i-1]+1 if i else 0
        x0, y0 = old[left][0], old[0][1]
        bend = [(x+x0-g.coordinates[5][0], y+y0-g.coordinates[0][1])
                for x, y in g.coordinates[:11]]
        # Avoid folding the tangent back on the two shortest strokes.
        anchor = max(bend[-1][0]+12, old[join][0])
        end = list(old[join:]) + [old[0]]
        end[0] = anchor, bend[-1][1]
        end[1] = max(anchor+16, end[1][0]), bend[-1][1]
        end[-1] = max(anchor, end[-1][0]), y0
        flags = list(g.flags[:11])+list(glyph.flags[start+join:start+len(old)])+[1]
        stroke(glyph, i, bend+end, flags)
    kana.fit_hiragana_bars()


def variants(kana):
    """Scale the finished full-size contours so the variants inherit every edit."""
    shapes, widths = kana.outlines, kana.advances

    def scale(c, base, sx, sy, centre, bottom, width):
        src = glyf_name(ord(base))
        mid = widths[src]/2
        tr = Transform(sx, 0, 0, sy, centre-sx*mid, bottom)
        kana.add(c, lambda pen: kana.existing_shape(pen, base, tr), width)

    for c, base in zip("ゕゖ", "かけ"):
        width = round(widths[glyf_name(ord(base))]*0.76)+140
        scale(c, base, .76, .76, width/2, 0, width)
    for offset, base in enumerate(AINU_BASES):
        scale(chr(0x31F0+offset), base, .73, .73, 1200, 15, 2400)
    for cp in range(0xFF61, 0xFF9E):
        scale(chr(cp), normalize("NFKC", chr(cp)), .5, .94, 600, 15, 1200)
    for c, mark in SPACING_MARKS.items():
        source = shapes[glyf_name(ord(mark))]
        source.recalcBounds({})
        width = 1200 if ord(c) >= 0xFF00 else 2400
        dx = round((width-source.xMin-source.xMax)/2)
        kana.add(c, lambda pen: kana.existing_shape(pen, mark, Transform(dx=dx)), width)

    def small_pu(pen):
        kana.existing_shape(pen, "ㇷ", Transform(dx=-95))
        kana.existing_shape(pen, "゚", Transform(.75, 0, 0, .75, 2190, 500))
    kana.add("ainuSmallPu", small_pu)


def japanese(font, cache):
    donor = TTFont(source_file(cache, "MPLUS2-Variable.ttf"))
    kana = KanaOutlines(donor)
    kana.donor_glyphs = donor.getGlyphSet(location={"wght": 725})
    kana.populate()
    kana.refine_hiragana()
    shapes, widths = kana.outlines, kana.advances
    for c in DISPLAY_GLYPHS:
        name = glyf_name(ord(c))
        g = shapes[name]
        g.recalcBounds({})
        direction = -1 if c in "ニー゠" else 1
        expand(g, direction*76, direction*60, keep_height=False)
    for c in DRAWINGS:
        if ord(c) >= 0x3000:
            name = glyf_name(ord(c))
            shapes[name], widths[name] = drawing(c)

    for c, runs in LOOP_EDITS.items():
        glyph = shapes[glyf_name(ord(c))]
        for start, points in runs.items():
            glyph.coordinates[start:start+len(points)] = GlyphCoordinates(points)
    # Leave daylight between the descending diagonal and NU's larger loop.
    nu = shapes[glyf_name(ord("ぬ"))].coordinates
    for i in (*range(33), *range(66, 73)):
        x, y = nu[i]
        nu[i] = x+196, y
    widths[glyf_name(ord("ぬ"))] = 2860
    latin_glyphs = font["glyf"]
    feet(kana, latin_glyphs["j"])
    kana.fit_rightward_turns(latin_glyphs["t"])
    kana.fit_se_corner(latin_glyphs["t"])
    kana.fit_mo_bars()
    lips(kana, latin_glyphs["g"])
    variants(kana)
    # Round the two edges of the halfwidth stem in opposite directions.
    mo = shapes[glyf_name(ord("ﾓ"))]
    for i in (10, 11, 12):
        x, y = mo.coordinates[i]
        mo.coordinates[i] = x-1, y
    kana.fit_handakuten(thickness=117)
    kana.fit_halfwidth_marks()
    # Clear the wider upright of は with either mark.
    kana.compose_kana(ha_lift=88)
    for name, g in shapes.items():
        latin_glyphs[name] = g
    for name, g in shapes.items():
        g.recalcBounds(latin_glyphs)
        font["hmtx"][name] = widths[name], getattr(g, "xMin", 0)


def build(cache):
    font = TTFont(ROOT / "fonts/MicromaJP-Regular.ttf", recalcTimestamp=False)
    font["glyf"].removeHinting()
    for table in ("prep", "fpgm", "cvt "):
        if table in font:
            del font[table]
    latin(font)
    japanese(font, cache)
    version = package_version()
    labels = {2: "Bold", 3: f"{version};{POSTSCRIPT}", 4: FAMILY+" Bold",
              5: f"Version {version}", 6: POSTSCRIPT, 17: "Bold"}
    for record in font["name"].names:
        if record.nameID in labels:
            record.string = labels[record.nameID].encode(record.getEncoding())
    font["OS/2"].usWeightClass = 700
    font["OS/2"].fsSelection = (font["OS/2"].fsSelection & ~64) | 32
    font["head"].macStyle |= 1
    # Account for the highest stacked accent (ring with acute).
    font["OS/2"].usWinAscent = max(font["OS/2"].usWinAscent,
                                   max(getattr(g, "yMax", 0) for g in font["glyf"].glyphs.values()))
    font["OS/2"].recalcAvgCharWidth(font)
    return font


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".font-sources"))
    parser.add_argument("--output", type=Path, default=ROOT / "fonts" / f"{POSTSCRIPT}.ttf")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    build(args.cache).save(args.output)
    woff2.compress(args.output, args.output.with_suffix(".woff2"))
