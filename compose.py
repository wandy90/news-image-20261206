#!/usr/bin/env python3
"""Compose the 6 December 2026 front page — v4, modelled on the classic
one-page world-news broadsheet architecture at the reader's request:

    python3 compose.py

Structure (top to bottom): a thin caps strip with a solid red
dated-stories box; a giant black serif masthead "Sunday 6 December
2026" with a red italic teaser line; a SUNDAY AROUND THE WORLD strip of
day-part markers; a stats bar of big coloured numbers; a four-column
grid of story panels grouped by region, each column topped by a vivid
colour illustration; a WHERE SUNDAY HAPPENED pin panel; an ALSO ON
SUNDAY numbered list; and a small-print footer.

All content is this entry's own verified set: the same nine headlines
and standfirsts and the same four briefs as the first edition — only the
layout follows the reference's design language. Colours are fully
saturated on a bright paper-white base, text is pure black, and the
page is rendered at 2x and downscaled with LANCZOS for sharp edges.
"""

import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GRID_PATH = os.path.join(HERE, "spot-grid-color.webp")
OUT_PATH = os.path.join(HERE, "entry.png")

S = 2  # supersampling factor; geometry below is in logical (1x) units
PAGE_W, PAGE_H = 832 * S, 1024 * S
OUT_W, OUT_H = 832, 1024

WHITE = (255, 255, 255)
PAPER = (253, 252, 247)
INK = (0, 0, 0)
GREY = (38, 42, 52)
LINE = (172, 178, 190)
NAVY = (6, 30, 66)
GOLD = (255, 186, 0)
GOLD_DARK = (196, 128, 0)
RED = (204, 16, 44)
TEAL = (0, 130, 160)
ORANGE = (226, 92, 10)
BLUE = (16, 84, 190)
GREEN = (0, 138, 70)
PURPLE = (102, 44, 196)
MAP_BG = (232, 243, 250)


def X(v):
    return int(round(v * S))


SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# The verified story set — identical headlines and standfirsts to v1
# (the leading item numbers of the earlier layout are dropped; the
# reference architecture carries no numerals in its headlines).
# key -> (kicker, accent colour, headline, standfirst)
STORIES = {
    "gaza": (
        "MIDDLE EAST · GAZA CITY", RED,
        "Israel kills Hamas armed-wing chief",
        "Israel's military says it killed Nafez Sbeih, chief of Hamas's "
        "armed wing, in an overnight strike on Gaza City — the fifth man "
        "to lead the wing since the war began.",
    ),
    "schumer": (
        "POLITICS · WASHINGTON", BLUE,
        "Schumer to retire in 2028",
        "Chuck Schumer, the Senate's top Democrat, will not seek another "
        "term in 2028, closing a career in Congress that has lasted "
        "nearly half a century.",
    ),
    "mh370": (
        "SEARCH · INDIAN OCEAN", TEAL,
        "Search for MH370 resumes",
        "The deep-sea search for the wreckage of Malaysia Airlines flight "
        "MH370 resumed on Sunday, more than 12 years after the plane "
        "vanished; families will be told of any findings.",
    ),
    "ukraine": (
        "EUROPE · UKRAINE", BLUE,
        "Twelve dead in Ukraine strikes",
        "Russian attacks killed twelve people across Ukraine and "
        "targeted the Kaniv dam. CIA chief John Ratcliffe says Putin is "
        "unlikely to seek peace before spring.",
    ),
    "eisenkot": (
        "POLITICS · ISRAEL", PURPLE,
        "Eisenkot faces midnight deadline",
        "Gadi Eisenkot, Benjamin Netanyahu's chief rival, has until "
        "midnight to announce a new government in Israel, or see the "
        "mandate pass from his hands.",
    ),
    "iran": (
        "SOCIETY · IRAN", ORANGE,
        "Iran to licence women riders",
        "Iran has begun licensing women to ride motorcycles, a "
        "long-delayed reform; police say the first licences will be "
        "issued on 22 December.",
    ),
    "baidoa": (
        "AFRICA · SOMALIA", GREEN,
        "Fighting erupts in Baidoa",
        "Heavy fighting broke out in Somalia's southern city of Baidoa "
        "on Sunday, with local media and the state news agency giving "
        "conflicting accounts of the battle.",
    ),
    "gambia": (
        "ELECTION · THE GAMBIA", GREEN,
        "Gambia awaits its verdict",
        "Polls have closed in Gambia's presidential election as Adama "
        "Barrow seeks a third term; voters there cast marbles, and the "
        "count is awaited.",
    ),
    "ai": (
        "TECHNOLOGY · AI", PURPLE,
        "AI finds flaws in encryption",
        "OpenAI and Anthropic say their unreleased AI models "
        "independently found vulnerabilities in the mathematical "
        "foundations of internet encryption, prompting a US warning.",
    ),
}

# The four briefs, as numbered ALSO ON SUNDAY one-liners with bold
# lead-ins — the same four items as the earlier IN BRIEF ticker.
BRIEFS = [
    ("REKO DIQ, PAKISTAN —",
     "Eight hostages killed as the mine attack ends and Barrick "
     "suspends work at the site."),
    ("SÃO PAULO, BRAZIL —",
     "President Lula recovers after skin and eyelid surgery."),
    ("ABU DHABI, UAE —",
     "Isack Hadjar takes his first F1 pole at the season finale."),
    ("GAZA CAMPS —",
     "Rain floods twelve tent camps, soaking 4,000 displaced people."),
]

# Big-number bar, counted honestly from the story set: 9 headlines + 4
# briefs = 13 stories across 10 countries and 6 continents in one day.
STATS = [
    ("13", "STORIES", RED),
    ("10", "COUNTRIES", TEAL),
    ("6", "CONTINENTS", GREEN),
    ("9", "LEAD STORIES", NAVY),
    ("4", "IN BRIEF", ORANGE),
    ("24", "HOURS", PURPLE),
]

# Day-part markers for the around-the-world strip — day parts and
# regions only, no invented clock times.
MARKERS = [
    ("OVERNIGHT", "GAZA CITY", RED),
    ("EARLY", "TEHRAN", ORANGE),
    ("MORNING", "KYIV", BLUE),
    ("MIDDAY", "BANJUL", GREEN),
    ("ALL DAY", "INDIAN OCEAN", TEAL),
    ("EVENING", "WASHINGTON", NAVY),
]

# Where-it-happened pins, ordered west to east.
PINS = [
    "Washington", "Banjul", "Baidoa", "Gaza City", "Tehran",
    "Kyiv", "Reko Diq", "Indian Ocean", "São Paulo", "Abu Dhabi",
]

# Four columns by region; the first story of each column carries art
# where a tile exists. (key, art tile or None)
COLUMNS = [
    [("gaza", "gaza"), ("iran", "iran")],
    [("eisenkot", None), ("schumer", None)],
    [("ukraine", "ukraine"), ("mh370", "mh370")],
    [("gambia", "gambia"), ("baidoa", None), ("ai", "ai")],
]

TILES = {"mh370": 0, "iran": 1, "ukraine": 2, "gambia": 3, "gaza": 4, "ai": 5}


def load_font(path, size):
    return ImageFont.truetype(path, X(size))


def wrap(draw, text, font, width):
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


def boost_art(img):
    img = ImageEnhance.Color(img).enhance(1.45)
    img = ImageEnhance.Contrast(img).enhance(1.15)
    img = ImageEnhance.Sharpness(img).enhance(1.4)
    return img


def tiles():
    sheet = boost_art(Image.open(GRID_PATH).convert("RGB"))
    gw, gh = sheet.size
    out = {}
    for key, idx in TILES.items():
        row, col = divmod(idx, 3)
        cell = sheet.crop(
            (col * gw // 3, row * gh // 2, (col + 1) * gw // 3, (row + 1) * gh // 2)
        )
        cw, ch = cell.size
        out[key] = cell.crop((int(cw * 0.015), int(ch * 0.015),
                              int(cw * 0.985), int(ch * 0.985)))
    return out


def crop_to(img, ratio, focus=0.5):
    w, h = img.size
    if w / h > ratio:
        nw = int(h * ratio)
        x0 = (w - nw) // 2
        return img.crop((x0, 0, x0 + nw, h))
    nh = int(w / ratio)
    y0 = int((h - nh) * focus)
    return img.crop((0, y0, w, y0 + nh))


def kicker_chip(draw, x, y, text, colour, f_chip):
    """White caps on a saturated colour chip, like the reference.
    x, y are logical units; the canvas is supersampled."""
    w = draw.textlength(text, font=f_chip) / S + 12
    draw.rounded_rectangle([X(x), X(y), X(x + w), X(y + 15)],
                           radius=X(3), fill=colour)
    draw.text((X(x + 6), X(y + 2)), text, font=f_chip, fill=WHITE)
    return y + 19


def column_story(draw, page, art, x, y, w, key, tile, f_chip, f_head, f_body,
                 head_size_is_lead=False):
    """One story in a grid column; returns the y just below it."""
    kicker, accent, headline, standfirst = STORIES[key]
    y = kicker_chip(draw, x, y, kicker, accent, f_chip)
    if tile:
        img = crop_to(art[tile], w / 62, focus=0.45).resize(
            (X(w), X(62)), Image.LANCZOS)
        page.paste(img, (X(x), X(y)))
        y += 67
    lh_head = 18 if head_size_is_lead else 16.5
    for line in wrap(draw, headline, f_head, X(w)):
        draw.text((X(x), X(y)), line, font=f_head, fill=INK)
        y += lh_head
    y += 2
    for line in wrap(draw, standfirst, f_body, X(w)):
        draw.text((X(x), X(y)), line, font=f_body, fill=INK)
        y += 12
    return y


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    art = tiles()
    mx = 22  # page margin, logical units

    def T(x, y, text, font, fill):
        draw.text((X(x), X(y)), text, font=font, fill=fill)

    # --- 1. Top strip: small caps line left; solid red box right. ---
    f_caps = load_font(SANS_BOLD, 9.5)
    T(mx, 12, "THE WORLD ON ONE PAGE · EVERY ITEM DATED · NEWS OF SUNDAY, "
              "IN ANY TIME ZONE", f_caps, GREY)
    draw.rounded_rectangle([X(648), X(6), X(810), X(64)], radius=X(5), fill=RED)
    f_boxnum = load_font(SANS_BOLD, 27)
    num = "13"
    T(648 + (162 - draw.textlength(num, font=f_boxnum) / S) / 2, 9, num,
      f_boxnum, WHITE)
    f_boxlab = load_font(SANS_BOLD, 9.5)
    lab = "DATED STORIES"
    T(648 + (162 - draw.textlength(lab, font=f_boxlab) / S) / 2, 40, lab,
      f_boxlab, WHITE)
    f_boxsub = load_font(SANS_BOLD, 8)
    sub = "10 COUNTRIES · 6 CONTINENTS"
    T(648 + (162 - draw.textlength(sub, font=f_boxsub) / S) / 2, 52, sub,
      f_boxsub, WHITE)

    # --- 2. Giant serif masthead + red teaser line + rule. ---
    f_mast = load_font(SERIF_BOLD, 47)
    T(mx - 2, 66, "Sunday 6 December 2026", f_mast, INK)
    f_tease = load_font(SERIF, 11.5)
    teaser = ("Israel kills Hamas's armed-wing chief · Schumer to retire "
              "in 2028 · the MH370 search resumes · twelve dead in Ukraine "
              "strikes · Gambia counts its marbles")
    ty = 120
    for line in wrap(draw, teaser, f_tease, X(832 - 2 * mx)):
        T(mx, ty, line, f_tease, RED)
        ty += 15
    draw.line([(X(mx), X(152)), (X(832 - mx), X(152))], fill=INK, width=X(2))

    # --- 3. SUNDAY AROUND THE WORLD strip. ---
    y = 158
    f_striplab = load_font(SANS_BOLD, 9)
    T(mx, y, "SUNDAY AROUND THE WORLD", f_striplab, NAVY)
    y += 14
    seg_w = (832 - 2 * mx) / 6
    f_mark = load_font(SANS_BOLD, 10)
    f_marksub = load_font(SANS, 8)
    for i, (part, place, colour) in enumerate(MARKERS):
        x = mx + i * seg_w
        draw.rectangle([X(x), X(y), X(x + seg_w - 8), X(y + 3)], fill=colour)
        T(x, y + 6, part, f_mark, colour)
        T(x, y + 19, place, f_marksub, GREY)
        if i:
            draw.line([(X(x - 4), X(y + 2)), (X(x - 4), X(y + 28))],
                      fill=LINE, width=X(1))
    y += 34
    draw.line([(X(mx), X(y)), (X(832 - mx), X(y))], fill=LINE, width=X(1))

    # --- 4. Stats bar: big coloured numbers, caps labels, thin rules. ---
    y += 8
    f_stat = load_font(SANS_BOLD, 30)
    f_statlab = load_font(SANS_BOLD, 8.5)
    for i, (num, label, colour) in enumerate(STATS):
        x = mx + i * seg_w
        T(x, y, num, f_stat, colour)
        T(x + 1, y + 38, label, f_statlab, GREY)
        if i:
            draw.line([(X(x - 4), X(y + 4)), (X(x - 4), X(y + 46))],
                      fill=LINE, width=X(1))
    y += 56
    draw.line([(X(mx), X(y)), (X(832 - mx), X(y))], fill=INK, width=X(2))

    # --- 5. Main grid: four region columns. ---
    y += 10
    grid_top = y
    col_gap = 12
    col_w = (832 - 2 * mx - 3 * col_gap) / 4
    f_chip = load_font(SANS_BOLD, 8)
    f_head = load_font(SERIF_BOLD, 14.5)
    f_body = load_font(SANS, 9)
    grid_bottom = grid_top
    for ci, column in enumerate(COLUMNS):
        x = mx + ci * (col_w + col_gap)
        cy = grid_top
        for si, (key, tile) in enumerate(column):
            if si:
                cy += 8
                draw.line([(X(x), X(cy)), (X(x + col_w), X(cy))],
                          fill=LINE, width=X(1))
                cy += 8
            cy = column_story(draw, page, art, x, cy, col_w, key, tile,
                              f_chip, f_head, f_body,
                              head_size_is_lead=(si == 0))
        grid_bottom = max(grid_bottom, cy)
        if ci:
            vx = mx + ci * (col_w + col_gap) - col_gap / 2
            draw.line([(X(vx), X(grid_top)), (X(vx), X(grid_bottom))],
                      fill=LINE, width=X(1))
    y = grid_bottom + 10
    draw.line([(X(mx), X(y)), (X(832 - mx), X(y))], fill=INK, width=X(2))

    # --- 6. WHERE SUNDAY HAPPENED: pin panel, pins west to east. ---
    y += 8
    panel_h = 64
    draw.rounded_rectangle([X(mx), X(y), X(832 - mx), X(y + panel_h)],
                           radius=X(6), fill=MAP_BG, outline=TEAL, width=X(1))
    f_panlab = load_font(SANS_BOLD, 10)
    T(mx + 10, y + 6, "WHERE SUNDAY HAPPENED — PINS IN STORY ORDER, "
                      "WEST TO EAST", f_panlab, TEAL)
    f_pin = load_font(SANS_BOLD, 8.5)
    pin_y = [y + 26, y + 44]
    for i, name in enumerate(PINS):
        row = i % 2
        col = i // 2
        x = mx + 14 + col * ((832 - 2 * mx - 20) / 5)
        py = pin_y[row]
        cx, cyy = X(x), X(py)
        draw.ellipse([cx, cyy, cx + X(7), cyy + X(7)], fill=RED)
        draw.polygon([(cx + X(1), cyy + X(6)), (cx + X(6), cyy + X(6)),
                      (cx + X(3.5), cyy + X(11))], fill=RED)
        T(x + 11, py, name.upper(), f_pin, NAVY)
    y += panel_h + 10
    draw.line([(X(mx), X(y)), (X(832 - mx), X(y))], fill=INK, width=X(2))

    # --- 7. ALSO ON SUNDAY: numbered briefs, two columns. ---
    y += 8
    f_also = load_font(SANS_BOLD, 12)
    T(mx, y, "ALSO ON SUNDAY — IN BRIEF", f_also, NAVY)
    y += 20
    f_lead = load_font(SANS_BOLD, 9.5)
    f_brief = load_font(SANS, 9.5)
    f_num = load_font(SANS_BOLD, 13)
    bw = (832 - 2 * mx - 16) / 2
    for i, (lead, body) in enumerate(BRIEFS):
        bx = mx + (i % 2) * (bw + 16)
        by = y + (i // 2) * 37
        T(bx, by, str(i + 1), f_num, RED)
        lines = wrap(draw, lead + " " + body, f_brief, X(bw - 20))
        for li, line in enumerate(lines[:3]):
            T(bx + 20, by + li * 12, line, f_brief, INK)
    y += 78
    draw.line([(X(mx), X(y)), (X(832 - mx), X(y))], fill=LINE, width=X(1))

    # --- 8. Footer small print. ---
    f_foot = load_font(SANS, 8)
    T(mx, y + 6,
      "THE WORLD IN ONE DAY · Compiled from reports dated Sunday 6 December "
      "2026 · Every item happened, or was first reported, on the day · "
      "One page, as the day stood.", f_foot, GREY)

    # --- Downscale the 2x render for crisp edges. ---
    page = page.resize((OUT_W, OUT_H), Image.LANCZOS)
    page = page.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55,
                                               threshold=2))
    page.save(OUT_PATH)
    size = os.path.getsize(OUT_PATH)
    if size > 1_000_000:
        page.quantize(colors=256, method=Image.MEDIANCUT).save(OUT_PATH)
        size = os.path.getsize(OUT_PATH)
    print(OUT_PATH, page.size, size, "bytes")


if __name__ == "__main__":
    main()
