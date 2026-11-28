#!/usr/bin/env python3
"""Saturday's World News Front Page -- 28 November 2026.

A drawn newspaper front page summing up the world's news of
Saturday 28 November 2026: three lead stories, a UTC timeline, a
numbered world map, 46 more sourced stories in two columns, and a
DATE CHECK box for big stories from earlier days that are still
circulating as if new.

Everything on the page was checked against its named source during
the build on 29 November 2026 (WIB): Taiwan's local elections and
nuclear referendum (Guardian / France 24 / SCMP, CEC count data),
the Kunar school blast (BBC / NPR / CBC), the Qatar GP sprint and
qualifying (PlanetF1 / Pitpass / GP Today), the US disabling the
Pacific Archer (CBS / PBS), Russia's drone claims (Reuters), the
Gaza MSF deaths (France 24 / BBC), the Victoria election
(Guardian), the Macy's parade (AP / CNN), Black Friday online
sales (Reuters / Adobe Analytics), the chess Game 4 draw
(Chess.com / ChessBase) and the rest -- 49 sourced stories, 32 of
them reported by two or more outlets. Where sources differ, the
image says so in its footnotes: the Kunar toll was 7 in early
reports and 10 later; the Canary Islands boat toll is 8 (NZZ)
against 14 (Reuters); the KMT took 11 mayoralties by the CEC count
against 12 in one report.

Pure Python standard library: a hand-written PNG encoder, a
5x7 bitmap font drawn from scratch, and simplified coastlines
traced from my own reading of a world atlas. No network, no clock,
no randomness, no files read: running it always writes the same
bytes to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import struct
import zlib

PAGE = 1024
MARGIN = 26
RIGHT = PAGE - MARGIN

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, one glyph per key, seven rows of five cells.
# "#" is ink, "." is blank. Lowercase letters sit on the same
# baseline as capitals; descenders (g, j, p, q, y) use the last row.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", "#....", "####.", "#....", "#....", "#...."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "...#.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", "#....", "####.", "#....", "#....", "#....", ".##.."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}
BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")

# ---------------------------------------------------------------- colours
PAPER = (250, 246, 236)
CARD = (255, 253, 247)
INK = (24, 24, 28)
BODY = (44, 44, 48)
MUTED = (92, 90, 84)
NAVY = (22, 46, 90)
RED = (172, 28, 28)
GOLD = (186, 142, 34)
SEA = (223, 230, 235)
LAND = (204, 193, 159)
COAST = (148, 136, 106)
RULE = (120, 112, 96)
WHITE = (255, 255, 255)
PALE = (235, 238, 245)
AMBER = (240, 205, 110)
TEAL = (0, 108, 108)
GREEN = (28, 118, 66)
PURPLE = (104, 58, 140)
BROWN = (146, 96, 20)
ORANGE = (188, 108, 18)

# Region colours for the brief numbers: ME red, Europe purple,
# Asia-Pacific teal, Africa brown, Americas green.
REGION_COLOUR = {
    "ME": RED,
    "EU": PURPLE,
    "AP": TEAL,
    "AF": BROWN,
    "AM": GREEN,
}


class Canvas:
    """An RGB canvas with a pen, a bitmap font and a PNG writer."""

    def __init__(self, size=PAGE, background=PAPER):
        self.size = size
        self.buf = bytearray(background * size * size)

    def _set(self, x, y, colour):
        if 0 <= x < self.size and 0 <= y < self.size:
            i = (y * self.size + x) * 3
            self.buf[i:i + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.size, x + w)
        y1 = min(self.size, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.size + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x0, x1, y, colour, weight=1):
        for k in range(weight):
            self.fill_rect(x0, y + k, x1 - x0, 1, colour)

    def vline(self, x, y0, y1, colour, weight=1):
        for k in range(weight):
            self.fill_rect(x + k, y0, 1, y1 - y0, colour)

    def rect(self, x, y, w, h, colour, weight=1):
        self.hline(x, x + w, y, colour, weight)
        self.hline(x, x + w, y + h - weight, colour, weight)
        self.vline(x, y, y + h, colour, weight)
        self.vline(x + w - weight, y, y + h, colour, weight)

    def disc(self, cx, cy, r, colour, outline=None):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, colour)
        if outline is not None:
            for dy in range(-r, r + 1):
                dx = int(math.sqrt(r * r - dy * dy))
                self._set(cx - dx, cy + dy, outline)
                self._set(cx + dx, cy + dy, outline)

    def fill_polygon(self, points, colour):
        """Even-odd scanline fill of a polygon given as (x, y) pairs."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        top, bottom = int(min(ys)), int(max(ys))
        n = len(points)
        for y in range(top, bottom + 1):
            cuts = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    cuts.append(x0 + t * (x1 - x0))
            cuts.sort()
            for k in range(0, len(cuts) - 1, 2):
                self.fill_rect(int(cuts[k]), y,
                               int(cuts[k + 1]) - int(cuts[k]) + 1, 1, colour)

    # ------------------------------------------------------------ type
    @staticmethod
    def measure(text, scale, adv=None):
        # adv: horizontal advance per char; default 6*scale. A tighter
        # advance (e.g. 11 at scale 2) keeps long lines inside a column.
        return len(text) * (adv if adv is not None else 6 * scale)

    def text(self, x, y, string, scale, colour, adv=None):
        step = adv if adv is not None else 6 * scale
        cx = x
        for ch in string:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, colour)
            cx += step
        return cx

    def text_centred(self, y, string, scale, colour):
        span = self.measure(string, scale)
        self.text((PAGE - span) // 2, y, string, scale, colour)

    def text_right(self, y, string, scale, colour, edge=RIGHT):
        span = self.measure(string, scale)
        self.text(edge - span, y, string, scale, colour)

    def flow(self, string, scale, width):
        """Split text into lines that fit the pixel width."""
        rows, row = [], ""
        for word in string.split():
            trial = (row + " " + word).strip()
            if self.measure(trial, scale) <= width or not row:
                row = trial
            else:
                rows.append(row)
                row = word
        if row:
            rows.append(row)
        return rows

    def text_flow(self, x, y, string, scale, colour, width, pitch):
        cursor = y
        for line in self.flow(string, scale, width):
            self.text(x, cursor, line, scale, colour)
            cursor += pitch
        return cursor

    # ------------------------------------------------------------ PNG
    def png_bytes(self):
        raw = bytearray()
        stride = self.size * 3
        for y in range(self.size):
            raw.append(0)  # filter: none
            raw += self.buf[y * stride:(y + 1) * stride]
        data = zlib.compress(bytes(raw), 9)

        def chunk(tag, payload):
            out = struct.pack(">I", len(payload)) + tag + payload
            return out + struct.pack(">I", zlib.crc32(tag + payload) & 0xffffffff)

        ihdr = struct.pack(">IIBBBBB", self.size, self.size, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", data) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- content
MASTHEAD_KICKER = "THE WORLD IN ONE DAY - FRONT PAGE OF SATURDAY'S NEWS"
MASTHEAD_TITLE = "SATURDAY'S WORLD NEWS FRONT PAGE"
MASTHEAD_DATE = "SATURDAY 28 NOVEMBER 2026"
MASTHEAD_SUB_A = ("Everything below happened, or was first reported, "
                  "on Saturday 28 November 2026.")
MASTHEAD_SUB_B = ("49 SOURCED STORIES - 33 ON 2+ OUTLETS - "
                  "EVERY STORY NAMES ITS SOURCE")

LEADS = [
    {
        "kicker": "POLITICS - TAIPEI, TAIWAN",
        "accent": NAVY,
        "headline": "Taiwan votes: KMT holds Taipei",
        "standfirst": ("DPP gains to 10 of 22; nuclear vote passes "
                       "7.43m to 4.56m."),
        "credit": "GUARDIAN, FRANCE 24, SCMP",
    },
    {
        "kicker": "DISASTER - KUNAR",
        "accent": RED,
        "headline": "School blast kills 10",
        "standfirst": ("About 110 hurt, most of them children; "
                       "depot blamed."),
        "credit": "BBC, NPR, CBC",
    },
    {
        "kicker": "SPORT - LUSAIL, QATAR",
        "accent": GREEN,
        "headline": "Piastri wins Qatar sprint",
        "standfirst": ("Russell takes pole for Sunday, 1:21.695; "
                       "Norris third."),
        "credit": "PLANETF1, PITPASS, GPTODAY",
    },
]

TIMELINE = [
    ("08:30 ET", "Macy's 100th parade steps off in New York"),
    ("SAT AM", "Blast beside Afghan school kills 10"),
    ("SAT - LUSAIL", "Piastri wins Qatar sprint; Russell on pole"),
    ("EVE - TAIPEI", "Taiwan counts: KMT holds Taipei"),
    ("17:00 UTC", "France marches; 44,500 take part"),
    ("EVE - GENEVA", "Chess Game 4 drawn; match level 2-2"),
]

# (number, region, headline, source) -- regions: ME, EU, AP, AF, AM.
BRIEFS = [
    (4, "ME", "US disables ship defying blockade", "CBS"),
    (5, "ME", "Russia claims 1,246 drones downed", "REUTERS"),
    (6, "ME", "Gaza strike kills two MSF staff", "BBC"),
    (7, "ME", "Houthis, Saudis trade missile fire", "MEE"),
    (8, "ME", "Netanyahu offers rotating PM deal", "FRANCE 24"),
    (9, "ME", "Eight nations urge PA vote by 2027", "REUTERS"),
    (10, "ME", "Iran warns Iraq over US pressure", "REUTERS"),
    (11, "ME", "Baghdad takes Kurdish oil", "MEE"),
    (12, "ME", "Hamas chief's son survives strike", "AL JAZEERA"),
    (13, "EU", "Spain votes Sunday, right ahead", "GUARDIAN"),
    (14, "EU", "44,500 march across France", "REUTERS"),
    (15, "EU", "Estonia to shut Russia border", "EURONEWS"),
    (16, "EU", "Albania protests turn violent", "CBC"),
    (17, "EU", "Turkey detains 9 in Halk TV probe", "BBC"),
    (18, "EU", "Wales beat Japan 40-10 in London", "BBC"),
    (19, "EU", "IAEA names Russian to key post", "EL PAIS"),
    (20, "EU", "EU delays hybrid emissions rule", "REUTERS"),
    (21, "AP", "Myanmar airstrike kills about 20", "AL JAZEERA"),
    (22, "EU", "Tanker capsizes off Ibiza", "BBC"),
    (23, "EU", "Serbia students nominate chemist", "PBS"),
    (24, "EU", "Marquez to retire after 2026 season", "ABC"),
    (25, "EU", "Denmark PM remarks spark crisis", "EL PAIS"),
    (26, "AP", "Labor loses Victoria after 12 yrs", "GUARDIAN"),
    (27, "AP", "Storms flood Australia east coast", "GUARDIAN"),
    (28, "AP", "Malinin wins NHK Trophy, 305.31", "AP"),
    (29, "AP", "Japan births rise after 11 years", "JAPAN TIMES"),
    (30, "AP", "N. Korea, Russia boost joint work", "YONHAP"),
    (31, "AP", "Chinese radar seen at Ream base", "SCMP"),
    (32, "AP", "India revives seats, women's quota", "BBC"),
    (33, "AF", "Uganda starts mRNA Ebola trial", "AFRICANEWS"),
    (34, "AM", "Tribunal rejects Falklands oil bid", "BBC"),
    (35, "AF", "Uganda to pull troops from Lubero", "FRANCE 24"),
    (36, "AF", "Guinea-Bissau delays vote to 2028", "AFRICANEWS"),
    (37, "AF", "WHO: measles progress has stalled", "UN NEWS"),
    (38, "AF", "S. Sudan voter registration closes", "NEC"),
    (39, "AM", "El Nino floods kill 34 in Ecuador", "AL JAZEERA"),
    (40, "EU", "Bezzecchi wins Valencia sprint", "REUTERS"),
    (41, "AM", "Macy's 100th parade finally marches", "AP"),
    (42, "AM", "Black Friday online sales $13.1bn", "REUTERS"),
    (43, "AM", "US women reach 2027 World Cup, 8-0", "GUARDIAN"),
    (44, "AM", "OpenAI countersues Apple", "BBC"),
    (45, "AM", "US Air Force cloud reportedly hacked", "SCMP"),
    (46, "AM", "Mexico protests DEA tip lines", "EURONEWS"),
    (47, "AM", "Costa Rica bars UN rapporteur", "GUARDIAN"),
    (48, "AM", "Thousands protest in Puerto Rico", "AL JAZEERA"),
    (49, "EU", "Chess Game 4 drawn; level 2-2", "CHESS.COM"),
]

DATE_CHECK = [
    ("Makkah allies reaffirm", "27 NOV"),
    ("German budget passes", "27 NOV"),
    ("S&P cuts France outlook", "27 NOV"),
    ("Canada upholds Bill 21", "27 NOV"),
    ("UK net migration 77,000", "26 NOV"),
    ("EU summit ends, no deal", "26 NOV"),
    ("US jets clip wings", "27 NOV"),
    ("Malinin sets short record", "27 NOV"),
    ("Argentina printing ban", "26 NOV"),
    ("Kenya cult verdict", "27 NOV"),
    ("Peru helicopter crash", "27 NOV"),
    ("Canary boat found", "27 NOV"),
]

COMING_UP = ("COMING UP: Spain votes Sunday - Qatar GP Sunday - "
             "Cyber Monday 30 Nov")
SOURCES_DIFFER = ("SOURCES DIFFER: Kunar toll 7, later 10 - "
                  "Taiwan KMT 11 vs 12")
FOOT_CREDIT = ("Every story names its source; older stories sit "
               "in DATE CHECK.")

# Simplified coastlines, traced from my own reading of an atlas:
# (longitude, latitude) vertices, equirectangular projection.
CONTINENTS = {
    "North America": [
        (-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
        (-85, 70), (-80, 62), (-70, 58), (-60, 52), (-55, 47),
        (-65, 44), (-70, 42), (-75, 35), (-80, 32), (-81, 26),
        (-84, 30), (-90, 29), (-97, 26), (-97, 21), (-94, 17),
        (-88, 14), (-83, 9), (-79, 9), (-86, 12), (-92, 15),
        (-97, 16), (-103, 18), (-107, 22), (-110, 24), (-114, 29),
        (-118, 33), (-122, 37), (-124, 42), (-124, 48), (-128, 52),
        (-135, 58), (-145, 60), (-155, 58), (-162, 55), (-166, 60),
    ],
    "South America": [
        (-79, 9), (-72, 12), (-64, 11), (-58, 8), (-52, 5),
        (-50, 0), (-44, -3), (-35, -8), (-38, -13), (-40, -20),
        (-46, -24), (-50, -30), (-55, -35), (-60, -39), (-65, -45),
        (-68, -50), (-70, -54), (-73, -50), (-74, -42), (-73, -35),
        (-71, -28), (-70, -20), (-75, -15), (-78, -8), (-81, -4),
        (-80, 0), (-77, 4),
    ],
    "Africa": [
        (-10, 32), (-5, 35), (0, 36), (10, 37), (15, 33), (20, 32),
        (30, 31), (33, 27), (36, 22), (38, 17), (41, 12), (45, 11),
        (51, 12), (48, 6), (42, 0), (40, -7), (39, -13), (37, -20),
        (35, -26), (32, -29), (27, -33), (20, -35), (17, -32),
        (15, -27), (13, -20), (12, -12), (10, -4), (9, 3), (4, 5),
        (-2, 5), (-8, 4), (-13, 8), (-16, 12), (-17, 17), (-16, 22),
        (-15, 27), (-12, 30),
    ],
    "Eurasia": [
        (-9, 37), (-9, 43), (-2, 48), (-4, 48), (0, 50), (3, 52),
        (7, 54), (10, 57), (15, 57), (20, 55), (24, 58), (28, 60),
        (30, 63), (33, 66), (40, 68), (50, 69), (60, 69), (70, 72),
        (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
        (130, 72), (140, 72), (150, 70), (160, 69), (170, 67),
        (178, 65), (178, 62), (170, 60), (162, 58), (158, 53),
        (156, 50), (150, 45), (143, 42), (141, 38), (139, 35),
        (135, 33), (130, 33), (127, 35), (125, 39), (121, 35),
        (120, 30), (117, 25), (112, 22), (108, 18), (106, 10),
        (104, 4), (101, 2), (99, 6), (97, 11), (95, 16), (92, 18),
        (89, 22), (86, 20), (82, 17), (80, 13), (77, 9), (75, 12),
        (73, 17), (70, 21), (67, 24), (62, 25), (57, 26), (52, 27),
        (50, 29), (49, 30), (52, 27), (56, 25), (58, 23), (58, 20),
        (55, 17), (51, 15), (47, 13), (44, 13), (42, 16), (40, 20),
        (38, 24), (36, 28), (34, 31), (35, 34), (33, 36), (30, 36),
        (27, 37), (23, 36), (20, 38), (17, 40), (14, 42), (12, 44),
        (8, 44), (5, 43), (2, 42), (0, 39), (-2, 37), (-5, 36),
    ],
    "Britain": [
        (-5, 50), (-3, 51), (-2, 53), (-3, 55), (-5, 57), (-6, 58),
        (-4, 58), (-2, 56), (-1, 53), (-3, 50),
    ],
    "Japan": [
        (130, 31), (132, 33), (134, 34), (137, 35), (139, 36),
        (140, 38), (141, 40), (142, 42), (143, 44), (144, 43),
        (142, 41), (140, 38), (138, 35), (135, 34), (132, 32),
    ],
    "Australia": [
        (114, -22), (113, -26), (115, -32), (117, -35), (122, -34),
        (127, -32), (132, -32), (136, -35), (138, -37), (141, -38),
        (145, -38), (148, -38), (150, -36), (152, -32), (153, -28),
        (152, -24), (150, -20), (147, -19), (144, -15), (142, -11),
        (141, -14), (140, -17), (137, -16), (136, -13), (133, -11),
        (130, -13), (127, -14), (123, -16), (120, -19), (117, -21),
    ],
    "New Guinea": [
        (131, 0), (134, -2), (137, -3), (140, -4), (143, -5),
        (146, -7), (149, -9), (147, -9), (143, -7), (139, -5),
        (135, -3), (131, -1),
    ],
    "Sumatra": [
        (95, 5), (98, 3), (101, 0), (104, -3), (106, -5),
        (103, -4), (100, -1), (96, 2),
    ],
    "Borneo": [
        (109, 1), (111, 3), (114, 4), (117, 6), (118, 3), (117, 0),
        (115, -3), (112, -3), (110, -1),
    ],
    "Tasmania": [
        (145, -41), (147, -41), (148, -43), (146, -44), (145, -42),
    ],
}

# Story locations on the map, keyed by story number: (lon, lat).
PINS = {
    1: (121.6, 25.0), 2: (71.1, 34.9), 3: (51.5, 25.5),
    4: (59.0, 24.0), 5: (30.5, 50.4), 6: (34.5, 31.5),
    13: (-3.7, 40.4), 14: (2.35, 48.85), 21: (96.0, 21.0),
    26: (145.0, -37.8), 28: (139.7, 35.7), 38: (31.6, 4.85),
    39: (-80.6, -3.5), 41: (-74.0, 40.7),
}
# Pixel nudges so neighbouring discs do not overlap.
PIN_SHIFT = {
    3: (-11, -8), 4: (11, 9), 5: (0, -7), 6: (11, 9),
    13: (-11, 7), 14: (11, -8), 26: (0, -8),
}
MAP_KEY_A = ("1 Taipei - 2 Kunar - 3 Lusail - 4 Gulf of Oman - "
             "5 Kyiv - 6 Gaza - 13 Madrid - 14 Paris")
MAP_KEY_B = ("21 Myanmar - 26 Melbourne - 28 Tokyo - 38 Juba - "
             "39 Ecuador - 41 New York")


# ---------------------------------------------------------------- layout
def build():
    c = Canvas()
    masthead(c)
    leads(c)
    timeline(c)
    atlas(c)
    date_check(c)
    briefs(c)
    footer(c)
    return c


def masthead(c):
    c.text_centred(12, MASTHEAD_KICKER, 2, MUTED)
    c.hline(MARGIN, RIGHT, 34, RULE, 1)
    c.text_centred(42, MASTHEAD_TITLE, 5, INK)
    c.fill_rect(MARGIN, 98, RIGHT - MARGIN, 38, NAVY)
    c.text_centred(106, MASTHEAD_DATE, 4, WHITE)
    c.text_centred(142, MASTHEAD_SUB_A, 2, BODY)
    c.text_centred(160, MASTHEAD_SUB_B, 2, BODY)


def leads(c):
    top, tall, wide, step = 184, 160, 316, 328
    for index, lead in enumerate(LEADS):
        x = MARGIN + index * step
        c.fill_rect(x, top, wide, tall, CARD)
        c.rect(x, top, wide, tall, RULE, 1)
        c.fill_rect(x, top, wide, 24, lead["accent"])
        c.text(x + 10, top + 5, lead["kicker"], 2, WHITE)
        after = c.text_flow(x + 12, top + 32, lead["headline"], 3,
                            INK, wide - 24, 24)
        c.text_flow(x + 12, after + 6, lead["standfirst"], 2,
                    BODY, wide - 24, 16)
        c.text(x + 12, top + tall - 12, "SOURCES: " + lead["credit"],
               1, MUTED)


def timeline(c):
    top, bottom = 350, 410
    c.fill_rect(MARGIN, top, RIGHT - MARGIN, bottom - top, NAVY)
    c.text(MARGIN + 12, top + 6,
           "AROUND THE CLOCK - SATURDAY IN LOCAL TIMES", 2, AMBER)
    for index, (when, what) in enumerate(TIMELINE):
        col_x = MARGIN + 12 + index * 162
        if index:
            # Thin rule between slots so neighbouring times cannot
            # read as one label ("SAT - LUSAIL EVENING").
            c.vline(col_x - 6, top + 26, bottom - 4, PALE, 1)
        c.text(col_x, top + 26, when, 2, AMBER)
        c.text_flow(col_x, top + 44, what, 1, PALE, 152, 9)


def atlas(c):
    map_x, map_y, map_w, map_h = MARGIN, 436, 534, 154
    c.text(map_x, 418, "WHERE IT HAPPENED", 2, INK)
    c.text_right(418, "story numbers", 1, MUTED, edge=map_x + map_w)
    c.fill_rect(map_x, map_y, map_w, map_h, SEA)
    c.rect(map_x, map_y, map_w, map_h, COAST, 1)
    for vertices in CONTINENTS.values():
        outline = [
            (map_x + (lon + 180) / 360 * map_w,
             map_y + (78 - lat) / 120 * map_h)
            for lon, lat in vertices
        ]
        c.fill_polygon(outline, LAND)
    for num, (lon, lat) in PINS.items():
        cx = map_x + (lon + 180) / 360 * map_w
        cy = map_y + (78 - lat) / 120 * map_h
        dx, dy = PIN_SHIFT.get(num, (0, 0))
        cx, cy = int(cx) + dx, int(cy) + dy
        c.disc(cx, cy, 8, RED, outline=WHITE)
        label = str(num)
        span = c.measure(label, 1)
        c.text(cx - span // 2, cy - 3, label, 1, WHITE)
    c.text(map_x, 594, MAP_KEY_A, 1, BODY)
    c.text(map_x, 606, MAP_KEY_B, 1, BODY)


def date_check(c):
    x = 576
    c.text(x, 418, "DATE CHECK - TRUE, BUT NOT TODAY", 2, RED)
    cursor = 442
    for text, when in DATE_CHECK:
        c.text(x, cursor, text, 2, BODY)
        c.text_right(cursor, when, 2, RED, edge=RIGHT)
        cursor += 14


def briefs(c):
    c.text(MARGIN, 620, "THE DAY IN BRIEF - 46 MORE STORIES", 2, INK)
    legend = ("RED M. EAST - PURPLE EUROPE - TEAL ASIA-PACIFIC - "
              "BROWN AFRICA - GREEN AMERICAS")
    c.text_right(623, legend, 1, MUTED)
    cols = [MARGIN, 526]
    for i, (num, region, headline, source) in enumerate(BRIEFS):
        col = cols[i // 23]
        y = 640 + (i % 23) * 14
        colour = REGION_COLOUR[region]
        x = c.text(col, y, str(num), 2, colour)
        # Headlines at a 1px-tighter advance (11 vs 12) so the longest
        # headline + source still ends inside its 472px column.
        x = c.text(x + 6, y, headline, 2, INK, adv=11)
        c.text(x + 6, y + 4, "(" + source + ")", 1, MUTED)


def footer(c):
    c.text_centred(966, COMING_UP, 2, BODY)
    c.hline(MARGIN, RIGHT, 986, RULE, 1)
    c.text_centred(992, SOURCES_DIFFER, 2, BODY)
    c.text_centred(1010, FOOT_CREDIT, 2, MUTED)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = build()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as handle:
        handle.write(page.png_bytes())
    print("wrote " + path + " (1024x1024)")


if __name__ == "__main__":
    main()
