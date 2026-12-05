#!/usr/bin/env python3
"""The World in One Day - 4 December 2026.

Dense 50-story newspaper broadsheet, rendered with the Python standard
library only. No network access, no external files, no third-party
packages. The PNG encoder and the bitmap font are implemented here from
scratch, so running this file twice produces byte-identical output.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (245, 241, 232)
INK = (26, 26, 26)
ACCENT = (139, 26, 26)
GREY = (110, 105, 95)
SEA = (46, 84, 110)
SEA_LIGHT = (90, 130, 160)
SAND = (214, 196, 160)
SHIP = (60, 60, 66)
SMOKE = (120, 118, 112)
TAG_BG = (232, 222, 205)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit integer, bit 4
# is the leftmost pixel. Only uppercase letters, digits and common
# punctuation are needed: all image text is set in capitals.
# ---------------------------------------------------------------------------

FONT = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    "-": (0, 0, 0, 0b01110, 0, 0, 0),
    ":": (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "!": (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": (0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0, 0b00100),
    "&": (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "%": (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "+": (0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0),
    "=": (0, 0, 0b11111, 0, 0b11111, 0, 0),
    "$": (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    '"': (0b01010, 0b01010, 0, 0, 0, 0, 0),
    "*": (0, 0b10101, 0b01110, 0b10101, 0, 0, 0),
    "#": (0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010),
    "<": (0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010),
    ">": (0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000),
    "_": (0, 0, 0, 0, 0, 0, 0b11111),
    "[": (0b01110, 0b01000, 0b01000, 0b01000, 0b01000, 0b01000, 0b01110),
    "]": (0b01110, 0b00010, 0b00010, 0b00010, 0b00010, 0b00010, 0b01110),
}

CHAR_W = 5
CHAR_H = 7


def text_width(text, scale):
    """Pixel width of text at the given scale (1px gap between glyphs)."""
    if not text:
        return 0
    return len(text) * (CHAR_W + 1) * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            # A single over-long word is split by characters.
            while text_width(word, scale) > max_width and len(word) > 1:
                take = max(1, max_width // ((CHAR_W + 1) * scale))
                lines.append(word[:take])
                word = word[take:]
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# Canvas: a flat RGB bytearray with simple drawing primitives.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = color[0]
            self.pixels[i + 1] = color[1]
            self.pixels[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, thickness=1):
        self.fill_rect(x, y, w, thickness, color)
        self.fill_rect(x, y + h - thickness, w, thickness, color)
        self.fill_rect(x, y, thickness, h, color)
        self.fill_rect(x + w - thickness, y, thickness, h, color)

    def hline(self, x, y, length, color, thickness=1):
        self.fill_rect(x, y, length, thickness, color)

    def vline(self, x, y, length, color, thickness=1):
        self.fill_rect(x, y, thickness, length, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d2 <= r * r:
                        self.set_pixel(xx, yy, color)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set_pixel(xx, yy, color)

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()  # the bitmap font only defines capitals
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(CHAR_W):
                    if bits & (1 << (CHAR_W - 1 - col)):
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, color)
            cx += (CHAR_W + 1) * scale

    def draw_text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


# ---------------------------------------------------------------------------
# Minimal PNG writer: truecolour, filter 0, zlib level 9.
# ---------------------------------------------------------------------------

def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(
        ">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The 50 stories, in rank order. Lead story first, then 49 tiles.
# Each tile: (region tag, headline, one-line summary).
# Claims that could not be independently verified keep "says/claims"
# framing. Bitcoin is worded intraday only - no closing price exists.
# ---------------------------------------------------------------------------

LEAD = (
    "THREE TANKERS HIT MINES IN HORMUZ, IRGC SAYS",
    "Iran's Revolutionary Guard Navy claims three oil tankers struck "
    "mines in the Strait of Hormuz, causing explosions and fires. "
    "The claim could not be independently verified; US Central Command "
    "says the shipping lanes remain free of mines.",
)

STORIES = [
    ("RUSSIA", "SAROV BLAST KILLS 5",
     "Explosion at nuclear research centre; no radiation leak, officials say"),
    ("USA", "BOLTON JAILED 6 MONTHS",
     "Ex-Trump adviser sentenced over classified diary entries"),
    ("USA", "TRUMP SIGNS 63 PARDONS",
     "Clemency batch tops his first-term total, AP says"),
    ("CULTURE", "BILLIE HOLIDAY PARDONED",
     "Jazz legend pardoned 80 years after drug conviction"),
    ("MARKETS", "US JOBS FALL 6,000",
     "November payrolls shrink; jobless rate dips to 4%"),
    ("MARKETS", "NVIDIA SLIDES 7%",
     "Shares fall as quarterly filing is delayed"),
    ("TECH", "TRUMP BACKS HUANG",
     "Defends Nvidia chief after Senate grilling on chips"),
    ("TECH", "TSMC ADDS $100BN IN US",
     "Chip giant expands Phoenix campus; Trump attends"),
    ("WORLD", "LAGARDE TO LEAD WEF",
     "Outgoing ECB chief elected World Economic Forum chair"),
    ("RUSSIA", "PUTIN TO SKIP G20",
     "Lavrov to lead Russia at Florida summit, Trump says"),
    ("ASIA", "PAPUA TOLL RISES TO 62",
     "Riots kill dozens; 11,000 evacuated, police say"),
    ("EUROPE", "SHADOW FLEET CRACKDOWN",
     "40 nations in Paris vow tougher sanctions, boardings"),
    ("MIDEAST", "LEBANON 'DAY OF RAGE'",
     "Hezbollah sit-ins protest cabinet weapons decision"),
    ("MIDEAST", "ISRAEL STRIKES IN SYRIA",
     "Military says it hit six armed suspects near border"),
    ("MIDEAST", "GAZA FLOODS WORSEN",
     "Rain swamps tents, wards; meningitis cases surge"),
    ("MIDEAST", "EISENKOT TALKS GO ON",
     "Opposition leader still trying to form government"),
    ("EUROPE", "EU PAYS 1.79BN EURO",
     "Ukraine defence funds for drones, air defence"),
    ("UKRAINE", "KYIV HIT AGAIN",
     "Ukraine claims gains in Operation Whale; unverified"),
    ("EUROPE", "RUSSIA BUILDS NEAR FINLAND",
     "Satellite images show military sites expanding"),
    ("EUROPE", "UK, FRANCE REJECT FAKE CALL",
     "Call Burnham-Macron transcript 'a new low'"),
    ("USA", "JUDGE BLOCKS GIANT ARCH",
     "Second court halts Trump's 250-foot arch plan"),
    ("USA", "DEMOCRAT FLIPS MN-1",
     "Jake Johnson wins recount by 317 votes"),
    ("USA", "COURT WON'T STOP EXECUTION",
     "Supreme Court declines Hasan Fort Hood case"),
    ("WORLD", "OECD LIFTS GROWTH FORECAST",
     "2026 outlook raised to 3.2% from 2.9%"),
    ("MARKETS", "BITCOIN BELOW $50,000",
     "Falls intraday to about $48,900, first since Aug 2024"),
    ("EUROPE", "EU DUTIES ON CHINA TYRES",
     "Anti-subsidy tariffs hit tyres, thermal paper"),
    ("LATAM", "CUBA CONDEMNS LEAFLET PLANE",
     "Havana calls flight an airspace violation"),
    ("LATAM", "GONZALEZ RETURNS HOME",
     "Venezuela opposition leader back after 2 years exile"),
    ("LATAM", "MERCOSUR SPLIT IN MONTEVIDEO",
     "Lula, Milei clash over trade deals"),
    ("ASIA", "ABBY CHOI VERDICT",
     "Ex-husband, in-laws get life for murder"),
    ("EUROPE", "GIRL DIES IN CHANNEL",
     "Child dies in small-boat crossing attempt"),
    ("EUROPE", "UK PENSION SITES RESTORED",
     "Websites back online after cyberattack"),
    ("ASIA", "WOOLWORTHS DATA BREACH",
     "Hackers hit database of about 14m records"),
    ("AFRICA", "SOMALIA CHOLERA SURGE",
     "Weekly cases hit highest level of 2026"),
    ("ASIA", "VIETNAM FLOOD EMERGENCY",
     "Quang Ngai declares emergency after landslides"),
    ("ASIA", "JAPAN BIRTHS RISE",
     "First-half births up for first time in a decade"),
    ("SPORT", "CHIEFS BEAT RAMS 17-10",
     "Kansas City ends Rams' five-game win streak"),
    ("SPORT", "THOMPSON PASSES ALLEN",
     "Klay third on NBA career three-point list"),
    ("SPORT", "CAVS END SKID 116-104",
     "Allen, Mitchell star in win over Bulls"),
    ("SPORT", "SPURS DRAW FULHAM 1-1",
     "Bergvall earns Tottenham a point at home"),
    ("SPORT", "RANGERS ROUT SHARKS 10-3",
     "New York scores 10 for first time since 1998"),
    ("MARKETS", "WALL ST GOES ALL-NIGHT",
     "Round-the-clock share trading to launch"),
    ("TECH", "STARLINK MEETS INDIA NORMS",
     "Musk firm clears security rules amid rivalry"),
    ("AFRICA", "BOTSWANA STAR WORLD TOUR",
     "Famous diamond to tour before cut, auction"),
    ("EUROPE", "FRANCE POVERTY AT RECORD",
     "5.6m people in poverty, data shows"),
    ("USA", "CALIFORNIA STORM KILLS 3",
     "Floods hit Tijuana; border crossing shut briefly"),
    ("LATAM", "HAITI BASE SECURED",
     "Haiti, El Salvador forces retake gang-held site"),
    ("AFRICA", "NIGERIA FIBRE BUILD BEGINS",
     "90,000 km network construction starts"),
    ("AFRICA", "GAMBIA VOTES WITH MARBLES",
     "Saturday poll uses marbles in drums"),
]


# ---------------------------------------------------------------------------
# Lead illustration: a flat, drawn strait scene - sea, distant shore,
# three tankers, explosion starbursts and smoke above two of them.
# ---------------------------------------------------------------------------

def draw_ship(c, x, y, w, color):
    hull_h = 12
    c.fill_rect(x, y, w, hull_h, color)
    c.fill_rect(x + w // 6, y - 10, w // 2, 10, color)
    c.fill_rect(x + w // 6 + 4, y - 18, 6, 8, color)
    c.fill_rect(x + w // 2 + 8, y - 16, 4, 6, color)
    c.fill_rect(x + w // 2 + 8, y - 22, 10, 6, color)


def draw_burst(c, cx, cy, r, color):
    for k in range(8):
        ang = k * 3.14159265 / 4.0
        x2 = int(cx + r * _cos(ang))
        y2 = int(cy + r * _sin(ang))
        c.line(cx, cy, x2, y2, color)
        x3 = int(cx + (r * 0.55) * _cos(ang + 0.4))
        y3 = int(cy + (r * 0.55) * _sin(ang + 0.4))
        c.line(cx, cy, x3, y3, color)
    c.circle(cx, cy, max(2, r // 4), color)


def _cos(a):
    # Cosine via a short Taylor series, enough for starburst angles.
    a = a % 6.283185307179586
    if a > 3.141592653589793:
        a -= 6.283185307179586
    return 1 - a * a / 2 + a ** 4 / 24 - a ** 6 / 720


def _sin(a):
    return _cos(a - 1.5707963267948966)


def draw_lead_art(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SEA)
    # Distant shore and sky band.
    c.fill_rect(x, y, w, 22, SAND)
    c.fill_rect(x, y + 22, w, 4, (160, 140, 110))
    # Sun.
    c.circle(x + w - 42, y + 34, 12, (240, 200, 90))
    # Wave lines.
    for i, wy in enumerate((58, 82, 108, 134)):
        c.hline(x + 8 + (i % 2) * 20, y + wy, w - 30 - (i % 2) * 20,
                SEA_LIGHT, 2)
    # Three tankers.
    draw_ship(c, x + 14, y + 96, 74, SHIP)
    draw_ship(c, x + 108, y + 104, 74, SHIP)
    draw_ship(c, x + 202, y + 92, 66, SHIP)
    # Explosion bursts above the first two ships, smoke above the third.
    draw_burst(c, x + 50, y + 62, 26, ACCENT)
    draw_burst(c, x + 146, y + 70, 22, ACCENT)
    c.circle(x + 236, y + 66, 9, SMOKE)
    c.circle(x + 246, y + 58, 7, SMOKE)
    c.circle(x + 228, y + 56, 6, SMOKE)
    # Red frame corners.
    c.rect(x, y, w, h, ACCENT, 2)


# ---------------------------------------------------------------------------
# Layout.
# ---------------------------------------------------------------------------

MARGIN = 16
GAP = 6


def build():
    c = Canvas(WIDTH, HEIGHT, PAPER)

    # --- Masthead -------------------------------------------------------
    y = 14
    c.draw_text_centered(WIDTH // 2, y, "THE WORLD IN ONE DAY", 5, INK)
    y += 5 * CHAR_H + 8
    c.hline(MARGIN, y, WIDTH - 2 * MARGIN, ACCENT, 3)
    y += 8
    c.draw_text_centered(WIDTH // 2, y, "FRIDAY 4 DECEMBER 2026", 3, ACCENT)
    y += 3 * CHAR_H + 8
    c.hline(MARGIN, y, WIDTH - 2 * MARGIN, INK, 2)
    y += 10

    # --- Lead panel -----------------------------------------------------
    lead_h = 186
    lead_y = y
    c.rect(MARGIN, lead_y, WIDTH - 2 * MARGIN, lead_h, ACCENT, 3)
    art_w = 300
    art_x = MARGIN + 8
    art_y = lead_y + 8
    draw_lead_art(c, art_x, art_y, art_w, lead_h - 16)
    tx = art_x + art_w + 16
    tw = WIDTH - MARGIN - 8 - tx
    ty = lead_y + 12
    c.fill_rect(tx, ty, 148, 14, ACCENT)
    c.draw_text(tx + 4, ty + 3, "LEAD STORY", 1, PAPER)
    c.draw_text(tx + 158, ty + 3, "UNVERIFIED CLAIM", 1, ACCENT)
    ty += 22
    for line in wrap_text(LEAD[0], tw, 3):
        c.draw_text(tx, ty, line, 3, INK)
        ty += 3 * CHAR_H + 2
    ty += 4
    for line in wrap_text(LEAD[1], tw, 2):
        c.draw_text(tx, ty, line, 2, (60, 58, 52))
        ty += 2 * CHAR_H + 3

    # --- Grid of 49 tiles, 7 columns x 7 rows ---------------------------
    grid_y = lead_y + lead_h + 10
    grid_h = HEIGHT - MARGIN - grid_y
    cols, rows = 7, 7
    tile_w = (WIDTH - 2 * MARGIN - (cols - 1) * GAP) // cols
    tile_h = (grid_h - (rows - 1) * GAP) // rows

    for idx, (tag, headline, summary) in enumerate(STORIES):
        r, col = divmod(idx, cols)
        x = MARGIN + col * (tile_w + GAP)
        yy = grid_y + r * (tile_h + GAP)
        c.fill_rect(x, yy, tile_w, tile_h, (255, 255, 255))
        c.rect(x, yy, tile_w, tile_h, (200, 192, 175), 1)
        # Region tag strip.
        c.fill_rect(x + 1, yy + 1, tile_w - 2, 13, TAG_BG)
        c.draw_text(x + 5, yy + 4, tag, 1, ACCENT)
        # Headline, up to 3 lines at scale 2.
        hy = yy + 18
        inner = tile_w - 10
        hlines = wrap_text(headline, inner, 2)[:3]
        for line in hlines:
            c.draw_text(x + 5, hy, line, 2, INK)
            hy += 2 * CHAR_H + 1
        # Summary, up to 3 lines at scale 1.
        sy = hy + 1
        for line in wrap_text(summary, inner, 1)[:3]:
            c.draw_text(x + 5, sy, line, 1, (70, 68, 62))
            sy += CHAR_H + 1

    # Footer.
    c.draw_text_centered(
        WIDTH // 2, HEIGHT - MARGIN + 2,
        "50 STORIES - ONE DAY - 4 DECEMBER 2026", 1, GREY)
    return c


def main():
    os.makedirs("/output", exist_ok=True)
    canvas = build()
    size = write_png(canvas, "/output/entry.png")
    print("wrote /output/entry.png (%d bytes)" % size)


if __name__ == "__main__":
    main()
