#!/usr/bin/env python3
"""Compose the 26 November 2026 one-page news poster (1024x1024).

Reads the six-panel illustration panels.png, slices it into a 2x3 grid,
and lays out six illustrated lead cards plus thirty short items.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (22, 35, 63)
GOLD = (217, 164, 65)
PAPER = (247, 243, 234)
INK = (26, 26, 26)
GREY = (88, 88, 88)
RED = (178, 34, 34)
CARD = (255, 255, 255)
BORDER = (214, 208, 194)
WHITE = (255, 255, 255)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"

MARGIN = 24
GUTTER = 16
COL_W = (W - 2 * MARGIN - 2 * GUTTER) // 3


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, start_size, max_w, max_lines, name):
    size = start_size
    while size > 10:
        fnt = font(name, size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = font(name, size)
    return fnt, wrap(draw, text, fnt, max_w)[:max_lines]


def slice_panels(path):
    img = Image.open(path).convert("RGB")
    mask = img.convert("L").point(lambda p: 0 if p > 245 else 255)
    x0, y0, x1, y1 = mask.getbbox()
    cw, ch = (x1 - x0) // 3, (y1 - y0) // 2
    inset = max(4, cw // 40)
    cells = []
    for r in range(2):
        for c in range(3):
            box = (
                x0 + c * cw + inset,
                y0 + r * ch + inset,
                x0 + (c + 1) * cw - inset,
                y0 + (r + 1) * ch - inset,
            )
            cells.append(img.crop(box))
    return cells


def crop_ratio(cell, tw, th, bias):
    sw, sh = cell.size
    target = tw / th
    if sw / sh > target:
        nw = int(sh * target)
        x0 = int((sw - nw) * bias)
        box = (x0, 0, x0 + nw, sh)
    else:
        nh = int(sw / target)
        y0 = int((sh - nh) * bias)
        box = (0, y0, sw, y0 + nh)
    return cell.crop(box).resize((tw, th), Image.LANCZOS)


# (kicker, title, description, vertical crop bias)
MAINS = [
    (
        "MIDDLE EAST",
        "Projectile hits Jazan refinery, killing one worker",
        "A Houthi-blamed strike halts the Jazan refinery; the coalition hits a launch site in Yemen.",
        0.35,
    ),
    (
        "EUROPE",
        "De Cos chosen as next ECB president",
        "Eurozone leaders pick Spain's former central bank chief; two more board seats are filled.",
        0.45,
    ),
    (
        "GAZA",
        "Israel threatens to displace one million in Gaza",
        "Katz warns one million face forced displacement unless Hamas disarms; overnight strikes kill eight.",
        0.5,
    ),
    (
        "EGYPT",
        "Fuel tanker crash kills 31 on Cairo highway",
        "A tanker overturns and burns on Giza's Ring Road; 31 dead and 21 hurt.",
        0.55,
    ),
    (
        "USA",
        "Storm pushes Macy's Thanksgiving Day Parade to Saturday",
        "The 100th parade is postponed for the first time in a century as a storm hits the East Coast.",
        0.35,
    ),
    (
        "UKRAINE",
        "Russian missile and drone strikes kill at least three",
        "113 drones and ballistic missiles hit Kharkiv and Kyiv; Ukraine strikes a Russian airbase.",
        0.5,
    ),
]

# (category, title) — thirty more stories, three columns of ten
SHORTS = [
    ("AFRICA", "Guinea-Bissau military delays elections to 2028"),
    ("EUROPE", "NATO deploys AWACS radar to monitor Polish airspace"),
    ("IRAQ", "Kurdish protests erupt as Iraq takes control of oil and borders"),
    ("GAZA", "Qatari and Egyptian leaders discuss Gaza ceasefire in Cairo"),
    ("FRANCE", "Depardieu to face trial for alleged 2018 rape of actress Arnould"),
    ("KUWAIT", "Two killed from intercepted Iranian drone shrapnel"),
    ("GULF", "IRGC says two tankers hit sea mines near Oman's Khasab"),
    ("SPAIN", "Diesel tanker sinks near Ibiza, killing one crew member"),
    ("MYANMAR", "Myanmar refuses to comply with parts of ICJ genocide ruling"),
    ("KENYA", "Kenya court rules US-backed Ebola facility violated constitution"),
    ("UKRAINE", "Ukrainian drone attack kills five in Zaporizhia"),
    ("THAILAND", "Explosion at Bangkok oil depot injures seven"),
    ("EUROPE", "UK-EU treaty texts set to be published with 10-year termination clause"),
    ("INDONESIA", "Indonesia confirms 13 dead in flooded illegal gold mine"),
    ("IRAQ", "Iraq sentences eight French nationals to life for joining Islamic State"),
    ("EUROPE", "EU leaders clash over Ukraine loan and next budget in Brussels"),
    ("TRADE", "Brazil and China denounce new US tariff proposals"),
    ("UK", "UK sanctions Houthis as attacks target Saudi ports"),
    ("KOREA", "Kim says North Korea should widen deployment of tactical nukes"),
    ("UKRAINE", "Ukraine says it damaged five aircraft at Russian airbase east of Moscow"),
    ("USA", "Puerto Rico Supreme Court cancels power contract with Luma Energy"),
    ("SYRIA", "ISIL suicide attack kills two security personnel in Hasakah"),
    ("SPAIN", "Spain heads to snap vote as Sanchez faces conservative challenge"),
    ("ZAMBIA", "Zambia bans protest against push to remove term limits"),
    ("YEMEN", "Blast hits Sanaa as Saudi-led coalition intercepts missiles and drones"),
    ("SPACE", "FCC authorizes SpaceX plan for 1 million satellites"),
    ("UK", "Net migration falls to 77,000, lowest since 1997 outside pandemic"),
    ("TECH", "3.5 billion passwords and records exposed in massive data leak"),
    ("KOREA", "Bank of Korea raises rates to 3.25%"),
    ("TECH", "Nvidia halts server shipments to four Southeast Asian countries"),
]


def main():
    here = Path(__file__).resolve().parent.parent
    panels = slice_panels(here / "panels.png")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.rectangle([0, 0, W, 92], fill=NAVY)
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_BOLD, 48)
    d.text(((W - d.textlength(title, font=tf)) / 2, 12), title, font=tf, fill=WHITE)
    date = "THURSDAY, 26 NOVEMBER 2026"
    df = font(SANS_BOLD, 24)
    d.text(((W - d.textlength(date, font=df)) / 2, 62), date, font=df, fill=GOLD)

    # Six lead cards
    for i, (kick, ttl, desc, bias) in enumerate(MAINS):
        col, row = i % 3, i // 3
        x = MARGIN + col * (COL_W + GUTTER)
        y = 100 + row * (192 + 12)
        d.rectangle([x, y, x + COL_W, y + 192], fill=CARD, outline=BORDER)
        pic = crop_ratio(panels[i], COL_W - 16, 70, bias)
        img.paste(pic, (x + 8, y + 8))
        kf = font(SANS_BOLD, 14)
        d.text((x + 8, y + 84), kick, font=kf, fill=RED)
        tf2, lines = fit_lines(d, ttl, 20, COL_W - 16, 2, SERIF_BOLD)
        ty = y + 102
        for ln in lines:
            d.text((x + 8, ty), ln, font=tf2, fill=INK)
            ty += 22
        df2, dlines = fit_lines(d, desc, 13, COL_W - 16, 2, SANS)
        dy = ty + 4
        for ln in dlines:
            d.text((x + 8, dy), ln, font=df2, fill=GREY)
            dy += 16

    # MORE TODAY band
    d.rectangle([0, 502, W, 524], fill=NAVY)
    mf = font(SANS_BOLD, 16)
    d.text((MARGIN, 504), "MORE TODAY", font=mf, fill=GOLD)
    note = "30 more stories from Thursday 26 November 2026"
    nf = font(SANS, 14)
    d.text((W - MARGIN - d.textlength(note, font=nf), 505), note, font=nf, fill=WHITE)

    # Thirty short items, three columns of ten
    for i, (cat, ttl) in enumerate(SHORTS):
        col, row = i // 10, i % 10
        x = MARGIN + col * (COL_W + GUTTER)
        y = 530 + row * 44
        cf = font(SANS_BOLD, 10)
        d.text((x, y), cat, font=cf, fill=RED)
        tf3, lines = fit_lines(d, ttl, 13, COL_W, 2, SANS)
        ty = y + 13
        for ln in lines:
            d.text((x, ty), ln, font=tf3, fill=INK)
            ty += 15

    # Footer
    ff = font(SANS, 14)
    src = "Sources: Daily Summary Of · NDTV · Yonhap · Reuters · Al Jazeera"
    d.text(((W - d.textlength(src, font=ff)) / 2, 978), src, font=ff, fill=GREY)
    stmt = "Every story above happened, or was first reported, on Thursday 26 November 2026."
    d.text(((W - d.textlength(stmt, font=ff)) / 2, 998), stmt, font=ff, fill=GREY)

    out = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "entry.png"
    img.save(out, "PNG")
    print(out, img.size)


if __name__ == "__main__":
    main()
