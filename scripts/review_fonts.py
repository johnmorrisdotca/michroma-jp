"""Prepare the comparison faces used only by the review pages and pictures."""

from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from build_font import ALL_CODES, FONT_BUILD_OPTIONS, ROOT

REVISION = "cca9a331ea4ebfc107c7dca8039eb713992a5dcd"
SOURCES = {
    "MPLUS1p-Bold": (
        "mplus1p/MPLUS1p-Bold.ttf",
        "76eb077b0a31ca33ca40238e47da5a17e2786741607cec09678d7d2e5ab1afc1",
    ),
    "NotoSansJP-Regular": (
        "notosansjp/NotoSansJP%5Bwght%5D.ttf",
        "c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f",
    ),
}
LABELS = (
    "Hiragana / ひらがな  Katakana / カタカナ  Punctuation / 約物と全角文字  "
    "Comparison / 比較  Mixed line / 混植  Stroke guide / 線幅ガイド  文字校正見本"
)
BOX_LABELS = "字面の枠 大文字の字面幅の中央値・キャップハイト 大文字と数字 似た字形"


def fetch(file: str, checksum: str, cache: Path):
    if not cache.exists():
        url = f"https://raw.githubusercontent.com/google/fonts/{REVISION}/ofl/{file}"
        with urlopen(url, timeout=30) as response:
            data = response.read()
        if sha256(data).hexdigest() != checksum:
            raise ValueError(f"Unexpected source bytes for {file}")
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    if sha256(cache.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Unexpected cached source bytes in {cache}")
    return cache


def prepare():
    destination = ROOT / "review" / "fonts"
    destination.mkdir(parents=True, exist_ok=True)
    for name, (path, checksum) in SOURCES.items():
        cache = ROOT / ".cache" / "comparison" / f"{name}.ttf"
        font = TTFont(fetch(path, checksum, cache), recalcTimestamp=False, cfg=FONT_BUILD_OPTIONS)
        if "fvar" in font:
            font = instantiateVariableFont(font, {"wght": 400}, inplace=True, updateFontNames=True)
        options = subset.Options()
        options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
        subsetter = subset.Subsetter(options=options)
        labels = LABELS + BOX_LABELS if name == "NotoSansJP-Regular" else LABELS
        subsetter.populate(unicodes=[*range(32, 127), *ALL_CODES, *map(ord, labels)])
        subsetter.subset(font)
        font.save(destination / f"{name}.ttf")


if __name__ == "__main__":
    prepare()
