"""Check the built grid against both generated font character indexes."""
import csv
import json
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Grid(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.point = None
        self.field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "li":
            self.point = attrs.get("data-codepoint")
            self.character = ""
            self.name = ""
        elif tag == "span" and self.point:
            classes = attrs.get("class", "").split()
            if "glyph-form" in classes:
                self.field = "character"
            elif "glyph-name" in classes:
                self.field = "name"

    def handle_data(self, data):
        if self.field == "character":
            self.character += data
        elif self.field == "name":
            self.name += data

    def handle_endtag(self, tag):
        if tag == "span":
            self.field = None
        if tag == "li" and self.point:
            self.rows.append((self.point, self.character, self.name))
            self.point = None


grid = Grid()
grid.feed((ROOT / "dist/demo/index.html").read_text(encoding="utf-8"))
grid.close()
for path in ("docs/characters/index.csv", "docs/characters/bold/index.csv"):
    with (ROOT / path).open(encoding="utf-8", newline="") as source:
        expected = [(row["Unicode"], row["Character"], row["Name"])
                    for row in csv.DictReader(source) if row["Unicode"]]
    if not expected or grid.rows != expected:
        raise SystemExit(f"The demo character grid differs from {path}.")
print(f"The demo grid matches both indexes for all {len(grid.rows)} characters.")

demo = ROOT / "dist/demo"
for asset in ("demo.js", "style.css", "metadata.json", "unicode.json", "family/LICENSE"):
    assert (demo / asset).stat().st_size, asset
metadata = json.loads((demo / "metadata.json").read_text())
assert metadata["characters"] == len(grid.rows)
ranges = json.loads((demo / "unicode.json").read_text())["all"].split(",")
points = []
for span in ranges:
    bounds = [int(value, 16) for value in span.removeprefix("U+").split("-")]
    points.extend(range(bounds[0], bounds[-1] + 1))
assert points == sorted(int(row[0][2:], 16) for row in grid.rows)
