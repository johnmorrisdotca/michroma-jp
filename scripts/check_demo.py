"""Check the built grid against both generated font character indexes."""
import csv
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
