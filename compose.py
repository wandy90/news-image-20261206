#!/usr/bin/env python3
"""Compose the 6 December 2026 front page of "THE WORLD IN ONE DAY" — v2.

Builds entry.png (832x1024) beside this script from spot-grid-color.webp,
a 3x2 sheet of bright flat-colour spot illustrations drawn for the day's
stories:

    python3 compose.py

Layout (bright infographic edition, lightened pass): a pure-white,
airy page — a light masthead (navy title on white, pale-red story-count
box, thin coloured rules), a pale-gold date band with navy type, a stats
strip of big numbers drawn from the day's own stories, then panels in
barely-there pastel washes whose section colour is carried by kickers,
accents and art — a wide MH370 lead, Gaza and Iran panels with square
art, Ukraine / Gambia / AI mini panels in a side rail, an ALSO ON
SUNDAY block for the three text stories, and an IN BRIEF ticker.
Same verified story set and text as the first edition; only the look
changed, at the reader's request for a brighter, livelier, whiter page.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GRID_PATH = os.path.join(HERE, "spot-grid-color.webp")
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 832, 1024
WHITE = (255, 255, 255)
PALE_GOLD = (255, 248, 226)
PALE_RED = (253, 238, 240)
INK = (22, 26, 38)
GREY = (96, 104, 118)
LINE = (214, 219, 228)
NAVY = (10, 38, 78)
GOLD = (247, 178, 32)
RED = (216, 38, 54)
TEAL = (0, 143, 170)
ORANGE = (232, 110, 24)
BLUE = (28, 100, 200)
GREEN = (24, 148, 84)
PURPLE = (110, 62, 200)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# The verified story set — identical headlines and standfirsts to v1.
# key -> (kicker, accent colour, panel tint, headline, standfirst)
STORIES = {
    "gaza": (
        "MIDDLE EAST · GAZA CITY", RED, (254, 247, 248),
        "1. ISRAEL KILLS HAMAS ARMED-WING CHIEF",
        "Israel's military says it killed Nafez Sbeih, chief of Hamas's "
        "armed wing, in an overnight strike on Gaza City — the fifth man "
        "to lead the wing since the war began.",
    ),
    "schumer": (
        "POLITICS · WASHINGTON", BLUE, (247, 250, 254),
        "2. SCHUMER TO RETIRE IN 2028",
        "Chuck Schumer, the Senate's top Democrat, will not seek another "
        "term in 2028, closing a career in Congress that has lasted "
        "nearly half a century.",
    ),
    "mh370": (
        "SEARCH · INDIAN OCEAN", TEAL, (245, 252, 253),
        "3. SEARCH FOR MH370 RESUMES",
        "The deep-sea search for the wreckage of Malaysia Airlines flight "
        "MH370 resumed on Sunday, more than 12 years after the plane "
        "vanished; families will be told of any findings.",
    ),
    "ukraine": (
        "EUROPE · UKRAINE", BLUE, (246, 250, 255),
        "4. TWELVE DEAD IN UKRAINE STRIKES",
        "Russian attacks killed twelve people across Ukraine and "
        "targeted the Kaniv dam. CIA chief John Ratcliffe says Putin is "
        "unlikely to seek peace before spring.",
    ),
    "eisenkot": (
        "POLITICS · ISRAEL", PURPLE, (250, 248, 255),
        "5. EISENKOT FACES MIDNIGHT DEADLINE",
        "Gadi Eisenkot, Benjamin Netanyahu's chief rival, has until "
        "midnight to announce a new government in Israel, or see the "
        "mandate pass from his hands.",
    ),
    "iran": (
        "SOCIETY · IRAN", ORANGE, (255, 250, 244),
        "6. IRAN TO LICENCE WOMEN RIDERS",
        "Iran has begun licensing women to ride motorcycles, a "
        "long-delayed reform; police say the first licences will be "
        "issued on 22 December.",
    ),
    "baidoa": (
        "AFRICA · SOMALIA", GREEN, (246, 252, 248),
        "7. FIGHTING ERUPTS IN BAIDOA",
        "Heavy fighting broke out in Somalia's southern city of Baidoa "
        "on Sunday, with local media and the state news agency giving "
        "conflicting accounts of the battle.",
    ),
    "gambia": (
        "ELECTION · THE GAMBIA", GREEN, (246, 252, 248),
        "8. GAMBIA AWAITS ITS VERDICT",
        "Polls have closed in Gambia's presidential election as Adama "
        "Barrow seeks a third term; voters there cast marbles, and the "
        "count is awaited.",
    ),
    "ai": (
        "TECHNOLOGY · AI", PURPLE, (250, 248, 255),
        "9. AI FINDS FLAWS IN ENCRYPTION",
        "OpenAI and Anthropic say their unreleased AI models "
        "independently found vulnerabilities in the mathematical "
        "foundations of internet encryption, prompting a US warning.",
    ),
}

BRIEF = (
    "Eight hostages killed as the Reko Diq mine attack in Pakistan ends "
    "and Barrick suspends work · Brazil's President Lula recovers after "
    "skin and eyelid surgery in São Paulo · Isack Hadjar takes his first "
    "F1 pole at the Abu Dhabi finale · Rain floods twelve Gaza tent "
    "camps, soaking 4,000 displaced people"
)

# Big-number strip, counted honestly from the story set above:
# 9 headlines + 4 briefs = 13 stories; Israel, the US, Malaysia, Ukraine,
# Iran, Somalia, Gambia, Pakistan, Brazil and the UAE = 10 countries;
# Asia, North America, Europe, Africa, South America and Oceania = 6.
STATS = [
    ("13", "STORIES", RED),
    ("10", "COUNTRIES", TEAL),
    ("6", "CONTINENTS", GREEN),
    ("24", "HOURS · ONE DAY", PURPLE),
]

# Tile order on the colour sheet (3 cols x 2 rows).
TILES = {"mh370": 0, "iran": 1, "ukraine": 2, "gambia": 3, "gaza": 4, "ai": 5}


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


def tiles():
    """The six colour illustrations from the sheet, gutters trimmed."""
    sheet = Image.open(GRID_PATH).convert("RGB")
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
    """Centre-crop `img` to width/height `ratio`; focus shifts vertically."""
    w, h = img.size
    if w / h > ratio:
        nw = int(h * ratio)
        x0 = (w - nw) // 2
        return img.crop((x0, 0, x0 + nw, h))
    nh = int(w / ratio)
    y0 = int((h - nh) * focus)
    return img.crop((0, y0, w, y0 + nh))


def panel(draw, x, y, w, h, tint, accent):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=tint, outline=LINE, width=1)
    draw.rounded_rectangle([x, y, x + w, y + 7], radius=3, fill=accent)


def text_block(draw, x, y, w, story, f_kick, f_head, f_body, lh_head, lh_body):
    """Kicker, headline and standfirst stacked at (x, y); returns end y."""
    kicker, accent, _tint, headline, standfirst = story
    draw.text((x, y), kicker, font=f_kick, fill=accent)
    y += f_kick.size + 5
    for line in wrap(draw, headline, f_head, w):
        draw.text((x, y), line, font=f_head, fill=INK)
        y += lh_head
    y += 3
    for line in wrap(draw, standfirst, f_body, w):
        draw.text((x, y), line, font=f_body, fill=INK)
        y += lh_body
    return y


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), WHITE)
    draw = ImageDraw.Draw(page)
    art = tiles()
    mx = 24  # page margin

    # --- Light masthead: navy title on white, red tagline, pale-red
    #     story-count box, closed by a thin red rule. ---
    draw.text((mx, 10), "THE WORLD IN ONE DAY", font=load_font(SANS_BOLD, 38), fill=NAVY)
    draw.text((mx + 2, 57), "EVERY ITEM DATED · NEWS OF SUNDAY, IN ANY TIME ZONE",
              font=load_font(SANS_BOLD, 11), fill=RED)
    draw.rounded_rectangle([668, 9, 808, 77], radius=8, fill=PALE_RED, outline=RED, width=2)
    f_num = load_font(SANS_BOLD, 32)
    draw.text((738 - draw.textlength("13", font=f_num) / 2, 13), "13", font=f_num, fill=RED)
    f_lab = load_font(SANS_BOLD, 10)
    draw.text((738 - draw.textlength("DATED STORIES", font=f_lab) / 2, 53),
              "DATED STORIES", font=f_lab, fill=RED)
    draw.line([(0, 84), (PAGE_W, 84)], fill=RED, width=3)

    # --- Pale gold date band: navy type on a barely-there wash,
    #     closed by a thin gold rule. ---
    draw.rectangle([0, 86, PAGE_W, 128], fill=PALE_GOLD)
    draw.line([(0, 127), (PAGE_W, 127)], fill=GOLD, width=2)
    draw.text((mx, 94), "SUNDAY 6 DECEMBER 2026", font=load_font(SANS_BOLD, 25), fill=NAVY)
    f_one = load_font(SANS_BOLD, 12)
    draw.text((PAGE_W - mx - draw.textlength("ONE DAY · ONE PAGE", font=f_one), 100),
              "ONE DAY · ONE PAGE", font=f_one, fill=NAVY)

    # --- Stats strip. ---
    y = 136
    f_stat = load_font(SANS_BOLD, 28)
    f_statlab = load_font(SANS_BOLD, 10)
    cell_w = (PAGE_W - 2 * mx) // 4
    for i, (num, label, colour) in enumerate(STATS):
        x = mx + i * cell_w
        draw.text((x, y), num, font=f_stat, fill=colour)
        draw.text((x + 2, y + 36), label, font=f_statlab, fill=GREY)
        if i:
            draw.line([(x - 12, y + 4), (x - 12, y + 44)], fill=LINE, width=1)
    y = 198

    # --- IN BRIEF ticker. ---
    draw.line([(mx, y), (PAGE_W - mx, y)], fill=GOLD, width=3)
    f_tick = load_font(SANS, 10)
    brief_lines = wrap(draw, "IN BRIEF — " + BRIEF, f_tick, PAGE_W - 2 * mx)
    ty = y + 6
    for line in brief_lines:
        draw.text((mx, ty), line, font=f_tick, fill=INK)
        ty += 13
    y = ty + 6

    # --- Main zone: left column (lead + two side-by-side panels),
    #     right rail (three mini panels). ---
    left_w, rail_x, rail_w = 500, 540, 268
    f_kick = load_font(SANS_BOLD, 11)
    f_head_l = load_font(SANS_BOLD, 23)
    f_body_l = load_font(SANS, 13)
    f_head_m = load_font(SANS_BOLD, 18)
    f_body_m = load_font(SANS, 12)
    f_head_s = load_font(SANS_BOLD, 14)
    f_body_s = load_font(SANS, 10)

    # Lead: MH370, wide banner art.
    lead_y, lead_h = y, 224
    story = STORIES["mh370"]
    panel(draw, mx, lead_y, left_w, lead_h, story[2], story[1])
    img = crop_to(art["mh370"], 476 / 96, focus=0.2).resize((476, 96))
    page.paste(img, (mx + 12, lead_y + 12))
    text_block(draw, mx + 12, lead_y + 116, left_w - 24, story,
               f_kick, f_head_l, f_body_l, 27, 18)

    # Gaza panel: square art left, text right.
    gz_y, gz_h = lead_y + lead_h + 10, 194
    story = STORIES["gaza"]
    panel(draw, mx, gz_y, left_w, gz_h, story[2], story[1])
    img = crop_to(art["gaza"], 1.0, focus=0.45).resize((170, 170))
    page.paste(img, (mx + 12, gz_y + 12))
    text_block(draw, mx + 194, gz_y + 14, left_w - 206, story,
               f_kick, f_head_m, f_body_m, 22, 17)

    # Iran panel: square art left, text right.
    ir_y, ir_h = gz_y + gz_h + 10, 186
    story = STORIES["iran"]
    panel(draw, mx, ir_y, left_w, ir_h, story[2], story[1])
    img = crop_to(art["iran"], 1.0, focus=0.5).resize((162, 162))
    page.paste(img, (mx + 12, ir_y + 12))
    text_block(draw, mx + 186, ir_y + 14, left_w - 198, story,
               f_kick, f_head_m, f_body_m, 22, 17)

    # Rail minis: Ukraine, Gambia, AI — art on top, text below.
    rail = [("ukraine", 190, 0.52), ("gambia", 190, 0.5), ("ai", 230, 0.4)]
    ry = y
    for key, ph, focus in rail:
        story = STORIES[key]
        panel(draw, rail_x, ry, rail_w, ph, story[2], story[1])
        img = crop_to(art[key], 244 / 78, focus=focus).resize((244, 78))
        page.paste(img, (rail_x + 12, ry + 12))
        text_block(draw, rail_x + 12, ry + 96, rail_w - 24, story,
                   f_kick, f_head_s, f_body_s, 17, 13)
        ry += ph + 10
    main_bottom = max(ir_y + ir_h, ry - 10)

    # --- ALSO ON SUNDAY: the three text stories in columns. ---
    y = main_bottom + 12
    draw.line([(mx, y), (PAGE_W - mx, y)], fill=NAVY, width=3)
    y += 8
    draw.text((mx, y), "ALSO ON SUNDAY", font=load_font(SANS_BOLD, 13), fill=NAVY)
    y += 20
    col_w = (PAGE_W - 2 * mx - 2 * 16) // 3
    for i, key in enumerate(["schumer", "eisenkot", "baidoa"]):
        text_block(draw, mx + i * (col_w + 16), y, col_w, STORIES[key],
                   f_kick, load_font(SANS_BOLD, 12), load_font(SANS, 10), 14, 12)

    page.save(OUT_PATH)
    size = os.path.getsize(OUT_PATH)
    if size > 1_000_000:  # stay safely under the 1 MiB cap
        page.quantize(colors=256, method=Image.MEDIANCUT).save(OUT_PATH)
        size = os.path.getsize(OUT_PATH)
    print(OUT_PATH, page.size, size, "bytes")


if __name__ == "__main__":
    main()
