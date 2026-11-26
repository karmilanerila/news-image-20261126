#!/usr/bin/env python3
"""news-image-20261126: one front-page image summing up the world news of
Thursday 26 November 2026. Pure standard library: draws a 1024x1024
newspaper front page (masthead, lead tariff story, six story panels) and
encodes it as a PNG with zlib. Deterministic: no time, no randomness, no
network. Writes /output/entry.png (MAKEFUN_OUTPUT_DIR respected)."""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (22, 22, 22)
RED = (179, 39, 30)
NAVY = (30, 58, 95)
GOLD = (217, 164, 65)
ORANGE = (232, 89, 12)
YELLOW = (244, 196, 48)
DARKRED = (122, 20, 14)
TEAL = (20, 50, 74)
GREY = (120, 116, 104)
LIGHT = (255, 252, 244)

# 5x7 bitmap font: each glyph is 7 rows, each row a 5-bit mask (bit 4 = left).
FONT = {
    'A': (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'B': (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    'C': (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    'D': (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    'E': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    'F': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    'G': (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    'H': (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'I': (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    'J': (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    'K': (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    'L': (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    'M': (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    'N': (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    'O': (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'P': (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    'Q': (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    'R': (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    'S': (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    'T': (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    'U': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'V': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    'W': (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010),
    'X': (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    'Y': (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    'Z': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    '0': (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    '1': (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    '2': (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    '3': (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    '4': (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    '5': (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    '6': (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    '7': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    '8': (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    '9': (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ',': (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ':': (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    '-': (0, 0, 0, 0b01110, 0, 0, 0),
    '/': (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    '%': (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    '(': (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ')': (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    '$': (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    '!': (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    '?': (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    '+': (0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0),
    '=': (0, 0, 0b11111, 0, 0b11111, 0, 0),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, length, c, t=1):
        self.fill_rect(x, y, length, t, c)

    def vline(self, x, y, length, c, t=1):
        self.fill_rect(x, y, t, length, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            if fill:
                self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)
            else:
                self.px(cx - dx, yy, c)
                self.px(cx + dx, yy, c)

    def triangle(self, p0, p1, p2, c):
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(3):
                ax, ay = xs[i], ys[i]
                bx, by = xs[(i + 1) % 3], ys[(i + 1) % 3]
                if ay == by:
                    continue
                if (y >= min(ay, by)) and (y < max(ay, by)):
                    nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
            if len(nodes) >= 2:
                nodes.sort()
                self.fill_rect(int(nodes[0]), y, int(nodes[-1] - nodes[0]) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch.upper(), FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c, cx=512):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        words = s.split()
        lines = []
        cur = ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def draw_flame(cv, x, y, s):
    """Stylised flame, base at (x, y), size s (height)."""
    cv.triangle((x, y), (x - s // 2, y - s // 2), (x + s // 2, y - s // 2), ORANGE)
    cv.triangle((x, y - s // 4), (x - s // 3, y - s * 3 // 4),
                (x + s // 3, y - s * 3 // 4), RED)
    cv.triangle((x, y - s // 2), (x - s // 5, y - s), (x + s // 5, y - s), YELLOW)
    cv.circle(x, y - s // 6, s // 6, YELLOW)


def draw_derrick(cv, x, y, w, h):
    """Oil derrick silhouette, base at (x, y), width w, height h."""
    top = y - h
    cv.line(x, y, x + w // 2, top, INK, 4)
    cv.line(x + w, y, x + w // 2, top, INK, 4)
    cv.line(x + w // 4, y - h // 3, x + w * 3 // 4, y - h // 3, INK, 3)
    cv.line(x + w // 3, y - h * 2 // 3, x + w * 2 // 3, y - h * 2 // 3, INK, 3)
    cv.line(x + w // 2, top, x + w // 2, top - 14, INK, 3)
    draw_flame(cv, x + w // 2, top - 16, 26)


def draw_jet(cv, x, y, s):
    """Jet silhouette pointing right, nose at (x + s, y)."""
    cv.triangle((x, y - s // 6), (x + s * 3 // 4, y - s // 6), (x + s, y), NAVY)
    cv.triangle((x, y + s // 6), (x + s * 3 // 4, y + s // 6), (x + s, y), NAVY)
    cv.triangle((x + s // 3, y - s // 6), (x + s // 2, y - s // 3),
                (x + s * 3 // 5, y - s // 6), NAVY)
    cv.triangle((x + s // 3, y + s // 6), (x + s // 2, y + s // 3),
                (x + s * 3 // 5, y + s // 6), NAVY)
    cv.circle(x + s * 3 // 4, y, s // 12, LIGHT)
    cv.line(x - s // 3, y, x, y, GREY, 2)
    cv.line(x - s // 2, y - 4, x - s // 6, y, GREY, 2)
    cv.line(x - s // 2, y + 4, x - s // 6, y, GREY, 2)


def draw_rocket(cv, x, y, s):
    """Rocket rising, nose at (x, y - s)."""
    cv.fill_rect(x - s // 6, y - s * 3 // 4, s // 3, s * 3 // 4, LIGHT)
    cv.rect(x - s // 6, y - s * 3 // 4, s // 3, s * 3 // 4, INK, 2)
    cv.triangle((x - s // 6, y - s * 3 // 4), (x + s // 6, y - s * 3 // 4),
                (x, y - s), RED)
    cv.triangle((x - s // 6, y), (x - s // 2, y + s // 5), (x - s // 6, y - s // 4), RED)
    cv.triangle((x + s // 6, y), (x + s // 2, y + s // 5), (x + s // 6, y - s // 4), RED)
    cv.circle(x, y - s // 2, s // 10, NAVY)
    draw_flame(cv, x, y + s // 5, s // 2)


def draw_fall_chart(cv, x, y, w, h):
    """Falling market line with axes."""
    cv.line(x, y, x, y - h, INK, 2)
    cv.line(x, y, x + w, y, INK, 2)
    pts = [(x + 6, y - h + 8), (x + w // 4, y - h + 26),
           (x + w // 2, y - h + 18), (x + w * 3 // 4, y - h + 44),
           (x + w - 6, y - 8)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 4)
    cv.triangle((x + w - 6, y - 8), (x + w - 20, y - 16), (x + w - 14, y + 2), RED)


def draw_stars_circle(cv, cx, cy, r):
    """Ring of 12 gold stars on a navy disc."""
    import math
    cv.circle(cx, cy, r, NAVY)
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        sx = int(cx + r * 0.72 * math.cos(a))
        sy = int(cy + r * 0.72 * math.sin(a))
        cv.circle(sx, sy, 4, GOLD)


def draw_bars(cv, x, y, w, h, n=14):
    """Rising tariff bars, base at (x, y)."""
    bw = w // n
    for i in range(n):
        bh = int(h * (0.35 + 0.65 * (i + 1) / n))
        col = RED if i % 3 == 0 else DARKRED
        cv.fill_rect(x + i * bw + 2, y - bh, bw - 4, bh, col)


def panel(cv, x, y, w, h, kicker, kcolor):
    cv.fill_rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, h, INK, 2)
    cv.fill_rect(x, y, w, 26, kcolor)
    cv.text(x + 10, y + 5, kicker, 2, LIGHT)


def headline(cv, x, y, s, scale, max_w, color=INK, gap=None):
    lines = cv.wrap(s, scale, max_w)
    yy = y
    for ln in lines:
        cv.text(x, yy, ln, scale, color)
        yy += 7 * scale + (gap if gap is not None else scale)
    return yy


def build():
    cv = Canvas(W, H, PAPER)
    M = 24
    # ---- masthead ----
    cv.text_center(30, "THE WORLD TODAY", 7, INK)
    cv.hline(M, 92, W - 2 * M, INK, 3)
    cv.text_center(104, "THURSDAY, 26 NOVEMBER 2026", 3, RED)
    cv.hline(M, 132, W - 2 * M, INK, 2)

    # ---- lead story: US tariffs ----
    lx, ly, lw, lh = M, 146, W - 2 * M, 300
    cv.fill_rect(lx, ly, lw, lh, LIGHT)
    cv.rect(lx, ly, lw, lh, INK, 3)
    cv.fill_rect(lx, ly, lw, 30, RED)
    cv.text(lx + 12, ly + 6, "LEAD STORY - WASHINGTON", 2, LIGHT)
    draw_bars(cv, lx + 30, ly + 250, 380, 150)
    cv.text(lx + 30, ly + 262, "14 PARTNERS", 2, INK)
    tx = lx + 450
    headline(cv, tx, ly + 52, "US SLAPS NEW TARIFFS ON 14 PARTNERS", 4, lw - 480, INK)
    headline(cv, tx, ly + 158, "CHINA - EU - JAPAN - INDIA", 2, lw - 480, RED)
    headline(cv, tx, ly + 196, "TRADE WAR WIDENS AS MARKETS FALL", 2, lw - 480, INK)
    cv.text(tx, ly + 238, "TARIFFS PROPOSED ON 14 ECONOMIES", 2, GREY)

    # ---- six story panels ----
    gy = 462
    pw = (W - 2 * M - 28) // 3
    ph = 236
    gap = 14

    # row 1
    x0 = M
    panel(cv, x0, gy, pw, ph, "DISASTER - CAIRO", DARKRED)
    draw_flame(cv, x0 + pw // 2, gy + 118, 64)
    cv.fill_rect(x0 + pw // 2 - 70, gy + 118, 140, 6, INK)
    headline(cv, x0 + 12, gy + 134, "TANKER FIRE KILLS 31 ON RING ROAD", 3, pw - 24, INK)
    cv.text(x0 + 12, gy + 208, "FUEL TRUCK OVERTURNS", 2, GREY)

    x1 = M + pw + gap
    panel(cv, x1, gy, pw, ph, "CONFLICT - GULF", NAVY)
    draw_derrick(cv, x1 + pw // 2 - 34, gy + 118, 68, 62)
    headline(cv, x1 + 12, gy + 134, "HOUTHIS HIT SAUDI REFINERY", 3, pw - 24, INK)
    cv.text(x1 + 12, gy + 208, "OIL PRICES CLIMB", 2, GREY)

    x2 = M + 2 * (pw + gap)
    panel(cv, x2, gy, pw, ph, "WAR - UKRAINE", NAVY)
    draw_jet(cv, x2 + pw // 2 - 60, gy + 92, 120)
    headline(cv, x2 + 12, gy + 134, "UKRAINE HITS AIRBASE, 5 JETS DAMAGED", 3, pw - 24, INK)
    cv.text(x2 + 12, gy + 208, "KYIV HIT BY MISSILES", 2, GREY)

    # row 2
    gy2 = gy + ph + gap
    panel(cv, x0, gy2, pw, ph, "SPACE - TIANGONG", TEAL)
    draw_rocket(cv, x0 + pw // 2, gy2 + 96, 84)
    cv.circle(x0 + 40, gy2 + 60, 3, GOLD)
    cv.circle(x0 + pw - 40, gy2 + 52, 3, GOLD)
    cv.circle(x0 + pw - 66, gy2 + 88, 2, GOLD)
    headline(cv, x0 + 12, gy2 + 134, "PAKISTAN'S FIRST ASTRONAUT REACHES TIANGONG", 3, pw - 24, INK)
    cv.text(x0 + 12, gy2 + 208, "SHENZHOU-24 DOCKS", 2, GREY)

    panel(cv, x1, gy2, pw, ph, "MARKETS - NEW YORK", DARKRED)
    draw_fall_chart(cv, x1 + 40, gy2 + 118, pw - 80, 62)
    headline(cv, x1 + 12, gy2 + 134, "AI SELL-OFF DRAGS NASDAQ DOWN", 3, pw - 24, INK)
    cv.text(x1 + 12, gy2 + 208, "NVIDIA DOWN 3.9%", 2, GREY)

    panel(cv, x2, gy2, pw, ph, "EUROPE - BRUSSELS", NAVY)
    draw_stars_circle(cv, x2 + pw // 2, gy2 + 82, 42)
    cv.text_center(gy2 + 74, "EU", 3, LIGHT, cx=x2 + pw // 2)
    headline(cv, x2 + 12, gy2 + 134, "EU SPLIT OVER 45BN UKRAINE LOAN", 3, pw - 24, INK)
    cv.text(x2 + 12, gy2 + 208, "BUDGET TALKS STALL", 2, GREY)

    # ---- footer ----
    fy = gy2 + ph + 16
    cv.hline(M, fy, W - 2 * M, INK, 2)
    cv.text_center(fy + 10, "26 NOVEMBER 2026 - THE WORLD IN ONE IMAGE", 2, INK)
    return cv


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
