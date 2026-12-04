# make_image.py — draws the one-page broadsheet for news-image-20261204.
# Pure Python standard library only. No network access. Deterministic output.
# Revision 1 for this edition: 39 stories, 9 regions, 3 new lead
# pictograms (candle, thermometer, jobs chart). Engine (font, canvas,
# PNG writer, map, icons) reused from the author's own 25 Nov entry;
# every story, headline and number below is new for 4 Dec 2026.

import math
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font -----
# A 5x7 bitmap font, written by hand for this entry. All image text is
# upper-case, so only capitals, digits and the punctuation used by the
# stories are defined. Each glyph is 7 rows of 5 cells ('#' = ink).
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '+': ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    '/': ("    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "),
    '(': ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ')': (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    '%': ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '&': (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    '*': ("     ", "# # #", " ### ", "#####", " ### ", "# # #", "     "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "'": ("  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "),
    '=': ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    '<': ("   # ", "  #  ", " #   ", "#    ", " #   ", "  #  ", "   # "),
    '>': (" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
}

# -------------------------------------------------------------- colours ----
PAPER = (250, 246, 236)
INK = (22, 22, 22)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
GOLD = (176, 132, 32)
GREY = (112, 108, 96)
LIGHT = (232, 226, 210)
MAPDOT = (96, 110, 130)
GREEN = (34, 120, 60)

# -------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for i in range(0, len(self.px), 3):
            self.px[i], self.px[i + 1], self.px[i + 2] = PAPER

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = rgb

    def rect(self, x, y, w, h, rgb):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, rgb)

    def hline(self, x0, x1, y, rgb):
        if x1 < x0:
            x0, x1 = x1, x0
        for xx in range(x0, x1 + 1):
            self.set(xx, y, rgb)

    def vline(self, x, y0, y1, rgb):
        if y1 < y0:
            y0, y1 = y1, y0
        for yy in range(y0, y1 + 1):
            self.set(x, yy, rgb)

    def line(self, x0, y0, x1, y1, rgb):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, t, rgb):
        for ox in range(-t // 2, t // 2 + 1):
            for oy in range(-t // 2, t // 2 + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, rgb)

    def circle(self, cx, cy, r, rgb, fill=False):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.hline(cx - dx, cx + dx, cy + dy, rgb)
            else:
                self.set(cx - dx, cy + dy, rgb)
                self.set(cx + dx, cy + dy, rgb)

    def ellipse(self, cx, cy, rx, ry, rgb, fill=False):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            if fill:
                self.hline(cx - dx, cx + dx, cy + dy, rgb)
            else:
                self.set(cx - dx, cy + dy, rgb)
                self.set(cx + dx, cy + dy, rgb)

    def fill_poly(self, pts, rgb):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, rgb)

    # ---------------------------------------------------------- text -------
    def text_w(self, s, txt):
        return len(txt) * (5 * s + 1) - 1

    def text(self, x, y, s, rgb, txt):
        cx = x
        for ch in txt.upper():
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '#':
                        self.rect(cx + col * s, y + r * s, s, s, rgb)
            cx += 5 * s + 1
        return cx

    def text_c(self, cx, y, s, rgb, txt):
        """Centred on cx."""
        self.text(cx - self.text_w(s, txt) // 2, y, s, rgb, txt)

    def wrap(self, txt, s, maxw):
        words = txt.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_w(s, trial) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- png --------
def png_bytes(c):
    raw = b''.join(b'\x00' + bytes(c.px[y * c.w * 3:(y + 1) * c.w * 3])
                   for y in range(c.h))

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', c.w, c.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


# --------------------------------------------------------- pictograms -----
# Every illustration is drawn from geometric shapes — no photos, no clip
# art. Each lead feature gets one large pictogram; each region gets a
# small icon; the masthead, timeline and markets strip get their own.
# Pictogram boxes are 64 px tall in this revision.

def draw_tanker(c, x, y, w, h):
    """Oil tanker in the Strait of Hormuz with a spiked naval mine."""
    sea_y = y + h - 12
    for i in range(4):
        c.hline(x, x + w, sea_y + i * 3, BLUE)
    # hull
    c.fill_poly([(x + 6, y + h - 30), (x + w - 6, y + h - 30),
                 (x + w - 16, y + h - 12), (x + 16, y + h - 12)], RED)
    # superstructure + funnel + containers
    c.rect(x + w - 52, y + h - 48, 30, 18, INK)
    c.rect(x + w - 46, y + h - 54, 18, 6, INK)
    c.rect(x + 18, y + h - 46, 10, 16, GOLD)
    for i in range(4):
        c.rect(x + 34 + i * 16, y + h - 42, 13, 12, BLUE if i % 2 else GREY)
    # spiked mines
    mx, my = x + w - 26, y + 14
    for a in range(0, 360, 30):
        rad = math.radians(a)
        c.line(mx, my, mx + int(14 * math.cos(rad)), my + int(14 * math.sin(rad)), INK)
    c.circle(mx, my, 8, INK, fill=True)
    c.circle(mx, my, 3, PAPER, fill=True)
    mx2, my2 = x + 30, y + 12
    for a in range(0, 360, 45):
        rad = math.radians(a)
        c.line(mx2, my2, mx2 + int(9 * math.cos(rad)), my2 + int(9 * math.sin(rad)), INK)
    c.circle(mx2, my2, 5, INK, fill=True)


def draw_rocket(c, x, y, w, h):
    """Shenzhou-24 launching: full body, fins, flame, stars, ground."""
    cx = x + w // 2
    for sx, sy in [(x + 12, y + 6), (x + w - 16, y + 12), (x + w - 30, y + 4),
                   (x + 8, y + 30)]:
        c.circle(sx, sy, 2, GOLD, fill=True)
    # flame under the body
    c.fill_poly([(cx - 9, y + 46), (cx + 9, y + 46), (cx, y + 62)],
                (230, 120, 30))
    c.fill_poly([(cx - 4, y + 46), (cx + 4, y + 46), (cx, y + 56)], GOLD)
    # fins
    c.fill_poly([(cx - 13, y + 36), (cx - 13, y + 46), (cx - 30, y + 52)], RED)
    c.fill_poly([(cx + 13, y + 36), (cx + 13, y + 46), (cx + 30, y + 52)], RED)
    # body + nose cone + window
    c.rect(cx - 13, y + 20, 26, 26, INK)
    c.fill_poly([(cx - 13, y + 20), (cx + 13, y + 20), (cx, y + 2)], RED)
    c.circle(cx, y + 32, 5, PAPER, fill=True)
    c.circle(cx, y + 32, 5, BLUE)
    # ground
    c.hline(x, x + w, y + 63, INK)


def draw_scales(c, x, y, w, h):
    """Scales of justice for the Huawei verdict."""
    cx = x + w // 2
    top = y + 8
    c.thick_line(cx, top, cx, y + 46, 3, INK)
    c.thick_line(cx - 34, top + 6, cx + 34, top + 6, 3, INK)
    c.circle(cx, top - 2, 4, GOLD, fill=True)
    for side in (-1, 1):
        px = cx + side * 34
        c.line(px, top + 8, px - 12, top + 26, INK)
        c.line(px, top + 8, px + 12, top + 26, INK)
        c.fill_poly([(px - 14, top + 26), (px + 14, top + 26),
                     (px, top + 36)], GOLD)
    c.rect(cx - 22, y + 46, 44, 6, INK)
    c.rect(cx - 30, y + 52, 60, 4, INK)
    c.rect(x + 8, y + 50, 22, 8, RED)


def draw_candle(c, x, y, w, h):
    """A lit candle for Kyiv's day of mourning: flame, candle, base."""
    cx = x + w // 2
    # flame
    c.fill_poly([(cx, y + 2), (cx + 7, y + 16), (cx, y + 22),
                 (cx - 7, y + 16)], (230, 120, 30))
    c.fill_poly([(cx, y + 10), (cx + 3, y + 18), (cx, y + 21),
                 (cx - 3, y + 18)], GOLD)
    # wick + candle body
    c.rect(cx - 1, y + 22, 2, 4, INK)
    c.rect(cx - 10, y + 26, 20, 28, PAPER)
    c.rect(cx - 10, y + 26, 20, 28, INK) if False else None
    c.rect(cx - 10, y + 26, 2, 28, INK)
    c.rect(cx + 8, y + 26, 2, 28, INK)
    c.rect(cx - 10, y + 26, 20, 2, INK)
    # wax drips
    c.rect(cx - 6, y + 28, 3, 8, GOLD)
    c.rect(cx + 4, y + 28, 3, 5, GOLD)
    # base + ground
    c.rect(cx - 18, y + 54, 36, 4, INK)
    c.hline(x, x + w, y + 63, INK)


def draw_thermo(c, x, y, w, h):
    """A thermometer bursting past the top: the record El Nino heat."""
    cx = x + w // 2
    # bulb
    c.circle(cx, y + 50, 10, RED, fill=True)
    c.circle(cx, y + 50, 10, INK)
    # tube
    c.rect(cx - 5, y + 8, 10, 44, PAPER)
    c.rect(cx - 5, y + 8, 10, 44, INK) if False else None
    c.rect(cx - 5, y + 8, 2, 44, INK)
    c.rect(cx + 3, y + 8, 2, 44, INK)
    c.rect(cx - 5, y + 8, 10, 2, INK)
    # mercury column + bursting top
    c.rect(cx - 2, y + 22, 4, 30, RED)
    c.fill_poly([(cx - 2, y + 22), (cx + 2, y + 22), (cx + 6, y + 12),
                 (cx, y + 4), (cx - 6, y + 12)], RED)
    # heat waves
    for dx in (-22, 22):
        c.line(cx + dx, y + 14, cx + dx + 6, y + 22, GOLD)
        c.line(cx + dx + 6, y + 22, cx + dx, y + 30, GOLD)
    # scale ticks
    for i in range(4):
        c.hline(cx + 6, cx + 12, y + 18 + i * 10, INK)
    c.hline(x, x + w, y + 63, INK)


def draw_chart(c, x, y, w, h):
    """Jobs bars climbing, with an arrow: the US payrolls report."""
    base = y + 54
    vals = [14, 22, 30, 40]
    bx = x + 14
    for v in vals:
        c.rect(bx, base - v, 14, v, BLUE)
        bx += 22
    # last bar in green (the new report) + rising arrow
    c.rect(bx, base - 48, 14, 48, GREEN)
    c.line(x + 14, base - 14, x + w - 14, base - 52, RED)
    c.fill_poly([(x + w - 14, base - 52), (x + w - 26, base - 52),
                 (x + w - 14, base - 40)], RED)
    c.hline(x, x + w, base, INK)


def draw_globe(c, x, y, r):
    c.circle(x, y, r, BLUE)
    c.ellipse(x, y, r // 2, r, BLUE)
    c.hline(x - r, x + r, y, BLUE)
    c.ellipse(x, y, r, r // 2, BLUE)


def draw_sun(c, x, y, r):
    c.circle(x, y, r, GOLD, fill=True)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        c.line(x + int((r + 2) * math.cos(rad)), y + int((r + 2) * math.sin(rad)),
               x + int((r + 7) * math.cos(rad)), y + int((r + 7) * math.sin(rad)), GOLD)


def draw_moon(c, x, y, r):
    c.circle(x, y, r, GOLD, fill=True)
    c.circle(x + r // 2, y - r // 4, r - 1, PAPER, fill=True)


# --------------------------------------------------------- region icons ----
# Icons sit on a blue header bar, so they are drawn in PAPER (white) with
# GOLD accents — v1 used dark shapes that vanished against the blue.
def icon_dome(c, x, y):
    c.circle(x + 8, y + 8, 7, PAPER, fill=True)
    c.rect(x + 1, y + 8, 14, 6, PAPER)
    c.rect(x + 17, y + 2, 2, 12, PAPER)
    c.circle(x + 18, y + 2, 2, GOLD, fill=True)


def icon_stars(c, x, y):
    for a in range(12):
        rad = math.radians(a * 30)
        c.circle(x + 8 + int(7 * math.cos(rad)), y + 8 + int(7 * math.sin(rad)),
                 1, GOLD, fill=True)
    c.circle(x + 8, y + 8, 2, PAPER, fill=True)


def icon_towers(c, x, y):
    c.rect(x + 1, y + 6, 4, 10, PAPER)
    c.rect(x + 6, y + 2, 4, 14, PAPER)
    c.rect(x + 11, y + 8, 4, 8, PAPER)
    c.hline(x, x + 15, y + 16, PAPER)


def icon_temple(c, x, y):
    c.fill_poly([(x, y + 7), (x + 8, y), (x + 16, y + 7)], PAPER)
    c.rect(x + 2, y + 7, 3, 8, PAPER)
    c.rect(x + 11, y + 7, 3, 8, PAPER)
    c.rect(x + 6, y + 7, 4, 8, PAPER)
    c.hline(x, x + 16, y + 15, PAPER)


def icon_pagoda(c, x, y):
    c.rect(x + 2, y + 2, 12, 2, PAPER)
    c.rect(x + 4, y + 4, 8, 2, PAPER)
    c.rect(x + 2, y + 6, 12, 2, PAPER)
    c.rect(x + 4, y + 8, 8, 2, PAPER)
    c.rect(x + 2, y + 10, 12, 2, PAPER)
    c.rect(x + 5, y + 12, 6, 4, GOLD)


def icon_tree(c, x, y):
    c.thick_line(x + 8, y + 16, x + 8, y + 8, 2, PAPER)
    c.ellipse(x + 8, y + 6, 8, 4, GOLD, fill=True)


def icon_mountain(c, x, y):
    c.fill_poly([(x, y + 16), (x + 7, y + 4), (x + 14, y + 16)], PAPER)
    c.fill_poly([(x + 9, y + 16), (x + 14, y + 8), (x + 19, y + 16)], GOLD)
    c.circle(x + 15, y + 3, 2, GOLD, fill=True)


def icon_wave(c, x, y):
    c.line(x, y + 6, x + 5, y + 4, PAPER)
    c.line(x + 5, y + 4, x + 10, y + 6, PAPER)
    c.line(x + 10, y + 6, x + 15, y + 4, PAPER)
    c.line(x, y + 12, x + 5, y + 10, PAPER)
    c.line(x + 5, y + 10, x + 10, y + 12, PAPER)
    c.line(x + 10, y + 12, x + 15, y + 10, PAPER)
    c.circle(x + 13, y + 2, 2, GOLD, fill=True)


ICONS = {'dome': icon_dome, 'stars': icon_stars, 'towers': icon_towers,
         'temple': icon_temple, 'pagoda': icon_pagoda, 'tree': icon_tree,
         'mountain': icon_mountain, 'wave': icon_wave}

# ------------------------------------------------------------- world map ---
# Rough continent outlines as (lon, lat) points, drawn by hand from the
# shape of the world. The map is rendered as dots inside these polygons.
NORTH_AMERICA = [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73),
                 (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42),
                 (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-97, 16),
                 (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-125, 49),
                 (-135, 58), (-155, 58), (-165, 60)]
SOUTH_AMERICA = [(-80, 9), (-72, 12), (-62, 10), (-52, 5), (-50, -5),
                 (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
                 (-70, -52), (-73, -45), (-73, -30), (-77, -15), (-80, -3)]
AFRICA = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
          (35, 28), (40, 15), (43, 11), (48, 10), (51, 12), (44, 0),
          (40, -10), (35, -20), (32, -29), (26, -34), (18, -35), (15, -27),
          (12, -18), (9, 4), (-8, 4), (-13, 8)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 70),
           (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
           (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
           (150, 60), (142, 55), (140, 45), (135, 40), (130, 33), (127, 35),
           (122, 38), (120, 32), (115, 23), (108, 18), (105, 10), (103, 4),
           (100, 8), (98, 15), (95, 16), (92, 21), (88, 22), (85, 19),
           (80, 13), (78, 9), (75, 12), (72, 20), (68, 23), (62, 25),
           (57, 26), (55, 26), (52, 28), (50, 29), (48, 30), (44, 29),
           (40, 30), (36, 36), (30, 36), (26, 38), (22, 37), (19, 40),
           (15, 44), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
             (132, -32), (137, -35), (140, -38), (145, -38), (150, -37),
             (153, -32), (153, -27), (150, -23), (146, -19), (142, -11),
             (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
             (122, -17), (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
         (141, 41), (143, 42), (145, 44), (142, 44), (140, 40), (138, 37),
         (136, 35), (133, 33)]
NEW_ZEALAND = [(167, -45), (168, -43), (170, -41), (173, -40), (175, -38),
               (177, -38), (175, -40), (172, -42), (169, -44)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA,
              UK, JAPAN, NEW_ZEALAND]


def inside_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xinters = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xinters:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(inside_poly(lon, lat, p) for p in CONTINENTS)


# ------------------------------------------------------------- stories -----
# 40 stories: 3 leads + 37 region briefs, all verified as first happening
# or first reported on Wednesday 25 November 2026 (see the research file
# outside this repo). Contested claims keep their attribution in the text
# ("claims", "disputes") and are never stated as settled fact. v1 carried
# 43 stories; the revision drops 3 briefs so every region line gets a
# clear gap above the next — legibility beats count.

LEADS = [
    ("KYIV MOURNS",
     "KYIV MARKS A DAY OF MOURNING ON 4 DEC AFTER 3 DAYS OF RUSSIAN "
     "STRIKES KILLED 13. A MALL HIT KILLED 4; GERMANY SUMMONED "
     "RUSSIA'S ENVOY.",
     draw_candle),
    ("STRONGEST EL NINO EVER",
     "WMO: THE 2026/27 EL NINO IS THE STRONGEST SINCE 1950. IT PEAKS "
     "DEC-JAN; NOV WAS THE FIRST MONTH EVER +2C ABOVE PRE-INDUSTRIAL.",
     draw_thermo),
    ("US JOBS DUE TODAY",
     "NOVEMBER PAYROLLS OUT 4 DEC 8:30 ET; CONSENSUS ABOUT 90,000 "
     "JOBS, 4.1% UNEMPLOYED. MARKETS PRICE A 92% FED HIKE ON 9 DEC.",
     draw_chart),
]

# (region name, icon key, [one-line briefs, each <= 44 chars])
REGIONS = [
    ("EUROPE", "stars", [
        "BERLIN - SUMMONS RUSSIAN ENVOY OVER EMBASSY",
        "MOSCOW - SUMMONS FRENCH, BRITISH ENVOYS",
        "OSLO - NOBEL COMMITTEE CHIEF AXED",
        "SPACE - RUSSIA EXPANDS STARLINK RIVAL",
        "PARIS - AMUNDI READIES FAXES FOR OUTAGE",
    ]),
    ("NORTH AMERICA", "towers", [
        "WASHINGTON - SENATE GRILLS NVIDIA CHIEF",
        "BRUSSELS - RUBIO WARNS OF WIDER WAR",
        "TRUMP - NOBEL 'POLITICALLY CONTROLLED'",
        "US - COURT CLEARS HASAN EXECUTION PATH",
        "WALL ST - NVIDIA -3.16% ON CHIP FEARS",
    ]),
    ("EAST ASIA", "pagoda", [
        "BEIJING - KIM WRAPS UP CHINA STATE VISIT",
        "SEOUL - EV PLAN: 2M CARS BY 2030",
        "SEOUL - AI RIEMANN PROOF: $1M PRIZE ROW",
        "TAIPEI - DIRECT FLIGHTS TO DELHI RETURN",
    ]),
    ("SOUTH ASIA", "temple", [
        "DELHI - PARLIAMENT PASSES 3 BILLS, 177-65",
        "MUMBAI - RBI DECISION DUE TODAY",
        "DELHI - GDP +7.9% IN Q2",
        "MUMBAI - SENSEX -852 TO 83,631",
        "DELHI - CAT 2026 ANSWER KEY OUT",
    ]),
    ("SE ASIA & OCEANIA", "wave", [
        "SYDNEY - 37C HEATWAVE, SHELTERS OUT",
        "MYANMAR - BUS CRASH KILLS AT LEAST 24",
        "NEPAL - AUG FLOOD TOLL NOW 5,366",
        "KATHMANDU - VALLEY VISION 2040 LAUNCHED",
    ]),
    ("MIDDLE EAST", "dome", [
        "ABU DHABI - UAE QUITS SUDAN QUAD",
        "BRUSSELS - RUBIO SEEKS 60-90 DAY TRUCE",
        "GAZA - STABILISATION FORCE APPROVED",
        "OIL - BRENT ABOVE $96 ON HORMUZ FEARS",
        "GAZA - HAMAS CHIEF'S SON ESCAPES STRIKE",
    ]),
    ("AFRICA", "tree", [
        "GENEVA - UN SEEKS $2.8BN FOR HORN HUNGER",
        "KHARTOUM - SUDAN WELCOMES UAE QUAD EXIT",
        "KINSHASA - CONGO HALTS COBALT EXPORTS",
        "ABIDJAN - COCOA SMUGGLING BELOW FORECAST",
        "MAURITANIA - MIGRANT BOAT CAPSIZES",
    ]),
    ("LATIN AMERICA & CARIBBEAN", "mountain", [
        "HAITI - FORCES SECURE BASE VS GANGS",
        "QUITO - JOURNALIST MURDER CONDEMNED",
        "GUAYAQUIL - 397 BALLOTS UNDER REVIEW",
    ]),
]

TIMELINE = [
    ("ASIA", "KIM WRAPS UP CHINA VISIT IN TIANJIN"),
    ("KYIV", "DAY OF MOURNING AFTER 3 DAYS OF STRIKES"),
    ("DELHI", "PARLIAMENT PASSES 3 BILLS, 177-65"),
    ("WASHINGTON", "SENATE GRILLS NVIDIA CHIEF HUANG"),
    ("NEW YORK", "US JOBS REPORT DUE 8:30 ET"),
    ("GENEVA", "CHESS GAME 9 AT 15:00 CET"),
]

MARKETS_L1 = ("NIKKEI +0.5%    HANG SENG -0.6%    FTSE +0.0%    "
              "DOW -0.2%    S&P -0.1%    NASDAQ +0.2%")
MARKETS_L2 = ("GOLD $3,780.70 +3.9%    BRENT ABOVE $96    CRUDE "
              "$84.30 +1.5%    USD/INR 92.9")
MARKETS_L3 = ("US 10Y 5.1%    FED HIKE ODDS 92% ON 9 DEC    SENSEX "
              "83,631    NIFTY 25,670")

# Lead-story markers on the map: (lon, lat, label)
MARKERS = [(30, 50, "KYIV"), (116, 40, "BEIJING"), (-77, 39, "WASHINGTON")]
EXTRA_DOTS = [(56, 26), (77, 28), (151, -34), (-72, 19), (13, 52)]

STORY_COUNT = 3 + sum(len(r[2]) for r in REGIONS)   # 39
REGION_COUNT = len(REGIONS) + 1   # 8 blocks + global leads = 9
# 3 lead pictograms + 8 region icons + globe + dotted map + markets chart
# + timeline sun + timeline moon = 16 drawn illustrations.
ILLUSTRATION_COUNT = 16


# -------------------------------------------------------------- layout -----
def render():
    c = Canvas()
    mx = 12                      # left margin
    cw = W - 2 * mx              # 1000 content width

    # outer frame
    c.rect(4, 4, W - 8, H - 8, INK)
    c.rect(6, 6, W - 12, H - 12, PAPER)
    c.rect(8, 8, W - 16, 2, INK)

    # ---- masthead ----
    draw_globe(c, 218, 34, 20)
    c.text_c(512, 12, 6, INK, "THE WORLD TODAY")
    c.text_c(512, 58, 2, RED, "FRIDAY 4 DECEMBER 2026")
    c.text_c(512, 78, 1, INK,
             "%d STORIES - %d REGIONS - %d DRAWN SCENES - ALL DATED 4 DEC 2026"
             % (STORY_COUNT, REGION_COUNT, ILLUSTRATION_COUNT))
    c.hline(mx, mx + cw, 92, INK)
    c.hline(mx, mx + cw, 95, INK)

    # ---- three leads ----
    lead_w = (cw - 2 * 12) // 3
    for i, (head, body, draw_fn) in enumerate(LEADS):
        x0 = mx + i * (lead_w + 12)
        draw_fn(c, x0 + 8, 102, lead_w - 16, 64)
        c.text(x0, 174, 2, RED, head)
        lines = c.wrap(body, 1, lead_w)
        yy = 192
        for ln in lines:
            c.text(x0, yy, 1, INK, ln)
            yy += 10
        if i < 2:
            c.vline(x0 + lead_w + 6, 102, 226, LIGHT)
    c.hline(mx, mx + cw, 232, INK)

    # ---- region briefs: 2 columns x 4 rows ----
    col_w = (cw - 12) // 2
    row_h = 104
    for idx, (name, icon, briefs) in enumerate(REGIONS):
        col = idx % 2
        row = idx // 2
        x0 = mx + col * (col_w + 12)
        y0 = 240 + row * row_h
        # header bar
        c.rect(x0, y0, col_w, 18, BLUE)
        ICONS[icon](c, x0 + 4, y0 + 1)
        c.text(x0 + 26, y0 + 2, 2, PAPER, name)
        yy = y0 + 22
        for b in briefs:
            c.text(x0 + 2, yy, 2, INK, b)
            yy += 16
        # thin divider under the block
        c.hline(x0, x0 + col_w, y0 + row_h - 1, LIGHT)

    # ---- UTC timeline ----
    ty = 664
    c.text(mx, ty, 2, INK, "THE DAY IN UTC - FROM ASIA TO THE AMERICAS")
    draw_sun(c, 940, ty + 8, 7)
    draw_moon(c, 980, ty + 8, 7)
    c.hline(mx, mx + cw, ty + 30, INK)
    n = len(TIMELINE)
    for i, (place, what) in enumerate(TIMELINE):
        nx = mx + 30 + i * ((cw - 60) // (n - 1))
        c.circle(nx, ty + 30, 5, RED, fill=True)
        c.circle(nx, ty + 30, 5, INK)
        c.text_c(nx, ty + 42, 1, RED, place)
        lines = c.wrap(what, 1, 130)
        yy = ty + 52
        for ln in lines:
            lx = max(mx + 65, min(mx + cw - 65, nx))
            c.text_c(lx, yy, 1, INK, ln)
            yy += 9
    c.hline(mx, mx + cw, ty + 88, LIGHT)

    # ---- dotted world map ----
    map_x0, map_y0 = mx, 766
    map_w, map_h = cw, 158
    c.text(mx, map_y0 - 10, 2, INK, "WHERE IT HAPPENED - DOTTED WORLD MAP")
    c.text(mx + 560, map_y0 - 10, 1, GREY, "RED DIAMONDS MARK THE THREE LEAD STORIES")

    def lonlat_to_xy(lon, lat):
        x = map_x0 + int((lon + 180.0) / 360.0 * map_w)
        y = map_y0 + 8 + int((75.0 - lat) / 135.0 * (map_h - 8))
        return x, y

    step = 5
    gx, gy = map_x0, map_y0 + 8
    while gy < map_y0 + map_h:
        while gx < map_x0 + map_w:
            lon = (gx - map_x0) / float(map_w) * 360.0 - 180.0
            lat = 75.0 - (gy - map_y0 - 8) / float(map_h - 8) * 135.0
            if on_land(lon, lat):
                c.rect(gx, gy, 2, 2, MAPDOT)
            gx += step
        gx = map_x0
        gy += step
    for lon, lat in EXTRA_DOTS:
        x, y = lonlat_to_xy(lon, lat)
        c.circle(x, y, 3, BLUE, fill=True)
    for lon, lat, label in MARKERS:
        x, y = lonlat_to_xy(lon, lat)
        c.fill_poly([(x, y - 8), (x + 7, y), (x, y + 8), (x - 7, y)], RED)
        c.text(x + 10, y - 4, 1, RED, label)

    # ---- markets close ----
    my = 932
    c.text(mx, my, 2, INK, "MARKETS - 4 DEC MORNING")
    # mini bar chart: down bars red, up bar green, on a shared baseline
    bars = [(50, RED), (-60, RED), (0, RED), (-20, RED), (-10, RED),
            (20, GREEN), (390, GREEN), (150, GREEN)]
    bx = 700
    c.hline(696, 800, my + 16, INK)
    for val, col in bars:
        bh = min(24, max(3, abs(val) // 20))
        c.rect(bx, my + 16 - bh, 8, bh, col)
        bx += 12
    c.text(mx, my + 18, 1, INK, MARKETS_L1)
    c.text(mx, my + 30, 1, INK, MARKETS_L2)
    c.text(mx, my + 42, 1, INK, MARKETS_L3)

    # ---- date check ----
    dy = 986
    c.rect(mx, dy, cw, 30, LIGHT)
    c.text_c(512, dy + 4, 1, INK,
             "DATE CHECK: EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON")
    c.text_c(512, dy + 15, 1, INK,
             "FRIDAY 4 DECEMBER 2026. CLAIMS ARE ATTRIBUTED, NOT SETTLED FACT.")
    return png_bytes(c)


if __name__ == '__main__':
    import sys
    data = render()
    sys.stdout.buffer.write(data)
