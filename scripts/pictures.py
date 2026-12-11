"""Render comparison, mixed-line and stroke-guide specimens to printable PNGs."""

from functools import lru_cache
from io import BytesIO
import json

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from build_font import ADVANCE, FAMILY, FONT_BUILD_OPTIONS, ROOT, STEM, STROKE

PAPER = "#f8f7f2"
CARD = "#fffefa"
INK = "#1b2431"
BLUE = "#133b69"
GUIDE = "#bac7d7"
MUTED = "#485465"

COLUMNS, ROWS = 4, 8
CARD_W, CARD_H = 316, 222
MARGIN, TOP = 32, 154
BODY_SIZE = 76
COMPARE_SIZE = 37
MIXED_SIZE = 22

OWN = ROOT / "fonts" / f"{STEM}.ttf"
COMPARE = ROOT / "review" / "fonts"
MPLUS = COMPARE / "MPLUS1p-Bold.ttf"
NOTO = COMPARE / "NotoSansJP-Regular.ttf"
DESTINATION = ROOT / "public" / "review" / "sheets"
GROUPS = {
    "hiragana": "Hiragana / ひらがな",
    "katakana": "Katakana / カタカナ",
    "punctuation": "Punctuation / 約物と全角文字",
}


@lru_cache
def face(path, size):
    source = BytesIO(japanese_review_font()) if path == OWN else str(path)
    return ImageFont.truetype(source, size, layout_engine=ImageFont.Layout.BASIC)


@lru_cache
def japanese_review_font():
    # Basic FreeType layout does not apply language-specific substitutions.
    # All cells on the picture sheet show the Japanese form of the ellipsis.
    with TTFont(OWN, recalcTimestamp=False, cfg=FONT_BUILD_OPTIONS) as font:
        for cmap in font["cmap"].tables:
            if cmap.isUnicode():
                cmap.cmap[0x2026] = "ellipsis.japanese"
        buffer = BytesIO()
        font.save(buffer)
        return buffer.getvalue()


def display(char):
    return "\u3000" + char if char in "\u3099\u309A" else char


def draw_card(draw, char, x, y, metrics):
    draw.rectangle((x, y, x + CARD_W, y + CARD_H), fill=CARD, outline=GUIDE)
    draw.text((x + 13, y + 11), f"U+{ord(char):04X}", font=face(NOTO, 15), fill=MUTED)
    center = x + CARD_W / 2
    baseline = y + 98
    for offset in (0, metrics["xHeight"], metrics["capHeight"]):
        gy = baseline - offset * BODY_SIZE / metrics["upm"]
        draw.line((center - 52, gy, center + 52, gy), fill=GUIDE)
    stroke_pixels = BODY_SIZE * STROKE / ADVANCE
    draw.rectangle((x + 21, baseline - stroke_pixels, x + 61, baseline), fill=BLUE)
    draw.text((x + 21, baseline + 6), f"{STROKE} u", font=face(NOTO, 12), fill=MUTED)
    draw.text((center, baseline), display(char), anchor="ms", font=face(OWN, BODY_SIZE), fill=INK)

    samples = (
        (OWN, FAMILY),
        (MPLUS, "M PLUS 1p"),
        (NOTO, "Noto Sans JP"),
    )
    for i, (path, label) in enumerate(samples):
        cx = x + (i + 0.5) * CARD_W / len(samples)
        draw.text((cx, y + 151), display(char), anchor="ms", font=face(path, COMPARE_SIZE), fill=INK)
        draw.text((cx, y + 156), label, anchor="mt", font=face(NOTO, 12), fill=MUTED)

    draw.line((x + 16, y + 180, x + CARD_W - 16, y + 180), fill=GUIDE)
    mixed = f"Aa {display(char)} Xx"
    draw.text((center, y + 209), mixed, anchor="ms", font=face(OWN, MIXED_SIZE), fill=INK)


def pictures():
    data = json.loads((ROOT / "font-data.json").read_text(encoding="utf-8"))
    DESTINATION.mkdir(parents=True, exist_ok=True)
    sheet_files = {}
    for key, label in GROUPS.items():
        chars = data[key]
        per_sheet = COLUMNS * ROWS
        pages = (len(chars) + per_sheet - 1) // per_sheet
        sheet_files[key] = []
        for page in range(pages):
            part = chars[page * per_sheet:(page + 1) * per_sheet]
            height = TOP + ((len(part) + COLUMNS - 1) // COLUMNS) * CARD_H + MARGIN
            width = MARGIN * 2 + COLUMNS * CARD_W + 1
            image = Image.new("RGB", (width, height), PAPER)
            draw = ImageDraw.Draw(image)
            draw.text((MARGIN, 28), FAMILY, font=face(OWN, 37), fill=BLUE)
            draw.text((MARGIN, 78), label, font=face(NOTO, 23), fill=INK)
            draw.text(
                (MARGIN, 113),
                "Comparison / 比較     Mixed line / 混植     Stroke guide / 線幅ガイド",
                font=face(NOTO, 16), fill=MUTED,
            )
            draw.text((width - MARGIN, 81), f"{page + 1} / {pages}", anchor="rt", font=face(NOTO, 20), fill=BLUE)
            for i, char in enumerate(part):
                row, col = divmod(i, COLUMNS)
                draw_card(draw, char, MARGIN + col * CARD_W, TOP + row * CARD_H, data["metrics"])

            filename = f"{key}-{page + 1}.png"
            sheet_files[key].append(filename)
            image.save(DESTINATION / filename, optimize=True)

    (ROOT / "review" / "pictures.json").write_text(
        json.dumps(sheet_files, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    pictures()
