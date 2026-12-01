#!/usr/bin/env python3
"""Compose the 27 November 2026 one-page news poster (1024x1024).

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
        "USA",
        "Thanksgiving storms leave nearly a million without power",
        "Storms knock out power for nearly a million homes and businesses.",
        0.35,
    ),
    (
        "EUROPE",
        "EU summit ends without deal on Ukraine loan",
        "After 12+ hours in Brussels, leaders leave the €45bn loan and budget undecided until December.",
        0.45,
    ),
    (
        "UKRAINE",
        "Zelenskyy warns of new Russian mass strike",
        "Kyiv says Russia is preparing a new mass strike; Trump says he pressed Putin to pull back.",
        0.5,
    ),
    (
        "NIGER",
        "At least 13 soldiers killed in Niger attack",
        "Gunmen hit a National Guard compound in Sanam near the Mali border; 20 more are wounded.",
        0.55,
    ),
    (
        "GAZA",
        "Israeli strikes kill at least nine in Gaza",
        "Strikes kill at least nine Palestinians, including Hamas official Khaled Abu Nada; Hamas weighs its response.",
        0.35,
    ),
    (
        "NEW ZEALAND",
        "New Zealand coalition falls one seat short",
        "Final results give the National-led coalition 65 of 130 seats; Luxon must deal with the centrist Opportunity Party.",
        0.5,
    ),
]

# (category, title) — thirty more stories, three columns of ten
SHORTS = [
    ("MIDDLE EAST", "Houthis target Riyadh; coalition strikes Sanaa"),
    ("UKRAINE", "Russia launches 155 drones overnight; 110 downed"),
    ("BELGIUM", "Europe's biggest satellite factory opens"),
    ("WEST BANK", "Israel demolishes Samra farming community"),
    ("FRANCE", "AFP platform offline after cyberattack"),
    ("BANGLADESH", "Hasina sets 16 December return from Delhi"),
    ("ARGENTINA", "Congress bars central bank money-printing"),
    ("CONGO", "Ebola passes 12,000 cases; 5,904 dead"),
    ("PAKISTAN", "Karachi collapse toll rises to seven"),
    ("TURKEY", "Erdogan approves Mecca defence pact"),
    ("USA", "Trump softens joint NATO statement wording"),
    ("MARKETS", "Brent crude tops $97 on supply fears"),
    ("EUROPE", "Norse Atlantic suspends flights; bankruptcy looms"),
    ("USA", "Army deploys first Dark Eagle hypersonic battery"),
    ("USA", "Trump would welcome Putin at December G20"),
    ("BRAZIL", "Lula picks Trabuco as finance minister"),
    ("UKRAINE", "Ukraine downs drone with laser for first time"),
    ("EUROPE", "ECB minutes point to another rate rise"),
    ("CHINA", "Five-year plan expands defence education"),
    ("KOREA", "North Korea reportedly suspends military aid to Russia"),
    ("TRADE", "UN forecasts zero growth in maritime trade"),
    ("UK", "Britain contacts 100,000 veterans over readiness"),
    ("DENMARK", "Denmark rebuffs Trump over Greenland remark"),
    ("OPEC", "US pushes Venezuela and Iraq to consider leaving OPEC"),
    ("INDIA", "US weighs 25% tariffs over India's PLI schemes"),
    ("YEMEN", "Pakistan, Saudi Arabia, Turkey meet over Yemen"),
    ("IRAN", "IRGC claims it forced US F-16 to retreat"),
    ("UN", "UN identifies 16 hunger hotspots"),
    ("EUROPE", "Russian sabotage incidents rise across Europe"),
    ("ISRAEL", "Netanyahu says corruption trial has 'fallen apart'"),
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
    date = "FRIDAY, 27 NOVEMBER 2026"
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
    note = "30 more stories from Friday 27 November 2026"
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
    src = "Sources: Daily Summary Of · Open Chronicle · 10 Things · Reuters · AP"
    d.text(((W - d.textlength(src, font=ff)) / 2, 978), src, font=ff, fill=GREY)
    stmt = "Every story above happened, or was first reported, on Friday 27 November 2026."
    d.text(((W - d.textlength(stmt, font=ff)) / 2, 998), stmt, font=ff, fill=GREY)

    out = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "entry.png"
    img.save(out, "PNG")
    print(out, img.size)


if __name__ == "__main__":
    main()
