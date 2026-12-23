"""Check the built site's character list against both generated font character indexes."""
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
site = ROOT / "site"

page = (site / "index.html").read_text(encoding="utf-8")
listed = json.loads(re.search(r'id="characters-data">(.*?)</script>', page, re.S)[1])
for path in ("docs/characters/index.csv", "docs/characters/bold/index.csv"):
    with (ROOT / path).open(encoding="utf-8", newline="") as source:
        expected = [(int(row["Unicode"][2:], 16), row["Name"])
                    for row in csv.DictReader(source) if row["Unicode"]]
    if not expected or [(point, name) for point, _, name in listed] != expected:
        raise SystemExit(f"The site's characters differ from {path}.")
print(f"The site lists the same {len(listed)} characters as both indexes.")

for asset in ("demo.js", "builder.js", "builder-data.js", "embed.js", "family.css", "metadata.json",
              "unicode.json", "OFL-Michroma.txt", "OFL-M-PLUS-2.txt"):
    assert (site / asset).stat().st_size, asset
for font in (ROOT / "fonts").iterdir():
    assert (site / "fonts" / font.name).read_bytes() == font.read_bytes(), font.name
metadata = json.loads((site / "metadata.json").read_text())
assert metadata["characters"] == len(listed)
points = []
for span in json.loads((site / "unicode.json").read_text())["all"].split(","):
    bounds = [int(value, 16) for value in span.removeprefix("U+").split("-")]
    points.extend(range(bounds[0], bounds[-1] + 1))
assert points == sorted(point for point, _, _ in listed)
