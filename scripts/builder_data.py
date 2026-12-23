"""Write demo/builder-data.js: the outlines, advances, joins, pairs and mark anchors the builder page draws with."""
import argparse
import json

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from build_font import FAMILY, ROOT, package_version


def lookups(table, tag):
    """The lookups a feature names, each once, in the font's order."""
    found = {i for record in table.FeatureList.FeatureRecord if record.FeatureTag == tag
             for i in record.Feature.LookupListIndex}
    return [table.LookupList.Lookup[i] for i in sorted(found)]


def pairs(font, number):
    """Kerning as {"left right": units}. The first subtable that names a pair decides it, as in shaping."""
    order = font.getGlyphOrder()
    kern = {}
    for lookup in lookups(font["GPOS"].table, "kern"):
        for table in lookup.SubTable:
            if table.Format == 1:
                for first, pair_set in zip(table.Coverage.glyphs, table.PairSet):
                    for record in pair_set.PairValueRecord:
                        value = getattr(record.Value1, "XAdvance", 0)
                        kern.setdefault(f"{number[first]} {number[record.SecondGlyph]}", value)
                continue
            classes1, classes2 = table.ClassDef1.classDefs, table.ClassDef2.classDefs
            for first in table.Coverage.glyphs:
                row = table.Class1Record[classes1.get(first, 0)].Class2Record
                for second in order:
                    value = getattr(row[classes2.get(second, 0)].Value1, "XAdvance", 0)
                    if value:
                        kern.setdefault(f"{number[first]} {number[second]}", value)
    return {key: value for key, value in sorted(kern.items()) if value}


def ligatures(font, tag, number):
    joins = {}
    for lookup in lookups(font["GSUB"].table, tag):
        if lookup.LookupType != 4:
            continue
        for table in lookup.SubTable:
            for first, found in table.ligatures.items():
                for ligature in found:
                    if len(ligature.Component) == 1:
                        key = f"{number[first]} {number[ligature.Component[0]]}"
                        joins[key] = number[ligature.LigGlyph]
    return dict(sorted(joins.items()))


def anchors(font, number):
    """Mark-to-base anchors: {mark: [class, x, y]} and {base: {class: [x, y]}}."""
    marks, bases = {}, {}
    for lookup in lookups(font["GPOS"].table, "mark"):
        if lookup.LookupType != 4:
            continue
        for index, table in enumerate(lookup.SubTable):
            for name, record in zip(table.MarkCoverage.glyphs, table.MarkArray.MarkRecord):
                anchor = record.MarkAnchor
                marks[number[name]] = [f"{index}.{record.Class}", anchor.XCoordinate, anchor.YCoordinate]
            for name, record in zip(table.BaseCoverage.glyphs, table.BaseArray.BaseRecord):
                for kind, anchor in enumerate(record.BaseAnchor):
                    if anchor:
                        bases.setdefault(number[name], {})[f"{index}.{kind}"] = [anchor.XCoordinate, anchor.YCoordinate]
    return marks, bases


def read(style):
    with TTFont(ROOT / "fonts" / f"MicromaJP-{style}.ttf") as font:
        order = font.getGlyphOrder()
        number = {name: i for i, name in enumerate(order)}
        glyph_set = font.getGlyphSet()
        glyphs = []
        for name in order:
            pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:g}")
            # SVG counts y downward.
            glyph_set[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
            glyph = font["glyf"][name]
            box = ((glyph.xMin, glyph.xMax, glyph.yMin, glyph.yMax)
                   if glyph.numberOfContours else (0, 0, 0, 0))
            glyphs.append([font["hmtx"][name][0], *box, pen.getCommands()])
        marks, bases = anchors(font, number)
        cmap = {point: number[name] for point, name in sorted(font.getBestCmap().items())}
        return cmap, {"glyphs": glyphs, "kern": pairs(font, number), "joins": ligatures(font, "ccmp", number),
                      "liga": ligatures(font, "liga", number), "marks": marks, "bases": bases}


def generate():
    weights = {}
    for weight, style in ((400, "Regular"), (700, "Bold")):
        cmap, weights[weight] = read(style)
    with TTFont(ROOT / "fonts/MicromaJP-Regular.ttf") as font:
        data = {
            "family": FAMILY,
            "copyright": font["name"].getDebugName(0),
            "license": "OFL-1.1",
            "version": package_version(),
            "unitsPerEm": font["head"].unitsPerEm,
            "cmap": cmap,
            "weights": weights,
        }
    return "globalThis.MICROMA = " + json.dumps(data, separators=(",", ":")).replace("],[", "],\n[") + ";\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "demo/builder-data.js"
    if args.check:
        if path.read_text(encoding="utf-8") != generate():
            raise SystemExit("Regenerate demo/builder-data.js with python scripts/builder_data.py")
    else:
        path.write_text(generate(), encoding="utf-8", newline="\n")
