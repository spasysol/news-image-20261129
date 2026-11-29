#!/usr/bin/env python3
"""news-image-20261129: draws one newspaper-style image summing up the
world news of Sunday 29 November 2026 and writes it to /output/entry.png.

Pure Python standard library only. The news is baked in as constants
(no network at runtime). Own PNG writer (zlib) and own 5x7 bitmap font.
"""
import os
import struct
import zlib

W, H = 1024, 768

# ---------------------------------------------------------------- font
# 5x7 bitmap font, all-caps newspaper style. Each glyph is 7 rows of 5.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ")": ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01110", "10001", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "01010", "01110", "11111", "01110", "01010", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}
BLANK = ("00000",) * 7


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_width, scale):
    """Greedy word wrap; returns list of lines fitting max_width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(i + (x1 - x0) * 3)] = color * (x1 - x0)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def frame(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(-r, r + 1):
            dx = int((r * r - yy * yy) ** 0.5)
            for xx in range(-dx, dx + 1):
                self.set(cx + xx, cy + yy, color)

    def ring(self, cx, cy, r, color, t=1):
        for yy in range(-r, r + 1):
            for xx in range(-r, r + 1):
                d = (xx * xx + yy * yy) ** 0.5
                if r - t < d <= r:
                    self.set(cx + xx, cy + yy, color)

    def text(self, s, x, y, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)


# ---------------------------------------------------------------- png
def png_bytes(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

def truncate_words(s, max_width, scale):
    """Cut s at a word boundary so it fits max_width px; add ... if cut."""
    if text_width(s, scale) <= max_width:
        return s
    words = s.split(" ")
    out = ""
    for word in words:
        trial = word if not out else out + " " + word
        if text_width(trial + "...", scale) <= max_width:
            out = trial
        else:
            break
    return out + "..." if out else s[:12] + "..."


# ---------------------------------------------------------------- palette
PAPER = bytes((247, 243, 232))
INK = bytes((20, 20, 20))
NAVY = bytes((18, 33, 61))
NAVY2 = bytes((30, 52, 88))
RED = bytes((178, 34, 34))
BLUE = bytes((29, 78, 137))
TEAL = bytes((14, 124, 107))
GOLD = bytes((176, 120, 31))
GREY = bytes((110, 108, 100))
LIGHT = bytes((255, 255, 255))
RULE = bytes((190, 184, 170))
SOFT = bytes((232, 226, 210))

# ---------------------------------------------------------------- the news
# Every item happened, or was first reported, on Sunday 29 November 2026.
HERO = [
    ("TAIWAN", RED,
     "KMT WINS LOCAL POLLS, NUCLEAR VOTE PASSES",
     "Opposition KMT takes 11 of 22 mayor and county posts. Nuclear "
     "referendum passes 62%: 7.43m YES, 4.56m NO."),
    ("SPAIN", BLUE,
     "SPAIN VOTES TODAY IN SNAP ELECTION",
     "38.7m voters, 350 Congress seats, polls 09:00-20:00 CET. PP 32%, "
     "Socialists 31%, Vox 17% in final polls."),
    ("USA / RUSSIA", TEAL,
     "TRUMP: I URGED PUTIN TO HALT ATTACKS",
     "Trump says he asked Putin in China last week to pull back military "
     "action in Europe. 3 Russian missiles landed in Poland."),
]

TIMELINE = [
    ("00:10", "ECUADOR", "El Nino floods kill 34, red alert declared"),
    ("00:10", "MEXICO", "Albanese in Mexico; Costa Rica barred her"),
    ("01:11", "RUSSIA", "Moscow: 1,246 Ukrainian drones shot down"),
    ("02:10", "IRAN", "US naval blockade pushes economy toward crisis"),
    ("09:00", "SPAIN", "Polls open in snap general election"),
    ("16:30", "LONDON", "Arsenal host Man City at the Emirates"),
    ("20:00", "SPAIN", "Polls close; count begins in snap election"),
]

COLUMNS = [
    ("EUROPE", BLUE, [
        ("UKRAINE HITS MOSCOW WITH 460+ DRONES",
         "Overnight raid shuts Moscow airports."),
        ("POLAND: 3 RUSSIAN MISSILES LANDED",
         "Cruise missiles struck NATO member Poland."),
        ("NETANYAHU UNITY DEAL STALLS",
         "Agrees to serve second to Eisenkot in unity govt."),
        ("TURKEY SILENCES OPPOSITION TV",
         "Pro-opposition channel dismantled, owner says."),
        ("GREEK PRESIDENT IN ISTANBUL",
         "Visits for Orthodox patriarchate feast."),
        ("KATE: MOUNTAINS AND CANCER",
         "Princess Kate climbs mountains in new film."),
        ("DAVIS CUP: SPAIN INTO FINAL",
         "Spain beat Britain 2-0; Alcaraz wins 6-2, 6-1."),
        ("ARGENTINA LOSES SEA LION BID",
         "Tribunal 18-3 rejects halt to Falklands oil."),
    ]),
    ("MIDDLE EAST & ASIA", RED, [
        ("HORMUZ: 2 MORE TANKERS HIT MINES",
         "IRGC Navy: tankers exploded near Khasab port."),
        ("IRAN SHOOTS DOWN DRONE",
         "Military says it downed enemy drone near Hormuz."),
        ("KUWAIT: 2 ITALIANS KILLED",
         "Debris from intercepted drones hits military site."),
        ("GAZA: FUNERALS FOR MSF STAFF",
         "Two watchmen buried; 17 MSF staff now killed."),
        ("KUNAR SCHOOL BLAST: 10 DEAD",
         "Depot blast wounds 110, mostly children."),
        ("KARACHI COLLAPSE: TOLL 11",
         "Three more bodies found in six-storey building."),
        ("SUDAN ARMY TAKES SAMSOUR",
         "Seizes Blue Nile village from RSF and allies."),
        ("YEMEN: CRISIS IGNORED",
         "UN: Yemen faces a huge overlooked crisis."),
    ]),
    ("AMERICAS - TECH - SPORT", TEAL, [
        ("US GDP REVISED UP TO 4.3%",
         "Q3 growth raised from 3.4%; Trump demands probe."),
        ("SPACEX STARMIND APPROVED",
         "FCC clears up to 1m satellites for orbital AI."),
        ("CLOUD ONE BREACHED",
         "Hackers hit USAF flagship cloud, CyberCom reviews."),
        ("MUSK: SPACEX SHARES FOR KIDS",
         "Two shares for every US child; pledge worth $18bn."),
        ("TRUMP TOKEN HALVES: -50%",
         "World Liberty token loses half its value."),
        ("BLACK FRIDAY: $13.1BN ONLINE",
         "US online spend up 11% to a new record."),
        ("MACY'S 100TH PARADE STEPS OFF",
         "Delayed a day by storm; 100 balloons, 2.5 miles."),
        ("MAN UTD THRASHED 4-0",
         "Brentford win; Fernandes extends deal to 2028."),
    ]),
]

FOOTER_EXTRA = ("ALSO TODAY: UN WARNS HUNGER WILL WORSEN IN 16 HOTSPOTS BY MAY 2027 "
                "- SUDAN, S. SUDAN, SOMALIA, N. NIGERIA, YEMEN WORST HIT")
SOURCES = ("SOURCES: REUTERS - AP - BBC - AL JAZEERA - DW - CNA - SKY SPORTS - "
           "THE GUARDIAN - ALL EVENTS HAPPENED OR WERE FIRST REPORTED 29 NOV 2026")

# ---------------------------------------------------------------- drawing
def draw_header(c):
    c.rect(0, 0, W, 80, NAVY)
    c.rect(0, 80, W, 4, RED)
    c.text("THE WORLD IN ONE DAY", 24, 12, 3, LIGHT)
    c.text("SUNDAY 29 NOVEMBER 2026", 24, 50, 2, bytes((212, 175, 55)))
    c.text("THE DAY'S WORLD NEWS, IN ONE IMAGE", 24, 68, 1, bytes((170, 180, 200)))
    # globe emblem, top right
    gx, gy, gr = 952, 40, 28
    c.ring(gx, gy, gr, LIGHT, 2)
    c.ring(gx, gy, gr - 9, bytes((120, 140, 175)), 1)
    c.vline(gx, gy - gr, 2 * gr, bytes((120, 140, 175)))
    c.hline(gx - gr, gy, 2 * gr, bytes((120, 140, 175)))
    for dx, dy in ((-12, -8), (6, -14), (14, 6), (-6, 12), (0, 2)):
        c.circle(gx + dx, gy + dy, 2, RED)


def draw_hero(c):
    x0, y0, pw, ph, gap = 16, 88, 320, 104, 16
    for i, (tag, color, head, detail) in enumerate(HERO):
        x = x0 + i * (pw + gap)
        c.rect(x, y0, pw, ph, LIGHT)
        c.frame(x, y0, pw, ph, RULE)
        c.rect(x, y0, pw, 5, color)
        c.text(tag, x + 10, y0 + 11, 1, color)
        lines = wrap(head, pw - 20, 2)
        yy = y0 + 26
        for ln in lines[:2]:
            c.text(ln, x + 10, yy, 2, INK)
            yy += 17
        dlines = wrap(detail, pw - 20, 1)
        yy = y0 + 26 + 34 + 2
        for ln in dlines[:3]:
            c.text(ln, x + 10, yy, 1, GREY)
            yy += 10


def draw_timeline(c):
    y0 = 200
    c.text("THE DAY, HOUR BY HOUR", 16, y0, 2, NAVY)
    c.text("29 NOV 2026 - UTC", 700, y0 + 3, 1, GREY)
    line_y = y0 + 36
    c.hline(24, line_y, W - 48, RULE)
    n = len(TIMELINE)
    for i, (t, place, desc) in enumerate(TIMELINE):
        cx = 70 + i * 145
        c.circle(cx, line_y, 6, RED)
        c.ring(cx, line_y, 6, LIGHT, 1)
        c.text_center(t, cx, line_y - 14, 1, RED)
        c.text_center(place, cx, line_y + 10, 1, NAVY)
        dlines = wrap(desc, 132, 1)
        yy = line_y + 22
        for ln in dlines[:2]:
            c.text_center(ln, cx, yy, 1, INK)
            yy += 10


def draw_grid(c):
    y0 = 284
    col_w, gap = 320, 16
    for ci, (name, color, items) in enumerate(COLUMNS):
        x = 16 + ci * (col_w + gap)
        c.rect(x, y0, col_w, 28, color)
        c.text_center(name, x + col_w // 2, y0 + 8, 2, LIGHT)
        yy = y0 + 36
        for idx, (head, detail) in enumerate(items):
            lines = wrap(head, col_w - 12, 2)
            ly = yy
            for ln in lines[:2]:
                c.text(ln, x + 6, ly, 2, INK)
                ly += 17
            d = truncate_words(detail, col_w - 12, 1)
            c.text(d, x + 6, yy + 34, 1, GREY)
            yy += 50
            if idx < len(items) - 1:
                c.hline(x + 6, yy - 6, col_w - 12, SOFT)


def draw_footer(c):
    c.rect(0, 724, W, 44, NAVY)
    c.text(FOOTER_EXTRA, 16, 731, 1, bytes((220, 220, 210)))
    c.text(SOURCES, 16, 747, 1, bytes((150, 160, 180)))


def build():
    c = Canvas(W, H, PAPER)
    draw_header(c)
    draw_hero(c)
    draw_timeline(c)
    draw_grid(c)
    draw_footer(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
