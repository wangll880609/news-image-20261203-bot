#!/usr/bin/env python3
"""news-image-20261203: draw one 1024x1024 PNG summing up the world news of
Thursday 3 December 2026. Python 3 standard library only: no network, no
clock, no randomness, no external files. The picture is drawn the same way
every run, so two runs produce byte-identical output.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (default output: /output)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (90, 86, 76)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (205, 198, 186)
BLUE = (31, 78, 121)
TEAL = (15, 118, 110)
OCHRE = (180, 120, 20)
GREEN = (46, 125, 50)
PURPLE = (106, 62, 140)
BROWN = (121, 85, 45)
ORANGE = (194, 84, 20)
GREYBLUE = (84, 110, 138)

# ------------------------------------------------------------- 5x7 font ----
# Each glyph: 7 rows of 5 cells, '#' = ink, '.' = empty. Uppercase only;
# the text helpers uppercase everything before drawing.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}


def clean(text):
    """Normalise to the glyphs the font carries."""
    out = []
    for ch in text.upper():
        if ch in FONT:
            out.append(ch)
        elif ch in ('\u2019', '\u2018'):
            out.append("'")
        elif ch in ('\u2013', '\u2014'):
            out.append('-')
        elif ch == '\u2026':
            out.append('.')
        else:
            out.append(' ')
    return ''.join(out)


def wrap(text, width):
    """Greedy word wrap of cleaned text to at most `width` chars per line."""
    words = clean(text).split(' ')
    lines, cur = [], ''
    for word in words:
        if not word:
            continue
        trial = word if not cur else cur + ' ' + word
        if len(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, colour, t=1):
        self.fill(x, y, w, t, colour)
        self.fill(x, y + h - t, w, t, colour)
        self.fill(x, y, t, h, colour)
        self.fill(x + w - t, y, t, h, colour)

    def line(self, x0, y0, x1, y1, colour):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.set(xx, yy, colour)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, colour)

    def poly(self, points, colour):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, colour)

    def text(self, x, y, s, scale, colour):
        """Draw cleaned text at scale; returns width in pixels."""
        s = clean(s)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for r, row in enumerate(glyph):
                for c, cell in enumerate(row):
                    if cell == '#':
                        self.fill(cx + c * scale, y + r * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx - x - scale

    def text_w(self, s, scale):
        return (len(clean(s)) * 6 - 1) * scale

    def centred(self, cx, y, s, scale, colour):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, colour)


# -------------------------------------------------------------- icons ------
def icon_train(c, x, y, s, body, dark):
    # Locomotive front + carriages, rails below.
    c.fill(x, y, 34 * s, 16 * s, body)
    c.fill(x + 2 * s, y + 3 * s, 8 * s, 6 * s, WHITE)
    c.fill(x + 12 * s, y + 3 * s, 8 * s, 6 * s, WHITE)
    c.fill(x + 22 * s, y + 3 * s, 8 * s, 6 * s, WHITE)
    c.fill(x + 36 * s, y + 4 * s, 22 * s, 12 * s, dark)
    c.fill(x + 38 * s, y + 6 * s, 7 * s, 5 * s, WHITE)
    c.fill(x + 47 * s, y + 6 * s, 7 * s, 5 * s, WHITE)
    for wx in (6, 20, 42, 52):
        c.circle(x + wx * s, y + 18 * s, 2 * s, dark)
    c.fill(x - 2 * s, y + 21 * s, 64 * s, s, dark)
    c.fill(x - 2 * s, y + 23 * s, 64 * s, s, dark)


def icon_rocket(c, x, y, s, colour):
    c.poly([(x + 6 * s, y), (x + 10 * s, y + 6 * s),
            (x + 2 * s, y + 6 * s)], colour)
    c.fill(x + 2 * s, y + 6 * s, 8 * s, 8 * s, colour)
    c.poly([(x + 2 * s, y + 8 * s), (x - 2 * s, y + 14 * s),
            (x + 2 * s, y + 12 * s)], colour)
    c.poly([(x + 10 * s, y + 8 * s), (x + 14 * s, y + 14 * s),
            (x + 10 * s, y + 12 * s)], colour)
    c.poly([(x + 4 * s, y + 14 * s), (x + 8 * s, y + 14 * s),
            (x + 6 * s, y + 20 * s)], (230, 120, 40))


def icon_crown(c, x, y, s, colour):
    c.poly([(x, y + 12 * s), (x, y + 5 * s), (x + 4 * s, y + 9 * s),
            (x + 7 * s, y), (x + 10 * s, y + 9 * s), (x + 14 * s, y + 5 * s),
            (x + 14 * s, y + 12 * s)], colour)
    c.fill(x, y + 13 * s, 14 * s, 2 * s, colour)
    c.circle(x + 7 * s, y + 2 * s, s, colour)


def icon_flag(c, x, y, s):
    c.fill(x, y, 22 * s, 5 * s, BLUE)
    c.fill(x, y + 5 * s, 22 * s, 5 * s, (240, 200, 40))
    c.fill(x, y + 10 * s, 22 * s, 5 * s, INK)
    c.fill(x, y, s, 18 * s, INK)


def icon_scales(c, x, y, s, colour):
    c.fill(x + 7 * s, y, s, 14 * s, colour)
    c.fill(x + 2 * s, y + 14 * s, 12 * s, s, colour)
    c.line(x + 7 * s, y + 2 * s, x + 1 * s, y + 7 * s, colour)
    c.line(x + 7 * s, y + 2 * s, x + 13 * s, y + 7 * s, colour)
    c.fill(x, y + 7 * s, 3 * s, 2 * s, colour)
    c.fill(x + 12 * s, y + 7 * s, 3 * s, 2 * s, colour)
    c.fill(x + 5 * s, y, 5 * s, s, colour)


def icon_ballot(c, x, y, s, colour):
    c.fill(x, y + 6 * s, 16 * s, 10 * s, colour)
    c.poly([(x - s, y + 6 * s), (x + 8 * s, y), (x + 17 * s, y + 6 * s)],
           colour)
    c.fill(x + 6 * s, y + 2 * s, 4 * s, s, PAPER)
    c.fill(x + 4 * s, y + 10 * s, 8 * s, 2 * s, PAPER)


def icon_court(c, x, y, s, colour):
    c.poly([(x, y + 6 * s), (x + 9 * s, y), (x + 18 * s, y + 6 * s)], colour)
    for cx in (2, 8, 14):
        c.fill(x + cx * s, y + 7 * s, 2 * s, 8 * s, colour)
    c.fill(x, y + 15 * s, 18 * s, 2 * s, colour)


def icon_tv(c, x, y, s, colour):
    c.line(x + 3 * s, y, x + 7 * s, y - 4 * s, colour)
    c.line(x + 11 * s, y, x + 7 * s, y - 4 * s, colour)
    c.rect(x, y, 18 * s, 12 * s, colour, 2)
    c.fill(x + 2 * s, y + 3 * s, 10 * s, 6 * s, colour)
    c.fill(x + 14 * s, y + 3 * s, 2 * s, 2 * s, colour)
    c.fill(x + 14 * s, y + 6 * s, 2 * s, 2 * s, colour)


def icon_sun_cracks(c, x, y, s, colour):
    c.circle(x + 8 * s, y + 4 * s, 4 * s, (230, 150, 40))
    for dx, dy in ((-6, -3), (0, -6), (6, -3), (-7, 3), (7, 3)):
        c.line(x + 8 * s, y + 4 * s, x + 8 * s + dx * s, y + 4 * s + dy * s,
               (230, 150, 40))
    c.line(x, y + 14 * s, x + 5 * s, y + 11 * s, colour)
    c.line(x + 5 * s, y + 11 * s, x + 9 * s, y + 14 * s, colour)
    c.line(x + 9 * s, y + 14 * s, x + 14 * s, y + 11 * s, colour)
    c.line(x + 14 * s, y + 11 * s, x + 18 * s, y + 14 * s, colour)


def icon_thermo(c, x, y, s, colour):
    c.rect(x + 4 * s, y, 5 * s, 13 * s, colour, 1)
    c.fill(x + 6 * s, y + 2 * s, s, 9 * s, RED)
    c.circle(x + 6 * s, y + 15 * s, 4 * s, RED)
    c.line(x + 14 * s, y + 2 * s, x + 16 * s, y + 2 * s, colour)
    c.line(x + 14 * s, y + 6 * s, x + 16 * s, y + 6 * s, colour)
    c.line(x + 14 * s, y + 10 * s, x + 16 * s, y + 10 * s, colour)


# -------------------------------------------------------------- tiles ------
# Every body is kept short enough to wrap into at most 3 lines of 24 chars.
TILES = [
    dict(tag="WASHINGTON", colour=BLUE, icon="rocket",
         head="TRUMP: $1.5TN DEFENCE BUDGET 'CANNOT BE CUT'",
         body="FY2027: drones $53.6bn, ammo $52.9bn, AI $58.5bn."),
    dict(tag="LONDON", colour=PURPLE, icon="crown",
         head="KING CHARLES CONDEMNS ATTACKS ON CHURCHES AND MOSQUES",
         body="Attacks on Taybeh and Aboud churches; two Texas mosques burned."),
    dict(tag="KYIV / BERLIN", colour=OCHRE, icon="flag",
         head="GERMANY STEPS UP AID TO UKRAINE",
         body="Russian drone strike on the Kyiv embassy: 24 dead, opera house hit."),
    dict(tag="JUSTICE", colour=TEAL, icon="scales",
         head="GHOUTA SARIN SUSPECT EXTRADITED",
         body="Bassam al-Hassan handed over by Lebanon over the 2013 sarin attack."),
    dict(tag="DHAKA", colour=GREEN, icon="ballot",
         head="HASINA VOWS TO RETURN BY LAND ON 16 DEC",
         body="Dhaka refuses her a passport; PM Tarique Rahman urges a boycott."),
    dict(tag="CALIFORNIA", colour=RED, icon="court",
         head="CALIFORNIA SUES KALSHI",
         body="California seeks $2,500 per violation; billions at stake."),
    dict(tag="LONDON", colour=GREYBLUE, icon="tv",
         head="BBC TO REVIEW ITS ISRAEL-GAZA COVERAGE",
         body="Sir Jonathan Stephens to review reporting from Oct 2023 to Oct 2025."),
    dict(tag="BOTSWANA", colour=BROWN, icon="sun",
         head="41 ELEPHANTS DIE OF THIRST",
         body="Water system failure in the Central Kalahari, the government says."),
    dict(tag="CLIMATE", colour=ORANGE, icon="thermo",
         head="NOVEMBER FIRST MONTH PAST 2C",
         body="2.05C above pre-industrial levels, a record by 0.27C."),
]

ALSO = [
    "PANTONE AQUA SPLASH SHOW OPENS IN MIAMI",
    "SINNER OUT 4-6 MONTHS AFTER KNEE SURGERY",
    "HUMPHREYS IN ICU AFTER CRASH IN COLOMBIA",
    "WILDLIFE CROSSING OPENS OVER HIGHWAY 101",
    "FRANCE POVERTY HIGHEST SINCE 1996",
    "UN WARNS OF FAMINE IN THREE COUNTRIES",
]

ICONS = {"rocket": icon_rocket, "crown": icon_crown, "flag": icon_flag,
         "scales": icon_scales, "ballot": icon_ballot, "court": icon_court,
         "tv": icon_tv, "sun": icon_sun_cracks, "thermo": icon_thermo}


def draw_tile(c, x, y, w, h, tile):
    c.fill(x, y, w, h, CARD)
    c.rect(x, y, w, h, LINE, 1)
    c.fill(x, y, w, 5, tile["colour"])
    c.text(x + 12, y + 14, tile["tag"], 2, tile["colour"])
    # Small pictogram, top right; headlines wrap at 20 chars so they
    # never reach the icon zone.
    ix, iy = x + w - 52, y + 14
    fn = ICONS[tile["icon"]]
    if tile["icon"] == "flag":
        fn(c, ix + 8, iy, 1)
    elif tile["icon"] == "sun":
        fn(c, ix + 6, iy, 2, tile["colour"])
    elif tile["icon"] == "thermo":
        fn(c, ix + 8, iy, 1, tile["colour"])
    elif tile["icon"] in ("rocket", "crown"):
        fn(c, ix + 8, iy + 2, 2, tile["colour"])
    else:
        fn(c, ix + 6, iy + 2, 2, tile["colour"])
    head_lines = wrap(tile["head"], 20)
    hy = y + 40
    for ln in head_lines[:3]:
        c.text(x + 12, hy, ln, 2, INK)
        hy += 15
    body_lines = wrap(tile["body"], 24)
    by = y + h - 12 - 15 * min(len(body_lines), 3)
    for ln in body_lines[:3]:
        c.text(x + 12, by, ln, 2, MUTED)
        by += 15


# --------------------------------------------------------------- build -----
def build():
    c = Canvas(W, H, PAPER)

    # Masthead.
    c.text(24, 26, "THE WORLD IN ONE DAY", 2, RED)
    c.centred(512, 52, "THURSDAY 3 DECEMBER 2026", 5, INK)
    c.fill(24, 122, 976, 4, RED)
    c.centred(512, 134, "THE DAY'S NEWS FROM EVERY CONTINENT", 2, MUTED)

    # Lead story: Kim Jong Un ends first state visit to China.
    lx, ly, lw, lh = 24, 158, 976, 168
    c.fill(lx, ly, lw, lh, CARD)
    c.rect(lx, ly, lw, lh, LINE, 1)
    c.fill(lx, ly, 8, lh, RED)
    c.text(lx + 24, ly + 14, "LEAD STORY  /  BEIJING", 2, RED)
    icon_train(c, lx + 30, ly + 78, 2, BLUE, INK)
    tx = lx + 210
    head = wrap("KIM ENDS FIRST STATE VISIT TO CHINA", 30)
    hy = ly + 44
    for ln in head:
        c.text(tx, hy, ln, 3, INK)
        hy += 23
    body = wrap("First state visit by a North Korean leader in 44 years: "
               "talks and a banquet with Xi, then home by armoured train.", 56)
    by = ly + 108
    for ln in body:
        c.text(tx, by, ln, 2, MUTED)
        by += 15

    # Nine-tile grid.
    gx, gy = 24, 342
    tw, th, gap = 318, 158, 11
    for i, tile in enumerate(TILES):
        x = gx + (i % 3) * (tw + gap)
        y = gy + (i // 3) * (th + gap)
        draw_tile(c, x, y, tw, th, tile)

    # Also today strip: 3 columns x 2 rows, roomy 24-char wrap.
    ax, ay, aw = 24, 852, 976
    c.text(ax, ay, "ALSO TODAY", 2, RED)
    c.fill(ax, ay + 20, aw, 2, RED)
    cols = 3
    cw = aw // cols
    for i, item in enumerate(ALSO):
        x = ax + (i % cols) * cw
        y = ay + 32 + (i // cols) * 44
        c.circle(x + 4, y + 5, 3, RED)
        lines = wrap(item, 24)
        ly2 = y
        for ln in lines[:2]:
            c.text(x + 14, ly2, ln, 2, INK)
            ly2 += 15

    # Footer.
    c.fill(24, 972, 976, 2, LINE)
    c.text(24, 986, "ALL STORIES CHECKED AGAINST REPORTS OF 2-3 DEC 2026",
           2, MUTED)
    c.text(1024 - 24 - c.text_w("MAKE.FUN NEWS-IMAGE", 2), 986,
           "MAKE.FUN NEWS-IMAGE", 2, MUTED)
    return c


# ------------------------------------------------------------ PNG out ------
def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", zlib.crc32(body) & 0xFFFFFFFF)


def encode_png(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * c.w * 3:(y + 1) * c.w * 3]
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote %d bytes" % len(data))


if __name__ == "__main__":
    main()
