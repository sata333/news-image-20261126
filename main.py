#!/usr/bin/env python3
"""The World Today - Thursday 26 November 2026.

Builds /output/entry.png (1024x1024, <=1 MiB) from the 40 sourced stories
of Thursday 26 November 2026 (UTC): region sections, a UTC timeline, a
world map from worldmap.txt, and a date check.

Pure Python standard library: the PNG is encoded by hand (zlib + struct)
and text is rasterised from the built-in 5x7 bitmap font below. No
randomness, no wall-clock, no network: two runs are byte-identical.

Usage:
    python3 main.py            # writes ./output/entry.png
    MAKEFUN_OUTPUT_DIR=/output python3 main.py
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "#.#..", "..#..", "..#..", "..#..", "#####"),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#..##", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "....#", "....#", "....#", "....#", "#...#", ".###."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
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
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#....", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", ".###."),
    'g2': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".#...", ".....", ".##..", ".#...", ".#...", ".#...", ".###."),
    'j': ("..#..", ".....", "..#..", "..#..", "..#..", "..#..", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ';': (".....", ".##..", ".....", ".....", ".....", ".##..", ".#..."),
    ':': (".....", ".##..", ".....", ".....", ".....", ".##..", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", ".....", "..#..", ".###.", "..#..", ".....", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", ".####", "..#.."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '*': (".....", ".....", "#.#.#", ".###.", "#.#.#", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    '\u00b7': (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
    '\u00a3': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".###."),
    '\u00b0': (".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."),
}

# fix the descender glyphs (g, j, p, q, y): tail must sit on row 6
FONT['g'] = (".....", ".....", ".####", "#...#", "#...#", ".####", ".###.")
FONT['j'] = ("..#..", ".....", "..#..", "..#..", "..#..", "..#..", ".##..")
FONT['p'] = (".....", ".....", "####.", "#...#", "#...#", "####.", "#....")
FONT['q'] = (".....", ".....", ".####", "#...#", "#...#", ".####", "....#")
FONT['y'] = (".....", ".....", "#...#", "#...#", ".####", "....#", ".###.")
del FONT['g2']

# ---------------------------------------------------------------- data
# (headline, source) — every story first reported on 26 November 2026 (UTC)
SECTIONS = [
    ("AMERICAS", [
        ("US tariffs target 14 partners", "Reuters"),
        ("2nd judge blocks birthright order", "Japan Times"),
        ("US famine monitor halts reporting", "Japan Times"),
        ("Macy's parade postponed by storm", "BBC"),
        ("Storm cancels hundreds of flights", "BBC"),
        ("MLB sues union over antitrust", "Japan Times"),
    ]),
    ("EUROPE", [
        ("UK net migration falls to 77,000", "BBC"),
        ("UK-EU treaty has 10-year clause", "BBC"),
        ("UK signs \u00a38bn submarine deal", "BBC"),
        ("Huntingdon attacker guilty on 14 counts", "BBC"),
        ("Merz: Russia wants more than Ukraine", "Japan Times"),
        ("Russian missiles hit Kyiv mall", "BBC"),
        ("Depardieu to stand trial for rape", "BBC"),
    ]),
    ("MIDDLE EAST", [
        ("Israeli strikes kill nine in Gaza", "Business Recorder"),
        ("Two tankers hit by mines near Oman", "Business Recorder"),
        ("Four hurt as drones intercepted in Kuwait", "Business Recorder"),
        ("Houthis claim Saudi refinery strike", "Reuters"),
        ("Judges urge dropping Netanyahu bribe charge", "Al Jazeera"),
    ]),
    ("AFRICA", [
        ("Cairo tanker fire kills 31", "BBC"),
        ("African insurgents weaponise cheap drones", "Japan Times"),
        ("DR Congo queries Ugandan general's threats", "BBC"),
    ]),
    ("ASIA-PACIFIC", [
        ("Kim calls for wider tactical nuclear use", "NDTV"),
        ("Myanmar defies parts of ICJ ruling", "BBC"),
        ("Solomons name Australia top security partner", "AP"),
        ("Indonesia gold-mine flood kills 13", "BBC"),
        ("Bangkok refinery blast injures nine", "BBC"),
        ("Bank of Korea lifts rate to 3.25%", "Reuters"),
        ("Asia opens cross-border payments talks", "Business Recorder"),
        ("Hong Kong mourns 168 fire victims", "Japan Times"),
    ]),
    ("BUSINESS", [
        ("Asian shares bounce; AI fears linger", "Reuters"),
        ("Nvidia slides 3.9% as S&P eyes downgrade", "Reuters"),
        ("Oil rises on Hormuz supply fears", "Reuters"),
        ("Mizuho pushes into India with Avendus", "Japan Times"),
    ]),
    ("TECH & SCIENCE", [
        ("FCC clears SpaceX orbital data centres", "BBC"),
        ("Anthropic: Claude misused for weapons work", "ScribNet"),
        ("Waymo barred from California freeways", "The Verge"),
        ("FIFA confirms internal data stolen", "BBC"),
    ]),
    ("SPORT", [
        ("Britain beat Germany in Davis Cup", "BBC"),
        ("Spain reach Davis Cup semis too", "LaPresse"),
        ("Sinner out of Australian Open", "Japan Times"),
    ]),
]

# (UTC time, label) — times as reported by the outlets
TIMELINE = [
    ("00:30", "Asian shares bounce"),
    ("01:37", "Oil climbs on Hormuz fears"),
    ("03:01", "Seoul vows tariff talks"),
    ("09:23", "UK-EU treaty published"),
    ("10:21", "Bangkok refinery blast"),
    ("12:40", "Huntingdon verdict"),
    ("15:17", "Two Italians killed in Kuwait"),
    ("19:26", "US Thanksgiving storms"),
]

DATE_STR = "Thursday 26 November 2026"
TITLE = "THE WORLD TODAY"
STORY_COUNT = sum(len(s) for _, s in SECTIONS)

# ---------------------------------------------------------------- canvas
PAPER = (252, 252, 247)
INK = (17, 24, 39)
NAVY = (30, 58, 95)
RED = (178, 34, 34)
GREY = (100, 116, 139)
RULE = (203, 213, 225)
LAND = (96, 125, 139)
SEA = (205, 214, 222)

buf = bytearray(W * H * 3)
for i in range(0, len(buf), 3):
    buf[i], buf[i + 1], buf[i + 2] = PAPER


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o], buf[o + 1], buf[o + 2] = color


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, color)


def hline(x0, x1, y, color):
    for xx in range(x0, x1):
        px(xx, y, color)


def line(x0, y0, x1, y1, color):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        for xx in range(cx - dx, cx + dx + 1):
            px(xx, cy + dy, color)


# ---------------------------------------------------------------- text
def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale)


def draw_text(x, y, s, scale, color, bold=False):
    """Draw string s with its top-left at (x, y). Returns width drawn."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            raise ValueError("no glyph for %r" % ch)
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '#':
                    for sy in range(scale):
                        for sx in range(scale):
                            px(cx + gx * scale + sx, y + gy * scale + sy, color)
                            if bold:
                                px(cx + gx * scale + sx + 1, y + gy * scale + sy, color)
        cx += char_w(scale)
    return cx - x


def draw_text_centered(cx, y, s, scale, color, bold=False):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, color, bold)


def wrap_words(words, scale, maxw):
    """Greedy word wrap. words: list of (word, color). Returns lines."""
    lines, cur, curw = [], [], 0
    for word, color in words:
        ww = text_w(word, scale)
        add = ww if not cur else ww + char_w(scale)
        if cur and curw + add > maxw:
            lines.append(cur)
            cur, curw = [(word, color)], ww
        else:
            cur.append((word, color))
            curw += add
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, words, scale, maxw, line_h):
    lines = wrap_words(words, scale, maxw)
    for li, ln in enumerate(lines):
        cx = x
        for word, color in ln:
            draw_text(cx, y + li * line_h, word, scale, color)
            cx += text_w(word, scale) + char_w(scale)
    return len(lines)


def story_words(headline, source):
    words = [(w, INK) for w in headline.split(' ')]
    words.append(('\u00b7', GREY))
    for w in source.split(' '):
        words.append((w, GREY))
    return words


# ---------------------------------------------------------------- map data
def load_worldmap():
    here = os.path.dirname(os.path.abspath(__file__))
    rows, markers = [], []
    with open(os.path.join(here, 'worldmap.txt')) as f:
        for raw in f:
            line = raw.rstrip('\n')
            if len(line) == 108 and set(line) <= set('.#'):
                rows.append(line)
            elif line.startswith('M '):
                t = line.split()
                markers.append((int(t[1]), ' '.join(t[2:-2]),
                                float(t[-2]), float(t[-1])))
    assert len(rows) == 45, "bitmap must be 45 rows, got %d" % len(rows)
    return rows, markers


def draw_map(mx, my, rows, markers):
    """3px pitch: land 2x2 fill, sea faint 1px dots; numbered badges."""
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                rect(mx + c * 3, my + r * 3, 2, 2, LAND)
            else:
                px(mx + c * 3 + 1, my + r * 3 + 1, SEA)
    placed = []  # badge centres already used
    for num, name, lat, lon in markers:
        col = int((lon + 180) * 0.3)
        row = int((90 - lat) * 0.3)
        ox, oy = mx + col * 3 + 1, my + row * 3 + 1
        bx, by = ox, oy
        # de-collide: shift the badge until it clears earlier badges
        tries = [(0, 0), (16, -12), (-16, -12), (16, 12), (-16, 12), (0, -18), (24, 0)]
        for dx, dy in tries:
            bx, by = ox + dx, oy + dy
            if all((bx - px0) ** 2 + (by - py0) ** 2 >= 17 * 17
                   for px0, py0 in placed):
                break
        placed.append((bx, by))
        if (bx, by) != (ox, oy):
            line(ox, oy, bx, by, RED)
        circle(bx, by, 7, RED)
        num_s = str(num)
        draw_text(bx - text_w(num_s, 1) // 2, by - 3, num_s, 1, (255, 255, 255))
    return placed


# ---------------------------------------------------------------- layout
def draw_masthead():
    rect(24, 10, 976, 4, RED)
    draw_text_centered(512, 24, TITLE, 6, NAVY, bold=True)
    draw_text_centered(512, 72, DATE_STR, 2, INK, bold=True)
    rect(24, 92, 976, 1, RULE)


def draw_band(rows, markers):
    # --- world map panel
    draw_text(24, 102, "WORLD MAP", 2, NAVY, bold=True)
    draw_map(24, 122, rows, markers)
    draw_text(24, 262, "14 stories located - numbered badges", 1, GREY)
    # --- UTC timeline panel
    tx = 372
    draw_text(tx, 102, "UTC TIMELINE", 2, NAVY, bold=True)
    ty = 126
    for i, (t, label) in enumerate(TIMELINE):
        y = ty + i * 17
        draw_text(tx, y, t, 2, NAVY, bold=True)
        draw_text(tx + 68, y + 4, label, 1, INK)
        hline(tx, tx + 288, y + 15, RULE)
    # --- legend panel
    lx = 692
    draw_text(lx, 102, "ON THE MAP", 2, NAVY, bold=True)
    col_w = 160
    for i, (num, name, _lat, _lon) in enumerate(markers):
        col_i = i // 7
        row_i = i % 7
        x = lx + col_i * col_w
        y = 126 + row_i * 15
        draw_text(x, y, "%d %s" % (num, name), 1, INK)
    # --- band rule
    rect(24, 282, 976, 1, RULE)


def draw_stories():
    top = 296
    bottom = 946
    cols = [(24, 502), (522, 1000)]
    col_sections = [SECTIONS[:4], SECTIONS[4:]]
    for (x0, x1), sections in zip(cols, col_sections):
        y = top
        textw = (x1 - x0) - 14
        for name, stories in sections:
            draw_text(x0, y, "%s - %d" % (name, len(stories)), 2, NAVY, bold=True)
            y += 16
            rect(x0, y, x1 - x0, 1, RULE)
            y += 7
            for headline, source in stories:
                # bullet
                rect(x0 + 1, y + 5, 5, 5, RED)
                words = [(w, INK) for w in headline.split(' ')]
                lines = wrap_words(words, 2, textw)
                for li, ln in enumerate(lines):
                    cx = x0 + 14
                    for word, color in ln:
                        draw_text(cx, y + li * 14, word, 2, color)
                        cx += text_w(word, 2) + char_w(2)
                last_w = sum(text_w(w, 2) + char_w(2) for w, _ in lines[-1]) - char_w(2)
                src = " \u00b7 " + source
                src_w = text_w(src, 1)
                if last_w + 6 + src_w <= textw:
                    draw_text(x0 + 14 + last_w + 6, y + (len(lines) - 1) * 14 + 4,
                              src, 1, GREY)
                    y += len(lines) * 14 + 4
                else:
                    draw_text(x0 + 14, y + len(lines) * 14 + 1, src, 1, GREY)
                    y += len(lines) * 14 + 10
            y += 10
        if y > bottom:
            raise RuntimeError("story column overflow: y=%d > %d" % (y, bottom))
        print("column x=%d ends at y=%d (limit %d)" % (x0, y, bottom))


def draw_footer():
    rect(24, 956, 976, 1, RULE)
    sources = "BBC \u00b7 Reuters \u00b7 AP \u00b7 Japan Times \u00b7 Business " \
              "Recorder \u00b7 NDTV \u00b7 LaPresse \u00b7 The Verge \u00b7 " \
              "ScribNet \u00b7 Al Jazeera"
    draw_text(24, 966, "%d stories \u00b7 Sources: %s" % (STORY_COUNT, sources),
              1, GREY)
    draw_text_centered(512, 984,
                       "Date check: every story first reported 26 November 2026 (UTC)",
                       2, NAVY, bold=True)


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: None
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    rows, markers = load_worldmap()
    draw_masthead()
    draw_band(rows, markers)
    draw_stories()
    draw_footer()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(".", "output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %d stories)" % (path, size, STORY_COUNT))


if __name__ == "__main__":
    main()
