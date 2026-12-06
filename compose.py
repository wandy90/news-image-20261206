#!/usr/bin/env python3
"""Compose the 6 December 2026 front page of "THE WORLD IN ONE DAY".

Builds entry.png (832x1024) beside this script from spot-grid.webp, a 3x3
sheet of engraved spot illustrations drawn for the day's nine stories:

    python3 compose.py

Layout: a cream broadsheet page — masthead, the date in bold caps, then a
three-by-three grid of stories (illustration, headline, short standfirst),
and an IN BRIEF strip along the foot. The illustrations are flattened to
greyscale so the sheet reads as one engraved edition, and their paper-
white backgrounds are keyed to the page colour before pasting.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GRID_PATH = os.path.join(HERE, "spot-grid.webp")
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 832, 1024
PAPER = (250, 246, 236)
INK = (18, 18, 18)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

STORIES = [
    (
        "1. ISRAEL KILLS HAMAS ARMED-WING CHIEF",
        "Israel's military says it killed Nafez Sbeih, chief of Hamas's "
        "armed wing, in an overnight strike on Gaza City — the fifth man "
        "to lead the wing since the war began.",
    ),
    (
        "2. SCHUMER TO RETIRE IN 2028",
        "Chuck Schumer, the Senate's top Democrat, will not seek another "
        "term in 2028, closing a career in Congress that has lasted "
        "nearly half a century.",
    ),
    (
        "3. SEARCH FOR MH370 RESUMES",
        "The deep-sea search for the wreckage of Malaysia Airlines flight "
        "MH370 resumed on Sunday, more than 12 years after the plane "
        "vanished; families will be told of any findings.",
    ),
    (
        "4. TWELVE DEAD IN UKRAINE STRIKES",
        "Russian attacks killed twelve people across Ukraine and "
        "targeted the Kaniv dam. CIA chief John Ratcliffe says Putin is "
        "unlikely to seek peace before spring.",
    ),
    (
        "5. EISENKOT FACES MIDNIGHT DEADLINE",
        "Gadi Eisenkot, Benjamin Netanyahu's chief rival, has until "
        "midnight to announce a new government in Israel, or see the "
        "mandate pass from his hands.",
    ),
    (
        "6. IRAN TO LICENCE WOMEN RIDERS",
        "Iran has begun licensing women to ride motorcycles, a "
        "long-delayed reform; police say the first licences will be "
        "issued on 22 December.",
    ),
    (
        "7. FIGHTING ERUPTS IN BAIDOA",
        "Heavy fighting broke out in Somalia's southern city of Baidoa "
        "on Sunday, with local media and the state news agency giving "
        "conflicting accounts of the battle.",
    ),
    (
        "8. GAMBIA AWAITS ITS VERDICT",
        "Polls have closed in Gambia's presidential election as Adama "
        "Barrow seeks a third term; voters there cast marbles, and the "
        "count is awaited.",
    ),
    (
        "9. AI FINDS FLAWS IN ENCRYPTION",
        "OpenAI and Anthropic say their unreleased AI models "
        "independently found vulnerabilities in the mathematical "
        "foundations of internet encryption, prompting a US warning.",
    ),
]

BRIEF = (
    "IN BRIEF — Eight hostages killed as the Reko Diq mine attack in "
    "Pakistan ends and Barrick suspends work · Brazil's President Lula "
    "recovers after skin and eyelid surgery in São Paulo · Isack Hadjar "
    "takes his first F1 pole at the Abu Dhabi finale · Rain floods "
    "twelve Gaza tent camps, soaking 4,000 displaced people"
)


def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    """Split `text` into lines that fit `width` under `font`."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centred(draw, text, font, y):
    draw.text(((PAGE_W - draw.textlength(text, font=font)) / 2, y), text, font=font, fill=INK)
    return y + font.size + 6


def double_rule(draw, y):
    draw.line([(28, y), (PAGE_W - 28, y)], fill=INK, width=3)
    draw.line([(28, y + 5), (PAGE_W - 28, y + 5)], fill=INK, width=1)
    return y + 14


def spot_tiles():
    """The nine illustrations from the grid sheet, trimmed and greyed."""
    sheet = Image.open(GRID_PATH).convert("L")
    gw, gh = sheet.size
    tiles = []
    for row in range(3):
        for col in range(3):
            cell = sheet.crop(
                (col * gw // 3, row * gh // 3, (col + 1) * gw // 3, (row + 1) * gh // 3)
            )
            mask = cell.point(lambda p: 255 if p < 242 else 0)
            box = mask.getbbox()
            if box:
                cell = cell.crop(box)
            tiles.append(cell.convert("RGB"))
    return tiles


def key_out_paper(tile):
    """Blend a tile's near-white pixels into the page colour."""
    px = tile.load()
    for yy in range(tile.size[1]):
        for xx in range(tile.size[0]):
            r, g, b = px[xx, yy]
            if r > 246 and g > 246 and b > 246:
                px[xx, yy] = PAPER
    return tile


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    # Masthead block.
    y = 16
    centred(draw, "THE WORLD IN ONE DAY", load_font(SERIF_BOLD, 57), y)
    y = double_rule(draw, y + 65)
    centred(draw, "SUNDAY 6 DECEMBER 2026", load_font(SERIF_BOLD, 21), y)
    y = double_rule(draw, y + 30)
    grid_top = y + 12

    margin, gutter = 28, 18
    footer_h = 58
    col_w = (PAGE_W - 2 * margin - 2 * gutter) // 3
    row_h = (PAGE_H - grid_top - footer_h - 10) // 3
    image_h = 118
    f_head = load_font(SERIF_BOLD, 16)
    f_body = load_font(SERIF, 12.5)

    tiles = spot_tiles()
    for idx, (headline, standfirst) in enumerate(STORIES):
        row, col = divmod(idx, 3)
        x = margin + col * (col_w + gutter)
        cell_y = grid_top + row * row_h

        tile = tiles[idx].copy()
        tile.thumbnail((col_w, image_h))
        tile = key_out_paper(tile)
        page.paste(tile, (x + (col_w - tile.size[0]) // 2, cell_y))

        ty = cell_y + image_h + 5
        for line in wrap(draw, headline, f_head, col_w):
            draw.text((x, ty), line, font=f_head, fill=INK)
            ty += 20
        ty += 1
        draw.line([(x, ty), (x + col_w, ty)], fill=INK, width=1)
        ty += 5
        for line in wrap(draw, standfirst, f_body, col_w):
            draw.text((x, ty), line, font=f_body, fill=INK)
            ty += 16

        if col < 2:
            sx = x + col_w + gutter // 2
            draw.line([(sx, cell_y + 2), (sx, cell_y + row_h - 10)], fill=INK, width=1)
        if row < 2:
            sy = grid_top + (row + 1) * row_h - 4
            draw.line([(margin, sy), (PAGE_W - margin, sy)], fill=INK, width=1)

    # Briefs strip along the foot.
    fy = grid_top + 3 * row_h + 2
    draw.line([(margin, fy), (PAGE_W - margin, fy)], fill=INK, width=3)
    fy += 8
    f_brief = load_font(SERIF, 12.5)
    for line in wrap(draw, BRIEF, f_brief, PAGE_W - 2 * margin):
        centred(draw, line, f_brief, fy)
        fy += 16

    page.save(OUT_PATH)
    print(OUT_PATH, page.size, os.path.getsize(OUT_PATH), "bytes")


if __name__ == "__main__":
    main()
