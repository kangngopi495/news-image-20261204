# make_image.py — draws the one-page broadsheet for news-image-20261204.
# Pure Python standard library only. No network access. Deterministic output.
# Written from scratch for this entry: a hand-built 5x7 bitmap font, a small
# pixel canvas, geometric pictograms, a dotted world map, and a PNG writer.

import math
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font -----
# A 5x7 bitmap font designed for this entry. All image text is upper-case;
# only capitals, digits and the punctuation the stories actually use are
# defined. Each glyph is 7 rows of 5 cells ('#' = ink).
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
INK = (24, 24, 28)
RED = (178, 34, 34)
BLUE = (31, 68, 140)
GREEN = (34, 120, 60)
GOLD = (201, 162, 39)
GREY = (120, 116, 108)
LIGHT = (214, 206, 190)
MAPDOT = (96, 110, 130)

# -------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self):
        self.w, self.h = W, H
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def rect(self, x, y, w, h, rgb):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, rgb)

    def hline(self, x0, x1, y, rgb):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, rgb)

    def vline(self, x, y0, y1, rgb):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, rgb)

    def line(self, x0, y0, x1, y1, rgb):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, t, rgb):
        for ox in range(-(t // 2), t // 2 + 1):
            for oy in range(-(t // 2), t // 2 + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, rgb)

    def circle(self, cx, cy, r, rgb, fill=False):
        for dy in range(-r, r + 1):
            dx = int(r * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(r * r))))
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

def draw_candle(c, x, y, w, h):
    """A lit candle for Kyiv's day of mourning: flame, candle, base."""
    cx = x + w // 2
    # flame (outer orange, inner gold)
    c.fill_poly([(cx, y + 2), (cx + 7, y + 16), (cx, y + 22),
                 (cx - 7, y + 16)], (230, 120, 30))
    c.fill_poly([(cx, y + 10), (cx + 3, y + 18), (cx, y + 21),
                 (cx - 3, y + 18)], GOLD)
    # wick + candle body
    c.rect(cx - 1, y + 22, 2, 4, INK)
    c.rect(cx - 10, y + 26, 20, 28, PAPER)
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
    c.rect(cx - 5, y + 8, 2, 44, INK)
    c.rect(cx + 3, y + 8, 2, 44, INK)
    c.rect(cx - 5, y + 8, 10, 2, INK)
    # mercury column + bursting top
    c.rect(cx - 2, y + 22, 4, 30, RED)
    c.fill_poly([(cx - 2, y + 22), (cx + 2, y + 22), (cx + 6, y + 12),
                 (cx, y + 4), (cx - 6, y + 12)], RED)
    # heat waves either side
    for dx in (-22, 22):
        c.line(cx + dx, y + 14, cx + dx + 6, y + 22, GOLD)
        c.line(cx + dx + 6, y + 22, cx + dx, y + 30, GOLD)
    # scale ticks
    for i in range(4):
        c.hline(cx + 6, cx + 12, y + 18 + i * 10, INK)
    c.hline(x, x + w, y + 63, INK)


def draw_chart(c, x, y, w, h):
    """Jobs bars climbing, with a rising arrow: the US payrolls report."""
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
    """Small wireframe globe for the masthead."""
    c.circle(x, y, r, BLUE)
    c.circle(x, y, r - 5, BLUE)
    c.hline(x - r, x + r, y, BLUE)
    c.vline(x, y - r, y + r, BLUE)
    # latitude arcs suggested by two short chords
    c.hline(x - r + 6, x + r - 6, y - r + 7, BLUE)
    c.hline(x - r + 6, x + r - 6, y + r - 7, BLUE)


def draw_sun(c, x, y, r):
    c.circle(x, y, r, GOLD, fill=True)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        c.line(x + int((r + 2) * math.cos(rad)), y + int((r + 2) * math.sin(rad)),
               x + int((r + 6) * math.cos(rad)), y + int((r + 6) * math.sin(rad)),
               GOLD)


def draw_moon(c, x, y, r):
    c.circle(x, y, r, GOLD, fill=True)
    c.circle(x + 4, y - 2, r - 1, PAPER, fill=True)


# --------------------------------------------------------- region icons ----
# Tiny 16x16 marks drawn in the region header bars.
def icon_stars(c, x, y):
    for dx, dy in [(2, 2), (10, 4), (6, 10), (12, 12), (1, 12)]:
        c.rect(x + dx, y + dy, 2, 2, GOLD)


def icon_towers(c, x, y):
    c.rect(x + 1, y + 4, 4, 12, PAPER)
    c.rect(x + 7, y + 1, 4, 15, PAPER)
    c.rect(x + 12, y + 7, 3, 9, PAPER)


def icon_pagoda(c, x, y):
    c.rect(x + 2, y + 2, 12, 2, PAPER)
    c.rect(x + 4, y + 6, 8, 2, PAPER)
    c.rect(x + 6, y + 10, 4, 6, PAPER)


def icon_temple(c, x, y):
    c.fill_poly([(x + 8, y + 1), (x + 15, y + 7), (x + 1, y + 7)], PAPER)
    c.rect(x + 3, y + 8, 2, 8, PAPER)
    c.rect(x + 7, y + 8, 2, 8, PAPER)
    c.rect(x + 11, y + 8, 2, 8, PAPER)


def icon_wave(c, x, y):
    for i in range(3):
        c.hline(x + i * 2, x + 12 - i * 2, y + 4 + i * 4, PAPER)


def icon_dome(c, x, y):
    c.fill_poly([(x + 2, y + 10), (x + 2, y + 6), (x + 8, y + 1),
                 (x + 14, y + 6), (x + 14, y + 10)], PAPER)
    c.rect(x + 1, y + 11, 14, 5, PAPER)


def icon_tree(c, x, y):
    c.fill_poly([(x + 8, y + 1), (x + 13, y + 9), (x + 3, y + 9)], GREEN)
    c.rect(x + 7, y + 10, 2, 6, GOLD)


def icon_mountain(c, x, y):
    c.fill_poly([(x + 1, y + 15), (x + 6, y + 4), (x + 11, y + 15)], PAPER)
    c.fill_poly([(x + 8, y + 15), (x + 12, y + 7), (x + 15, y + 15)], GREY)


ICONS = {
    "stars": icon_stars, "towers": icon_towers, "pagoda": icon_pagoda,
    "temple": icon_temple, "wave": icon_wave, "dome": icon_dome,
    "tree": icon_tree, "mountain": icon_mountain,
}

# ------------------------------------------------------------ world map ----
# Coarse land boxes (lon_min, lon_max, lat_min, lat_max). Blocky but the
# continents read clearly as a dotted map.
LAND = [
    (-168, -125, 48, 70), (-125, -95, 30, 60), (-95, -68, 25, 50),
    (-125, -110, 15, 32), (-95, -80, 15, 30), (-105, -85, 30, 48),
    (-80, -70, 7, 12), (-80, -35, -35, 5), (-70, -40, -55, -20),
    (-10, 30, 36, 60), (5, 40, 58, 70), (-10, 5, 43, 58),
    (30, 45, 36, 42), (-18, 35, 5, 35), (10, 50, -10, 5),
    (12, 35, -35, -10), (35, 50, -5, 30), (40, 60, 25, 42),
    (60, 75, 23, 37), (68, 90, 8, 30), (78, 100, 5, 28),
    (95, 105, 5, 20), (100, 108, 8, 20), (100, 120, 20, 40),
    (105, 135, 35, 55), (120, 142, 30, 45), (130, 145, 42, 60),
    (135, 160, 50, 70), (160, 180, 60, 70), (142, 150, 40, 50),
    (113, 130, -35, -12), (130, 154, -40, -10), (140, 150, -38, -25),
]


def on_land(lon, lat):
    for lo0, lo1, la0, la1 in LAND:
        if lo0 <= lon <= lo1 and la0 <= lat <= la1:
            return True
    return False


# ------------------------------------------------------------ the stories ---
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
     "JOBS, 4.1% JOBLESS. MARKETS PRICE A 92% FED HIKE ON 9 DEC.",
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
    draw_globe(c, 150, 34, 20)
    c.text_c(512, 10, 5, INK, "THE WORLD TODAY")
    c.text_c(512, 54, 2, RED, "FRIDAY 4 DECEMBER 2026")
    c.text_c(512, 74, 1, INK,
             "%d STORIES - %d REGIONS - %d DRAWN SCENES - ALL DATED 4 DEC 2026"
             % (STORY_COUNT, REGION_COUNT, ILLUSTRATION_COUNT))
    c.hline(mx, mx + cw, 90, INK)
    c.hline(mx, mx + cw, 93, INK)

    # ---- three leads ----
    lead_w = (cw - 2 * 12) // 3
    for i, (head, body, draw_fn) in enumerate(LEADS):
        x0 = mx + i * (lead_w + 12)
        draw_fn(c, x0 + 8, 100, lead_w - 16, 64)
        c.text(x0, 168, 2, RED, head)
        lines = c.wrap(body, 1, lead_w)
        yy = 186
        for ln in lines:
            c.text(x0, yy, 1, INK, ln)
            yy += 10
        if i < 2:
            c.vline(x0 + lead_w + 6, 100, 228, LIGHT)
    c.hline(mx, mx + cw, 236, INK)

    # ---- region briefs: 2 columns x 4 rows ----
    col_w = (cw - 12) // 2
    row_h = 102
    for idx, (name, icon, briefs) in enumerate(REGIONS):
        col = idx % 2
        row = idx // 2
        x0 = mx + col * (col_w + 12)
        y0 = 244 + row * row_h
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
    ty = 660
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
    map_x0, map_y0 = mx, 760
    map_w, map_h = cw, 140
    c.text(mx, map_y0 - 10, 2, INK, "WHERE IT HAPPENED - DOTTED WORLD MAP")
    c.text(mx + 560, map_y0 - 10, 1, GREY,
           "RED DIAMONDS MARK THE THREE LEAD STORIES")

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
        # paper backing so map dots never show through the label
        c.rect(x + 10, y - 4, c.text_w(1, label) + 4, 8, PAPER)
        c.text(x + 12, y - 4, 1, RED, label)

    # ---- markets strip ----
    my = 918
    c.text(mx, my, 2, INK, "MARKETS - 4 DEC MORNING")
    # mini bar chart: small moves red, gold surge green, on a baseline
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
    dy = 984
    c.rect(mx, dy, cw, 28, LIGHT)
    c.text_c(512, dy + 4, 1, INK,
             "DATE CHECK: EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON")
    c.text_c(512, dy + 15, 1, INK,
             "FRIDAY 4 DECEMBER 2026. CLAIMS ARE ATTRIBUTED, NOT SETTLED FACT.")
    return png_bytes(c)


if __name__ == '__main__':
    import sys
    data = render()
    sys.stdout.buffer.write(data)
