"""Draw the 27 November 2026 world-news image (1024x576 BREAKING NEWS).

Fresh renderer written for the news-image-20261127 entry. Renders with
Pillow to entry.png in this directory. Deterministic: fixed random seed.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 576
OUT = "entry.png"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"

RED_TOP = (125, 15, 15)
RED_BOT = (74, 6, 6)
BAND_RED = (163, 18, 18)
GOLD = (242, 183, 5)
GOLD_DIM = (214, 158, 12)
WHITE = (255, 255, 255)
BODY = (246, 231, 216)
BLACK = (0, 0, 0)


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        draw.line([(x0, y), (x1, y)], fill=lerp(top, bottom, t))


def star_points(cx, cy, r_out, r_in, rot=-90):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        ang = math.radians(rot + i * 36)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font."""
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


def main():
    rng = random.Random(27)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)

    # --- overall dark-red background -------------------------------------
    vgrad(d, (0, 0, W, H), RED_TOP, RED_BOT)

    # --- header -----------------------------------------------------------
    f_head = font(BOLD, 50)
    d.text((24, 4), "BREAKING NEWS", font=f_head, fill=WHITE)
    f_date = font(BOLD, 22)
    date_txt = "FRIDAY 27 NOVEMBER 2026"
    dw = d.textlength(date_txt, font=f_date)
    dx = W - 24 - dw
    d.ellipse([dx - 26, 22, dx - 10, 38], fill=(220, 40, 40))
    d.text((dx, 14), date_txt, font=f_date, fill=GOLD)
    d.rectangle([0, 60, W, 64], fill=GOLD)

    # --- hero: Brussels at night ------------------------------------------
    hy0, hy1 = 64, 218
    vgrad(d, (0, hy0, W, hy1), (8, 21, 48), (27, 74, 134))
    for _ in range(46):
        sx = rng.randint(6, W - 6)
        sy = rng.randint(hy0 + 4, hy1 - 46)
        r = rng.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r],
                  fill=(255, 255, 220) if rng.random() < 0.7 else GOLD)

    # EU flag disc
    cx, cy, R = 812, 138, 58
    for rr, col in ((R + 14, (24, 58, 110)), (R + 7, (18, 48, 96))):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(0, 51, 153))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(10, 34, 90), width=3)
    for k in range(12):
        ang = math.radians(-90 + k * 30)
        sx = cx + 36 * math.cos(ang)
        sy = cy + 36 * math.sin(ang)
        d.polygon(star_points(sx, sy, 7.5, 3.1), fill=GOLD)

    # building silhouettes along the hero bottom
    bx = 0
    while bx < W:
        bw = rng.randint(46, 92)
        bh = rng.randint(26, 66)
        d.rectangle([bx, hy1 - bh, bx + bw, hy1], fill=(6, 16, 31))
        for _ in range(bh // 9):
            wx = rng.randint(bx + 5, max(bx + 6, bx + bw - 8))
            wy = rng.randint(hy1 - bh + 6, hy1 - 8)
            d.rectangle([wx, wy, wx + 3, wy + 4], fill=(242, 183, 5))
        bx += bw + rng.randint(2, 10)
    # dome on one building, left of the flag
    d.pieslice([330, hy1 - 96, 430, hy1 - 6], 180, 360, fill=(6, 16, 31))
    d.rectangle([326, hy1 - 12, 434, hy1], fill=(6, 16, 31))

    # chip
    f_chip = font(BOLD, 15)
    chip_txt = "BRUSSELS  •  EU SUMMIT"
    cw = d.textlength(chip_txt, font=f_chip)
    d.rounded_rectangle([24, 76, 24 + cw + 24, 76 + 30], radius=6, fill=BLACK)
    d.text((36, 81), chip_txt, font=f_chip, fill=GOLD)

    # --- headline band ------------------------------------------------------
    d.rectangle([0, 218, W, 296], fill=BAND_RED)
    f_hl = font(BOLD, 42)
    d.text((24, 224), "EU SUMMIT FAILS ON UKRAINE AID", font=f_hl, fill=WHITE)
    f_sub = font(REG, 18)
    d.text((24, 270),
           "Leaders end 12+ hours of talks with no deal on the budget or the €45bn loan for Kyiv",
           font=f_sub, fill=BODY)
    d.rectangle([0, 296, W, 300], fill=GOLD)

    # --- story grid ---------------------------------------------------------
    f_h = font(BOLD, 17)
    f_b = font(REG, 14)
    lh = 17
    col_w = 478

    def block(x, y, head, body):
        d.rectangle([x, y + 3, x + 8, y + 11], fill=GOLD)
        d.text((x + 16, y), head, font=f_h, fill=GOLD)
        lines = wrap(d, body, f_b, col_w - 16)
        yy = y + 22
        for ln in lines:
            d.text((x + 16, yy), ln, font=f_b, fill=BODY)
            yy += lh
        return yy - y + 8  # block height incl. gap

    y = 308
    y += block(24, y, "GULF OF OMAN",
               "US forces strike and disable the ship Pacific Archer after it "
               "left Bandar Abbas. Tehran threatens action “from the air and sea”.")
    y += block(24, y, "YEMEN",
               "Houthis target Riyadh as Saudi-led strikes hit Sanaa and the "
               "conflict escalates.")
    y += block(24, y, "UKRAINE",
               "Russia launches 155 drones overnight, 83 of them jet-powered "
               "Shaheds. Defences down 110; strikes hit 27 sites, one killed "
               "in Zaporizhzhia. Estonia scrambles NATO jets.")

    y2 = 308
    y2 += block(522, y2, "NEW ZEALAND",
                "The ruling coalition loses its majority: the final count "
                "leaves it with 65 of 130 seats, one short.")
    y2 += block(522, y2, "GTA VI",
                "$3.8 billion in day-one sales — the biggest entertainment "
                "launch in history.")
    # THE WORLD TODAY box
    by = y2 + 4
    d.rectangle([522, by, 522 + col_w, by + 52], outline=GOLD, width=2)
    d.text((538, by + 6), "THE WORLD TODAY", font=f_h, fill=WHITE)
    d.text((538, by + 28), "Six stories from Friday 27 November 2026",
           font=f_b, fill=BODY)

    # --- ticker ---------------------------------------------------------------
    # Two fixed lines, each measured to fit inside the 976 px text width
    # (the greedy pack split the six items over three lines and dropped two).
    d.rectangle([0, 510, W, H], fill=BLACK)
    f_t = font(BOLD, 13)
    tick1 = ("KARACHI BUILDING COLLAPSE, 7 DEAD, 14 MISSING   •   "
             "UN NAMES 16 HUNGER HOTSPOTS   •   US PARTNERS REJECT TARIFFS")
    tick2 = ("TWO US JETS CLIP WINGS, NO INJURIES   •   "
             "N. KOREA HALTS AID TO RUSSIA   •   "
             "THANKSGIVING STORM: 750,000 WITHOUT POWER")
    d.text((24, 518), tick1, font=f_t, fill=WHITE)
    d.text((24, 544), tick2, font=f_t, fill=GOLD)

    img.save(OUT, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
