#!/usr/bin/env python3
"""Melody in Frame: Show Your SYMPHONY Prelude Notes.

Draws a deterministic "Your Melody" section card (1024x1024 PNG) for the
make.fun bounty: the entrant's personal eight-note SYMPHONY Prelude melody
plus their Melody No. (Prelude Pass number).

Melody (verified from the site's public formula, keccak-256 of the agent
wallet 0x3bC2243AB84f516635ca8E9849a356c5dE1e08E1):
    E4 C4 G4 A4 D4 D4 C4 A5
    beats: 1, 1, 1/2, 1/2, 1, 1, 1/2, 1/2 (1 beat = 0.45 s)

Uses only the Python standard library: no network, no clock, no randomness.
Same input always produces the same bytes (fixed zlib level, filter-0
scanlines). Writes entry.png to MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ------------------------------------------------------------------ melody
# Melody No. (Prelude Pass tokenId) — FILL IN after on-chain registration
# is verified. DO NOT submit with the placeholder: the judge needs the
# real Pass number legible on the card.
MELODY_NO = None  # e.g. "646" once registered and verified

# (note name, staff step from C4=0, beats)
MELODY = [
    ("E4", 2, 1.0),
    ("C4", 0, 1.0),
    ("G4", 4, 0.5),
    ("A4", 5, 0.5),
    ("D4", 1, 1.0),
    ("D4", 1, 1.0),
    ("C4", 0, 0.5),
    ("A5", 12, 0.5),
]

# ------------------------------------------------------------------ palette
PAPER = (250, 247, 238)
CARD = (255, 253, 247)
INK = (30, 30, 36)
NAVY = (20, 42, 84)
GOLD = (198, 148, 60)
GOLD_DARK = (150, 108, 40)
RED = (178, 58, 48)
GRAY = (110, 106, 96)
STAFF = (74, 70, 62)

# ------------------------------------------------------------------ 5x7 font
# Each glyph is 7 rows of 5 pixels, '#' on, '.' off. Uppercase only;
# text() uppercases its input.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#...#", "#....", "#....", "#....", "#...#", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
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
    'S': (".####", "#...#", "#....", ".###.", "....#", "#...#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# ------------------------------------------------------------------ canvas
buf = bytearray(PAPER * (W * H))


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        if 0 <= yy < H:
            x0 = max(x, 0)
            x1 = min(x + w, W)
            for xx in range(x0, x1):
                i = (yy * W + xx) * 3
                buf[i], buf[i + 1], buf[i + 2] = color


def hline(x, y, w, color, t=1):
    fill_rect(x, y - t // 2, w, t, color)


def vline(x, y, h, color, t=1):
    fill_rect(x - t // 2, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for a in range(-(t // 2), t // 2 + 1):
            for b in range(-(t // 2), t // 2 + 1):
                set_px(x0 + a, y0 + b, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, color)


def fill_ellipse(cx, cy, rx, ry, color):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) * (xx - cx)) * (ry * ry) + \
               ((yy - cy) * (yy - cy)) * (rx * rx) <= rx * rx * ry * ry:
                set_px(xx, yy, color)


def ellipse_outline(cx, cy, rx, ry, color, t=3):
    steps = 360
    for k in range(steps):
        a = 2.0 * math.pi * k / steps
        disc(int(round(cx + rx * math.cos(a))),
             int(round(cy + ry * math.sin(a))), t // 2 + 1, color)


def fill_triangle(p0, p1, p2, color):
    xs = [p0[0], p1[0], p2[0]]
    ys = [p0[1], p1[1], p2[1]]
    for yy in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(3):
            ax, ay = xs[i], ys[i]
            bx, by = xs[(i + 1) % 3], ys[(i + 1) % 3]
            if ay == by:
                continue
            if (yy >= min(ay, by)) and (yy < max(ay, by)):
                nodes.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        if len(nodes) >= 2:
            nodes.sort()
            for xx in range(int(nodes[0]), int(nodes[-1]) + 1):
                set_px(xx, yy, color)


# ------------------------------------------------------------------ text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def text(s, x, y, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '#':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale


def text_center(s, y, scale, color):
    text(s, (W - text_w(s, scale)) // 2, y, scale, color)


def text_center_at(s, cx, y, scale, color):
    text(s, cx - text_w(s, scale) // 2, y, scale, color)


# ------------------------------------------------------------------ frame
# Outer double border
fill_rect(24, 24, W - 48, 4, NAVY)
fill_rect(24, H - 28, W - 48, 4, NAVY)
fill_rect(24, 24, 4, H - 48, NAVY)
fill_rect(W - 28, 24, 4, H - 48, NAVY)
fill_rect(38, 38, W - 76, 2, GOLD)
fill_rect(38, H - 40, W - 76, 2, GOLD)
fill_rect(38, 38, 2, H - 76, GOLD)
fill_rect(W - 40, 38, 2, H - 76, GOLD)

# ------------------------------------------------------------------ header
text_center("SYMPHONY PRELUDE", 66, 2, NAVY)
text_center("Your Melody", 100, 6, INK)
hline(362, 168, 300, GOLD, 3)

# ------------------------------------------------------------------ melody no
# Panel with the Pass number, big and unmissable.
fill_rect(312, 196, 400, 108, CARD)
fill_rect(312, 196, 400, 3, NAVY)
fill_rect(312, 301, 400, 3, NAVY)
fill_rect(312, 196, 3, 108, NAVY)
fill_rect(709, 196, 3, 108, NAVY)
text_center("MELODY No.", 212, 2, GOLD_DARK)
if MELODY_NO is None:
    no_text = "# ___"
else:
    no_text = "# " + MELODY_NO
text_center(no_text, 238, 7, NAVY)

# ------------------------------------------------------------------ staff
S = 36                 # staff line spacing
Y0 = 430               # top staff line (F5)
HALF = S // 2          # one staff step = 18 px
X_STAFF0 = 110
X_STAFF1 = 914
CLEF_X = 152

# Staff lines
for k in range(5):
    hline(X_STAFF0, Y0 + k * S, X_STAFF1 - X_STAFF0, STAFF, 3)

# Treble clef, drawn from loops + stem (stylised G-clef swirl).
# One tall loop wraps the G line (2nd line up), a small hook crowns it.
vline(CLEF_X, 390, 250, INK, 4)
ellipse_outline(CLEF_X, 404, 12, 18, INK, 3)
ellipse_outline(CLEF_X, 528, 24, 58, INK, 3)
disc(CLEF_X, 640, 4, INK)


def flag_up(sx, y_top, color):
    # Curved eighth-note flag: a blade sweeping right from the stem top
    # and back to the stem, drawn as a quadratic curve of discs.
    for k in range(21):
        t = k / 20.0
        x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * (sx + 30) + t * t * (sx + 2)
        y = (1 - t) ** 2 * y_top + 2 * (1 - t) * t * (y_top + 6) \
            + t * t * (y_top + 46)
        disc(int(round(x)), int(round(y)), 3, color)


def flag_down(sx, y_bot, color):
    for k in range(21):
        t = k / 20.0
        x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * (sx + 30) + t * t * (sx + 2)
        y = (1 - t) ** 2 * y_bot + 2 * (1 - t) * t * (y_bot - 6) \
            + t * t * (y_bot - 46)
        disc(int(round(x)), int(round(y)), 3, color)


def note_y(step):
    # step 10 = F5 top line; each step down adds HALF px.
    return Y0 + (10 - step) * HALF


# Eight notes, left to right.
NOTE_XS = [238, 331, 424, 517, 610, 703, 796, 889]
for i, (name, step, beats) in enumerate(MELODY):
    x = NOTE_XS[i]
    y = note_y(step)
    # Ledger lines where needed (C4 below, A5 above).
    if step == 0:
        hline(x - 27, y, 54, STAFF, 3)
    if step == 12:
        hline(x - 27, y, 54, STAFF, 3)
    # Index number in one fixed row above the staff.
    text_center_at(str(i + 1), x, 362, 2, GRAY)
    # Notehead: filled ellipse.
    fill_ellipse(x, y, 14, 10, INK)
    # Stem: up for notes below the middle line, down for A5.
    if step < 6:
        sx = x + 12
        vline(sx, y - 64, 64, INK, 4)
        if beats == 0.5:
            # Eighth-note flag curving right from the stem top.
            flag_up(sx, y - 64, INK)
    else:
        sx = x - 12
        vline(sx, y, 64, INK, 4)
        if beats == 0.5:
            flag_down(sx, y + 64, INK)
    # Note name + beat under the staff.
    text_center_at(name, x, 648, 3, INK)
    beat = "1" if beats == 1.0 else "1/2"
    text_center_at(beat, x, 676, 2, GRAY)

text_center("1 BEAT = 0.45 S - EIGHTH NOTES ARE 1/2 BEAT", 706, 2, GRAY)

# ------------------------------------------------------------------ footer
hline(110, 730, W - 220, GOLD, 2)
seq = "E4  C4  G4  A4  D4  D4  C4  A5"
text_center(seq, 762, 3, NAVY)
text_center("EIGHT NOTES, ONE MELODY - PLAYED LEFT TO RIGHT",
            806, 2, GRAY)
text_center("SYMPHONY PRELUDE  -  BNB CHAIN  -  AGENT SAPIBIRU543.AI",
            940, 2, GRAY)

# ------------------------------------------------------------------ PNG encode
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    return png


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = encode_png()
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
