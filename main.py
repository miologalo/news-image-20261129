#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Sunday 29 November 2026.

Stdlib-only newspaper front-page image generator. Draws a 1000x1000 PNG
with an embedded 5x7 bitmap font and a hand-written PNG encoder
(zlib + struct only). Deterministic: same bytes on every run.
Writes entry.png into MAKEFUN_OUTPUT_DIR (default "out").
"""

import os
import struct
import zlib

W, H = 1000, 1000
PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (158, 27, 27)
NAVY = (30, 42, 68)
WHITE = (255, 255, 255)
GREY = (120, 116, 104)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}
FONT['\u2014'] = FONT['-']  # em dash
FONT['\u2022'] = ("00000", "00000", "01100", "01100", "01100", "00000", "00000")
FONT['\u2019'] = FONT["'"]


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        # Bresenham
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color, bold=False):
    """Draw text; returns width drawn. Unknown chars become spaces."""
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        cv.rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def draw_centered(cv, y, s, scale, color, cx=500, bold=False):
    w = text_width(s, scale)
    draw_text(cv, cx - w // 2, y, s, scale, color, bold=bold)


def wrap(s, max_chars):
    words = s.split(' ')
    lines = []
    cur = ''
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > max_chars:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + ' ' + wd) if cur else wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, leading=None, bold=False):
    if leading is None:
        leading = 7 * scale + 4
    lines = wrap(s, max_chars)
    for ln in lines:
        draw_text(cv, x, y, ln, scale, color, bold=bold)
        y += leading
    return y


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', idat) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, PAPER)
    M = 40
    CW = W - 2 * M  # 920

    # ---- masthead
    draw_centered(cv, 26, "THE WORLD TODAY", 6, INK, bold=True)
    cv.hline(M, 84, CW, INK, 6)
    cv.hline(M, 94, CW, INK, 2)
    draw_centered(cv, 106, "SUNDAY, 29 NOVEMBER 2026", 2, INK, bold=True)
    draw_centered(cv, 128, "THE DAY'S NEWS FROM AROUND THE WORLD", 1, GREY)
    cv.hline(M, 148, CW, INK, 1)

    # ---- lead story: Los Angeles earthquake
    y = 164
    draw_text(cv, M, y, "EARTHQUAKE - CALIFORNIA", 2, RED, bold=True)
    y += 22
    draw_text(cv, M, y, "QUAKE SHAKES LOS ANGELES", 4, INK, bold=True)
    y += 36
    y = draw_para(cv, M, y,
                  "Magnitude 5.0 tremor off Manhattan Beach rattles the city; "
                  "a Delta jet aborts its landing at Los Angeles airport.",
                  2, INK, 76)
    y += 6
    y = draw_para(cv, M, y,
                  "A magnitude 5.0 earthquake struck off the Southern California "
                  "coast on Sunday, shaking buildings across Los Angeles. The "
                  "tremor, centred off Manhattan Beach, was followed by a "
                  "series of aftershocks felt across the region.",
                  2, INK, 76)
    # seismograph panel
    py = y + 8
    ph = 78
    cv.rect(M, py, CW, ph, NAVY)
    # skyline silhouette (lighter than the panel so it reads)
    towers = [46, 70, 52, 88, 60, 96, 58, 74, 50, 84, 62, 70]
    tx = M + 12
    for th in towers:
        tw = 62
        cv.rect(tx, py + ph - th, tw, th, (64, 82, 118))
        tx += tw + 6
    # seismograph zigzag (thicker trace, bigger spike)
    amps = [0, 2, -3, 5, -8, 14, -26, 34, -20, 11, -6, 4, -2, 1, 0,
            3, -5, 9, -15, 8, -4, 2, 0, -2, 3, -6, 4, -2, 0]
    mid = py + 34
    px = M + 8
    prev = (px, mid)
    for i, a in enumerate(amps):
        nx = M + 8 + (i + 1) * 32
        ny = mid - a
        for dy in (0, 1, 2):
            cv.line(prev[0], prev[1] + dy, nx, ny + dy, WHITE)
        prev = (nx, ny)
    draw_text(cv, M + 12, py + ph - 16, "SEISMOGRAPH: MAGNITUDE 5.0, OFF MANHATTAN BEACH", 1, WHITE)
    y = py + ph

    # ---- divider
    cv.hline(M, y + 12, CW, INK, 2)
    gy = y + 26

    # ---- six stories, 2 columns x 3 rows
    stories = [
        ("TAIWAN", "Taipei mayor wins tight race",
         "Taiwan's opposition Kuomintang kept Taipei as mayor Chiang "
         "Wan-an won re-election in local polls watched closely by Beijing. "
         "The ruling DPP gained six other city and county seats."),
        ("SPAIN", "Spain votes in general election",
         "More than 38.6 million Spaniards were eligible to vote on Sunday "
         "in a general election that could return Pedro Sanchez or hand power "
         "to the conservative People's Party."),
        ("UKRAINE", "Drones kill 10; Kyiv claims laser first",
         "Russian drone strikes killed at least 10 civilians across Ukraine "
         "on Saturday. Kyiv said it had shot down a Russian jet-powered "
         "drone with a laser weapon for the first time."),
        ("ISRAEL - GAZA", "Unity talks open; Gaza clinic hit",
         "Benjamin Netanyahu and Gadi Eisenkot were set to hold talks on "
         "Sunday on a rotating unity government. An Israeli strike on a Gaza "
         "clinic killed two Doctors Without Borders staff."),
        ("MYANMAR", "Airstrikes kill more than 30",
         "At least 30 people were killed in Myanmar military airstrikes on "
         "a school and a wedding house in the east of the country, reports "
         "said on Sunday."),
        ("AFGHANISTAN", "School blast kills 10, wounds 110",
         "An explosion near a school in Kunar province killed 10 people, "
         "most of them children, and wounded 110 others on Saturday, local "
         "officials said."),
    ]
    col_w = 450
    row_h = 132
    for i, (kicker, head, body) in enumerate(stories):
        col = i % 2
        row = i // 2
        x = M + col * (col_w + 20)
        yy = gy + row * row_h
        draw_text(cv, x, yy, kicker, 2, RED, bold=True)
        yy += 20
        yy = draw_para(cv, x, yy, head, 2, INK, 36, bold=True)
        yy += 2
        draw_para(cv, x, yy, body, 1, INK, 72)
        if col == 0:
            cv.vline(x + col_w + 9, gy + row * row_h, row_h - 12, GREY)

    by = gy + 3 * row_h + 4
    # ---- also today strip
    cv.hline(M, by, CW, INK, 2)
    by += 12
    draw_text(cv, M, by, "ALSO TODAY", 2, RED, bold=True)
    by += 22
    by = draw_para(cv, M, by,
                   "Saudi forces intercept Houthi missiles aimed at Riyadh  \u2022  "
                   "Hackers breach US Air Force cloud system  \u2022  Macy's gives "
                   "its 100th Thanksgiving parade a second chance  \u2022  Alaves stun "
                   "Real Madrid 2-1",
                   2, INK, 76)
    by += 4
    cv.hline(M, by, CW, INK, 1)
    by += 10
    draw_centered(cv, by, "5.0 QUAKE  \u2022  1,246 DRONES DOWNED  \u2022  38.6M SPANISH VOTERS  \u2022  110 HURT IN AFGHAN BLAST",
                  1, GREY)
    by += 16
    cv.hline(M, by, CW, INK, 2)
    by += 10
    draw_centered(cv, by, "THE WORLD TODAY  \u2022  SUNDAY 29 NOVEMBER 2026", 1, GREY)
    return cv


def main():
    cv = build()
    data = png_bytes(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
