"""Render comparison, mixed-line and stroke-guide specimens to printable PNGs."""

from functools import lru_cache
from io import BytesIO
import json

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from build_font import FAMILY, FONT_BUILD_OPTIONS, ROOT, STEM, kana_widths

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
LINE_SIZE = 42
LINE_STEP = 65
MIXED_LINES = (
    "のりあかきは NORI",
    "はやぶさ かぐや こうのとり",
    "HAYABUSA2 はやぶさ2",
    "KAGUYA かぐや",
    "AKATSUKI あかつき",
    "KOUNOTORI こうのとり HTV-9",
    "HTV-X1 エイチティーブイ・エックス",
    "CREW DRAGON クルードラゴン",
    "STARSHIP スターシップ",
    "SOYUZ MS-27 ソユーズ",
    "ORION オリオン",
    "ARTEMIS アルテミス",
    "SLIM スリム",
    "Falcon 9 ファルコン9 Block 5",
    "Voyager 1 ボイジャー1ごう",
)
BOX_ROWS = (
    ("Capitals and figures / 大文字と数字", "HODGSR08"),
    ("Hiragana / ひらがな", "あのめぬはほまよ"),
    ("Katakana / カタカナ", "アコフユヨロクタ"),
)
PAIR_ROWS = (
    "フ/つ  コ/ユ/ヨ/ロ  ク/ケ/タ  ワ/ウ/フ",
    "ス/ヌ  ラ/テ/ヲ  シ/ツ  ソ/ン",
    "は/ほ  ぬ/め  わ/ね/れ  る/ろ  さ/き/ち  あ/お",
    "い/り  り/リ  こ/に/た  と/ヒ/ピ",
)
GOJUON = (
    "あいうえおかきくけこ",
    "さしすせそたちつてと",
    "なにぬねのはひふへほ",
    "まみむめもやゆよ",
    "らりるれろわをん",
)
KATAKANA_GOJUON = (
    "アイウエオカキクケコ",
    "サシスセソタチツテト",
    "ナニヌネノハヒフヘホ",
    "マミムメモヤユヨ",
    "ラリルレロワヲン",
)
KANA_SIZE = 96
CAPITAL_ROW = "HLEFTODR"
KATAKANA_CONTEXT = "ハヒフヘホ カキクケコ"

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
    bar_pixels = BODY_SIZE * metrics["crossbar"] / metrics["upm"]
    stem_pixels = BODY_SIZE * metrics["stroke"] / metrics["upm"]
    draw.rectangle((x + 21, baseline - bar_pixels, x + 61, baseline), fill=BLUE)
    draw.rectangle((x + 21, baseline - 17, x + 21 + stem_pixels, baseline), fill=BLUE)
    draw.text((x + 21, baseline + 6), f"{metrics['crossbar']} / {metrics['stroke']} u",
              font=face(NOTO, 12), fill=MUTED)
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


def mixed_pictures():
    font = face(OWN, LINE_SIZE)
    width = 2 * MARGIN + max(round(font.getlength(line)) for line in MIXED_LINES)
    height = TOP + (len(MIXED_LINES) - 1) * LINE_STEP + MARGIN
    filenames = {}
    for theme, background, foreground, accent in (
        ("light", PAPER, INK, BLUE),
        ("dark", "#191e27", "#f8f7f2", "#b8cde4"),
    ):
        image = Image.new("RGB", (width, height), background)
        draw = ImageDraw.Draw(image)
        draw.text((MARGIN, 28), FAMILY, font=face(OWN, 31), fill=accent)
        draw.text((MARGIN, 70), f"Mixed line / 混植 · {LINE_SIZE} px", font=face(NOTO, 19), fill=accent)
        for index, line in enumerate(MIXED_LINES):
            draw.text((MARGIN, TOP + index * LINE_STEP), line, anchor="ls", font=font, fill=foreground)
        filename = f"mixed-{theme}.png"
        image.save(DESTINATION / filename, optimize=True)
        filenames[theme] = filename
    return filenames


def kana_picture(group, rows, metrics):
    font = face(OWN, KANA_SIZE)
    lines = (CAPITAL_ROW, *rows)
    width = 2 * MARGIN + max(round(font.getlength(line)) for line in lines)
    first = 156
    step = 104
    height = first + step * (len(lines) - 1) + MARGIN
    image = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((MARGIN, 26), f"{GROUPS[group]} · {KANA_SIZE} px",
              font=face(NOTO, 26), fill=BLUE)
    cap = KANA_SIZE * metrics["capHeight"] / metrics["upm"]
    for index, line in enumerate(lines):
        baseline = first + index * step
        for guide in (baseline - cap, baseline):
            draw.line((MARGIN, guide, width - MARGIN, guide), fill=GUIDE)
        draw.text((MARGIN, baseline), line, anchor="ls", font=font, fill=INK)
    filename = f"{group}-all.png"
    image.save(DESTINATION / filename, optimize=True)
    return filename


def box_picture(metrics):
    cell_width = 106
    pair_width = 68 + max(round(face(OWN, LINE_SIZE).getlength(line)) for line in PAIR_ROWS)
    width = 2 * MARGIN + max(pair_width, cell_width * max(len(chars) for _, chars in BOX_ROWS))
    image = Image.new("RGB", (width, 648 + (len(PAIR_ROWS) - 1) * 57 + MARGIN), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((MARGIN, 28), FAMILY, font=face(OWN, 31), fill=BLUE)
    draw.text((MARGIN, 70), "Ink box / 字面の枠", font=face(NOTO, 19), fill=BLUE)
    draw.text((MARGIN, 101), "Capital-group widths · Cap height / 大文字のグループ別字面幅・キャップハイト",
              font=face(NOTO, 15), fill=MUTED)
    scale = BODY_SIZE / metrics["upm"]
    cap = metrics["capHeight"] * scale
    with TTFont(OWN) as font:
        widths = kana_widths(font)
        cmap, glyphs = font.getBestCmap(), font["glyf"]
        for index, (label, chars) in enumerate(BOX_ROWS):
            baseline = 232 + 108 * index
            draw.text((MARGIN, baseline - cap - 24), label, font=face(NOTO, 15), fill=MUTED)
            for column, char in enumerate(chars):
                center = MARGIN + (column + 0.5) * cell_width
                glyph = glyphs[cmap[ord(char)]]
                origin = center - (glyph.xMin + glyph.xMax) * scale / 2
                half_width = widths.get(char, glyph.xMax - glyph.xMin) * scale / 2
                draw.rectangle((center - half_width, baseline - cap, center + half_width, baseline),
                               outline=GUIDE)
                draw.text((origin, baseline), char, anchor="ls", font=face(OWN, BODY_SIZE), fill=INK)

    draw.text((MARGIN, 478), "Similar shapes / 似た字形", font=face(NOTO, 19), fill=BLUE)
    for size, first, step in ((16, 535, 20), (42, 648, 57)):
        font = face(OWN, size)
        draw.text((MARGIN, first), f"{size} px", anchor="ls", font=face(NOTO, 15), fill=MUTED)
        for index, line in enumerate(PAIR_ROWS):
            draw.text((MARGIN + 68, first + index * step), line, anchor="ls", font=font, fill=INK)
    filename = "ink-box.png"
    image.save(DESTINATION / filename, optimize=True)
    return filename


def pictures():
    data = json.loads((ROOT / "font-data.json").read_text(encoding="utf-8"))
    DESTINATION.mkdir(parents=True, exist_ok=True)
    sheet_files = {
        "mixed": mixed_pictures(),
        "hiraganaAll": kana_picture("hiragana", (*GOJUON, KATAKANA_CONTEXT), data["metrics"]),
        "katakanaAll": kana_picture("katakana", KATAKANA_GOJUON, data["metrics"]),
        "inkBox": box_picture(data["metrics"]),
    }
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
