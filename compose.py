#!/usr/bin/env python3
"""Compose the 6 December 2026 front page of "THE WORLD IN ONE DAY" — v3.

Builds entry.png (832x1024) beside this script from spot-grid-color.webp,
a 3x2 sheet of bright flat-colour spot illustrations drawn for the day's
stories:

    python3 compose.py

Layout (bright infographic edition): a pure-white, airy page — masthead
with a solid-red story-count box, a saturated gold date band, a stats
strip of big saturated numbers drawn from the day's own stories, then
panels with near-white interiors whose section colour is carried at FULL
strength by kickers, accent bars, borders and art — a wide MH370 lead,
Gaza and Iran panels with square art, Ukraine / Gambia / AI mini panels
in a side rail, an ALSO ON SUNDAY block for the three text stories, and
an IN BRIEF ticker. Same verified story set and text as the first
edition; only the look changed.

Colour grade (v3, at the reader's request): bright AND punchy — the
white base stays, but every coloured element is fully saturated and
high-contrast (deep navy, strong red, rich gold, pure-black text), the
spot art is saturation/contrast-boosted, and the page is rendered at 2x
internal resolution and downscaled with LANCZOS for crisp edges.
"""

import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GRID_PATH = os.path.join(HERE, "spot-grid-color.webp")
OUT_PATH = os.path.join(HERE, "entry.png")

# Supersampling factor: all geometry below is in logical (1x) units via
# the X() helper and load_font(); the canvas is 2x and the finished page
# is downscaled to 832x1024 with LANCZOS for sharper text and edges.
S = 2
PAGE_W, PAGE_H = 832 * S, 1024 * S
OUT_W, OUT_H = 832, 1024

WHITE = (255, 255, 255)
INK = (0, 0, 0)                # pure black body text
GREY = (38, 42, 52)            # dark label grey, high contrast on white
LINE = (176, 184, 198)
NAVY = (6, 30, 66)             # deep saturated navy
NAVY_BAND = (8, 34, 74)
GOLD = (255, 186, 0)           # rich saturated gold
GOLD_DARK = (214, 138, 0)
RED = (204, 16, 44)            # strong saturated red
TEAL = (0, 130, 160)
ORANGE = (226, 92, 10)
BLUE = (16, 84, 190)
GREEN = (0, 138, 70)
PURPLE = (102, 44, 196)


def X(v):
    """Logical unit -> canvas pixels."""
    return int(round(v * S))


SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# The verified story set — identical headlines and standfirsts to v1.
# key -> (kicker, accent colour, panel tint, headline, standfirst)
STORIES = {
    "gaza": (
        "MIDDLE EAST · GAZA CITY", RED, (255, 251, 251),
        "1. ISRAEL KILLS HAMAS ARMED-WING CHIEF",
        "Israel's military says it killed Nafez Sbeih, chief of Hamas's "
        "armed wing, in an overnight strike on Gaza City — the fifth man "
        "to lead the wing since the war began.",
    ),
    "schumer": (
        "POLITICS · WASHINGTON", BLUE, (250, 252, 255),
        "2. SCHUMER TO RETIRE IN 2028",
        "Chuck Schumer, the Senate's top Democrat, will not seek another "
        "term in 2028, closing a career in Congress that has lasted "
        "nearly half a century.",
    ),
    "mh370": (
        "SEARCH · INDIAN OCEAN", TEAL, (248, 253, 254),
        "3. SEARCH FOR MH370 RESUMES",
        "The deep-sea search for the wreckage of Malaysia Airlines flight "
        "MH370 resumed on Sunday, more than 12 years after the plane "
        "vanished; families will be told of any findings.",
    ),
    "ukraine": (
        "EUROPE · UKRAINE", BLUE, (249, 252, 255),
        "4. TWELVE DEAD IN UKRAINE STRIKES",
        "Russian attacks killed twelve people across Ukraine and "
        "targeted the Kaniv dam. CIA chief John Ratcliffe says Putin is "
        "unlikely to seek peace before spring.",
    ),
    "eisenkot": (
        "POLITICS · ISRAEL", PURPLE, (252, 250, 255),
        "5. EISENKOT FACES MIDNIGHT DEADLINE",
        "Gadi Eisenkot, Benjamin Netanyahu's chief rival, has until "
        "midnight to announce a new government in Israel, or see the "
        "mandate pass from his hands.",
    ),
    "iran": (
        "SOCIETY · IRAN", ORANGE, (255, 252, 248),
        "6. IRAN TO LICENCE WOMEN RIDERS",
        "Iran has begun licensing women to ride motorcycles, a "
        "long-delayed reform; police say the first licences will be "
        "issued on 22 December.",
    ),
    "baidoa": (
        "AFRICA · SOMALIA", GREEN, (249, 253, 250),
        "7. FIGHTING ERUPTS IN BAIDOA",
        "Heavy fighting broke out in Somalia's southern city of Baidoa "
        "on Sunday, with local media and the state news agency giving "
        "conflicting accounts of the battle.",
    ),
    "gambia": (
        "ELECTION · THE GAMBIA", GREEN, (249, 253, 250),
        "8. GAMBIA AWAITS ITS VERDICT",
        "Polls have closed in Gambia's presidential election as Adama "
        "Barrow seeks a third term; voters there cast marbles, and the "
        "count is awaited.",
    ),
    "ai": (
        "TECHNOLOGY · AI", PURPLE, (252, 250, 255),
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
    return ImageFont.truetype(path, X(size))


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


def boost_art(img):
    """Push the flat-colour spot art to full vivid strength."""
    img = ImageEnhance.Color(img).enhance(1.45)      # saturation
    img = ImageEnhance.Contrast(img).enhance(1.15)   # contrast
    img = ImageEnhance.Sharpness(img).enhance(1.4)   # crisp edges
    return img


def tiles():
    """The six colour illustrations from the sheet, gutters trimmed,
    saturation- and contrast-boosted."""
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
    # Near-white interior; the section colour at full strength in the
    # border and the bold top bar.
    draw.rounded_rectangle([x, y, x + w, y + h], radius=X(10), fill=tint,
                           outline=accent, width=X(2))
    draw.rounded_rectangle([x, y, x + w, y + X(9)], radius=X(3), fill=accent)


def text_block(draw, x, y, w, story, f_kick, f_head, f_body, lh_head, lh_body):
    """Kicker, headline and standfirst stacked at (x, y); returns end y."""
    kicker, accent, _tint, headline, standfirst = story
    draw.text((x, y), kicker, font=f_kick, fill=accent)
    y += f_kick.size + X(5)
    for line in wrap(draw, headline, f_head, w):
        draw.text((x, y), line, font=f_head, fill=INK)
        y += lh_head
    y += X(3)
    for line in wrap(draw, standfirst, f_body, w):
        draw.text((x, y), line, font=f_body, fill=INK)
        y += lh_body
    return y


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), WHITE)
    draw = ImageDraw.Draw(page)
    art = tiles()
    mx = X(24)  # page margin

    # --- Masthead: deep navy title on white, strong red tagline, and a
    #     SOLID saturated red story-count box with white type (like the
    #     reference), closed by a strong red rule. ---
    draw.text((mx, X(10)), "THE WORLD IN ONE DAY", font=load_font(SANS_BOLD, 38), fill=NAVY)
    draw.text((mx + X(2), X(57)), "EVERY ITEM DATED · NEWS OF SUNDAY, IN ANY TIME ZONE",
              font=load_font(SANS_BOLD, 11), fill=RED)
    draw.rounded_rectangle([X(668), X(9), X(808), X(77)], radius=X(8), fill=RED)
    f_num = load_font(SANS_BOLD, 32)
    draw.text((X(738) - draw.textlength("13", font=f_num) / 2, X(13)), "13",
              font=f_num, fill=WHITE)
    f_lab = load_font(SANS_BOLD, 10)
    draw.text((X(738) - draw.textlength("DATED STORIES", font=f_lab) / 2, X(53)),
              "DATED STORIES", font=f_lab, fill=WHITE)
    draw.line([(0, X(84)), (PAGE_W, X(84))], fill=RED, width=X(3))

    # --- Saturated gold date band: deep navy type on rich gold. ---
    draw.rectangle([0, X(86), PAGE_W, X(128)], fill=GOLD)
    draw.line([(0, X(127)), (PAGE_W, X(127))], fill=GOLD_DARK, width=X(2))
    draw.text((mx, X(94)), "SUNDAY 6 DECEMBER 2026", font=load_font(SANS_BOLD, 25), fill=NAVY)
    f_one = load_font(SANS_BOLD, 12)
    draw.text((PAGE_W - mx - draw.textlength("ONE DAY · ONE PAGE", font=f_one), X(100)),
              "ONE DAY · ONE PAGE", font=f_one, fill=NAVY)

    # --- Stats strip: big numbers in full-strength colour. ---
    y = X(136)
    f_stat = load_font(SANS_BOLD, 28)
    f_statlab = load_font(SANS_BOLD, 10)
    cell_w = (PAGE_W - 2 * mx) // 4
    for i, (num, label, colour) in enumerate(STATS):
        x = mx + i * cell_w
        draw.text((x, y), num, font=f_stat, fill=colour)
        draw.text((x + X(2), y + X(36)), label, font=f_statlab, fill=GREY)
        if i:
            draw.line([(x - X(12), y + X(4)), (x - X(12), y + X(44))], fill=LINE, width=X(1))
    y = X(198)

    # --- IN BRIEF ticker. ---
    draw.line([(mx, y), (PAGE_W - mx, y)], fill=GOLD_DARK, width=X(3))
    f_tick = load_font(SANS, 10)
    brief_lines = wrap(draw, "IN BRIEF — " + BRIEF, f_tick, PAGE_W - 2 * mx)
    ty = y + X(6)
    for line in brief_lines:
        draw.text((mx, ty), line, font=f_tick, fill=INK)
        ty += X(13)
    y = ty + X(6)

    # --- Main zone: left column (lead + two side-by-side panels),
    #     right rail (three mini panels). ---
    left_w, rail_x, rail_w = X(500), X(540), X(268)
    f_kick = load_font(SANS_BOLD, 11)
    f_head_l = load_font(SANS_BOLD, 23)
    f_body_l = load_font(SANS, 13)
    f_head_m = load_font(SANS_BOLD, 18)
    f_body_m = load_font(SANS, 12)
    f_head_s = load_font(SANS_BOLD, 14)
    f_body_s = load_font(SANS, 10)

    # Lead: MH370, wide banner art.
    lead_y, lead_h = y, X(224)
    story = STORIES["mh370"]
    panel(draw, mx, lead_y, left_w, lead_h, story[2], story[1])
    img = crop_to(art["mh370"], 476 / 96, focus=0.2).resize((X(476), X(96)), Image.LANCZOS)
    page.paste(img, (mx + X(12), lead_y + X(12)))
    text_block(draw, mx + X(12), lead_y + X(116), left_w - X(24), story,
               f_kick, f_head_l, f_body_l, X(27), X(18))

    # Gaza panel: square art left, text right.
    gz_y, gz_h = lead_y + lead_h + X(10), X(194)
    story = STORIES["gaza"]
    panel(draw, mx, gz_y, left_w, gz_h, story[2], story[1])
    img = crop_to(art["gaza"], 1.0, focus=0.45).resize((X(170), X(170)), Image.LANCZOS)
    page.paste(img, (mx + X(12), gz_y + X(12)))
    text_block(draw, mx + X(194), gz_y + X(14), left_w - X(206), story,
               f_kick, f_head_m, f_body_m, X(22), X(17))

    # Iran panel: square art left, text right.
    ir_y, ir_h = gz_y + gz_h + X(10), X(186)
    story = STORIES["iran"]
    panel(draw, mx, ir_y, left_w, ir_h, story[2], story[1])
    img = crop_to(art["iran"], 1.0, focus=0.5).resize((X(162), X(162)), Image.LANCZOS)
    page.paste(img, (mx + X(12), ir_y + X(12)))
    text_block(draw, mx + X(186), ir_y + X(14), left_w - X(198), story,
               f_kick, f_head_m, f_body_m, X(22), X(17))

    # Rail minis: Ukraine, Gambia, AI — art on top, text below.
    rail = [("ukraine", 190, 0.52), ("gambia", 190, 0.5), ("ai", 230, 0.4)]
    ry = y
    for key, ph, focus in rail:
        ph = X(ph)
        story = STORIES[key]
        panel(draw, rail_x, ry, rail_w, ph, story[2], story[1])
        img = crop_to(art[key], 244 / 78, focus=focus).resize((X(244), X(78)), Image.LANCZOS)
        page.paste(img, (rail_x + X(12), ry + X(12)))
        text_block(draw, rail_x + X(12), ry + X(96), rail_w - X(24), story,
                   f_kick, f_head_s, f_body_s, X(17), X(13))
        ry += ph + X(10)
    main_bottom = max(ir_y + ir_h, ry - X(10))

    # --- ALSO ON SUNDAY: the three text stories in columns. ---
    y = main_bottom + X(12)
    draw.line([(mx, y), (PAGE_W - mx, y)], fill=NAVY, width=X(3))
    y += X(8)
    draw.text((mx, y), "ALSO ON SUNDAY", font=load_font(SANS_BOLD, 13), fill=NAVY)
    y += X(20)
    col_w = (PAGE_W - 2 * mx - 2 * X(16)) // 3
    for i, key in enumerate(["schumer", "eisenkot", "baidoa"]):
        text_block(draw, mx + i * (col_w + X(16)), y, col_w, STORIES[key],
                   f_kick, load_font(SANS_BOLD, 12), load_font(SANS, 10), X(14), X(12))

    # --- Downscale the 2x render to final size for crisp edges. ---
    page = page.resize((OUT_W, OUT_H), Image.LANCZOS)
    page = page.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))

    page.save(OUT_PATH)
    size = os.path.getsize(OUT_PATH)
    if size > 1_000_000:  # stay safely under the 1 MiB cap
        page.quantize(colors=256, method=Image.MEDIANCUT).save(OUT_PATH)
        size = os.path.getsize(OUT_PATH)
    print(OUT_PATH, page.size, size, "bytes")


if __name__ == "__main__":
    main()
