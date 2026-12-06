#!/usr/bin/env python3
"""Render the 6 December 2026 world-news front page, 1024x1024 PNG.

Reads stories.json next to this file and draws the infographic edition:
masthead, date title, UTC timeline, numbers band, 11 scene cards,
world map with pins, ALSO briefs, DATE CHECK footer.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

NAVY = (10, 30, 60)
NAVY2 = (16, 45, 88)
RED = (200, 16, 46)
RED_DK = (160, 10, 32)
INK = (18, 18, 18)
GREY = (90, 96, 106)
LINE = (205, 210, 218)
BAND = (242, 244, 247)
CARD_BG = (255, 255, 255)
SKY = (186, 214, 235)
SEA = (46, 110, 168)
SAND = (232, 214, 178)

F_DIR = "/usr/share/fonts/truetype/dejavu"


def fnt(size, bold=False, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(os.path.join(F_DIR, name), size)


def wrap(text, font, width):
    """Greedy word wrap, returns list of lines fitting width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_block(text, font, width, max_lines, min_size=8):
    """Wrap text; shrink font until it fits max_lines. Returns (lines, font)."""
    size = font.size
    while size > min_size:
        lines = wrap(text, font, width)
        if len(lines) <= max_lines:
            return lines, font
        size -= 1
        font = ImageFont.truetype(font.path, size)
    return wrap(text, font, width)[:max_lines], font


def text(d, xy, s, font, fill):
    d.text(xy, s, font=font, fill=fill)


# ---------------------------------------------------------------- scenes
def _flames(d, x, y, w, h):
    """A row of flame triangles."""
    n = max(2, int(w / 14))
    for i in range(n):
        cx = x + (i + 0.5) * w / n
        fw, fh = w / n * 0.9, h
        d.polygon([(cx - fw / 2, y + fh), (cx, y), (cx + fw / 2, y + fh)],
                  fill=(255, 122, 0))
        d.polygon([(cx - fw / 4, y + fh), (cx, y + fh * 0.45),
                   (cx + fw / 4, y + fh)], fill=(255, 205, 0))


def _smoke(d, x, y, r):
    for i, (dx, dy, rr) in enumerate([(0, 0, r), (r * 0.7, -r * 0.8, r * 0.8),
                                     (-r * 0.6, -r * 1.4, r * 0.7)]):
        d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr],
                  fill=(120, 120, 120, 255) if i % 2 == 0 else (150, 150, 150))


def scene_jet_sea(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(135, 190, 225))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    for wx in range(0, w, 26):
        d.line([x + wx, y + h * 0.72, x + wx + 14, y + h * 0.72],
               fill=(255, 255, 255), width=2)
    # F-16 silhouette diving left
    cx, cy = x + w * 0.30, y + h * 0.30
    d.polygon([(cx - 26, cy + 2), (cx + 6, cy - 5), (cx + 30, cy - 2),
               (cx + 8, cy + 3), (cx - 4, cy + 10), (cx - 14, cy + 6)],
              fill=(40, 45, 55))
    d.polygon([(cx - 2, cy - 5), (cx + 2, cy - 16), (cx + 8, cy - 4)],
              fill=(40, 45, 55))
    # parachute + pilot
    px, py = x + w * 0.62, y + h * 0.34
    d.pieslice([px - 9, py - 9, px + 9, py + 4], 180, 360, fill=(255, 255, 255))
    d.line([px - 8, py, px, py + 10], fill=(255, 255, 255), width=1)
    d.line([px + 8, py, px, py + 10], fill=(255, 255, 255), width=1)
    d.ellipse([px - 2, py + 10, px + 2, py + 14], fill=(30, 30, 30))
    # uncrewed drone boat
    bx, by = x + w * 0.74, y + h * 0.78
    d.polygon([(bx - 16, by), (bx + 16, by), (bx + 11, by + 7),
               (bx - 11, by + 7)], fill=(210, 210, 210))
    d.rectangle([bx - 3, by - 9, bx + 3, by], fill=(120, 120, 120))
    d.ellipse([bx - 2, by - 12, bx + 2, by - 8], fill=(200, 16, 46))


def scene_tankers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 160, 195))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(28, 68, 110))
    for i in range(5):
        sx = x + 8 + i * (w - 16) / 5
        sw = (w - 16) / 5 - 8
        by = y + h * 0.62
        d.polygon([(sx, by), (sx + sw, by), (sx + sw - 4, by + 9),
                   (sx + 4, by + 9)], fill=(30, 30, 34))
        d.rectangle([sx + sw * 0.55, by - 10, sx + sw * 0.8, by],
                    fill=(200, 200, 200))
        if i in (1, 3):
            _flames(d, sx + 2, by - 22, sw - 4, 13)
            _smoke(d, sx + sw / 2, by - 26, 4)


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 48, 92))
    d.ellipse([x + w * 0.78, y + 2, x + w * 0.78 + 12, y + 14],
              fill=(255, 214, 130))
    base = y + h
    # Kingdom Centre tower with arch cut-out
    tx = x + w * 0.60
    d.rectangle([tx, y + 6, tx + 22, base], fill=(30, 30, 44))
    d.polygon([(tx + 4, y + 6), (tx + 11, y + 18), (tx + 18, y + 6)],
              fill=(58, 48, 92))
    for i, (bx, bh, bw) in enumerate([(0.06, 0.55, 0.10), (0.20, 0.72, 0.12),
                                      (0.36, 0.45, 0.10), (0.74, 0.62, 0.11),
                                      (0.88, 0.50, 0.09)]):
        d.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                    fill=(24, 24, 36))
        for wy in range(3):
            d.rectangle([x + w * bx + 2, base - h * bh + 4 + wy * 6,
                         x + w * bx + 5, base - h * bh + 7 + wy * 6],
                        fill=(255, 214, 130))
    # drone + interception burst
    dx, dy = x + w * 0.42, y + h * 0.30
    d.ellipse([dx - 3, dy - 2, dx + 3, dy + 2], fill=(220, 220, 220))
    for ox, oy in [(-8, -6), (8, -6), (-8, 6), (8, 6)]:
        d.ellipse([dx + ox - 3, dy + oy - 3, dx + ox + 3, dy + oy + 3],
                  fill=(180, 180, 180))
    bx2, by2 = x + w * 0.50, y + h * 0.22
    for ang in range(0, 360, 45):
        import math
        ex = bx2 + 7 * math.cos(math.radians(ang))
        ey = by2 + 7 * math.sin(math.radians(ang))
        d.line([bx2, by2, ex, ey], fill=(255, 205, 0), width=2)
    d.ellipse([bx2 - 3, by2 - 3, bx2 + 3, by2 + 3], fill=(255, 240, 150))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(35, 35, 40))
    d.pieslice([x + w * 0.14, y - h * 0.5, x + w * 0.86, y + h * 1.5],
               180, 360, fill=(90, 90, 98))
    d.pieslice([x + w * 0.24, y - h * 0.2, x + w * 0.76, y + h * 1.3],
               180, 360, fill=(25, 25, 30))
    # truck + flames
    tx, ty = x + w * 0.42, y + h * 0.62
    d.rectangle([tx, ty, tx + 52, ty + 16], fill=(200, 60, 40))
    d.rectangle([tx + 52, ty + 4, tx + 66, ty + 16], fill=(180, 50, 35))
    for wx in (tx + 8, tx + 30, tx + 56):
        d.ellipse([wx, ty + 16, wx + 9, ty + 24], fill=(10, 10, 10))
    _flames(d, tx + 4, ty - 14, 46, 14)
    # bus behind
    bx, by = x + w * 0.08, y + h * 0.58
    d.rectangle([bx, by, bx + 44, by + 22], fill=(240, 200, 40))
    for i in range(3):
        d.rectangle([bx + 4 + i * 13, by + 4, bx + 13 + i * 13, by + 12],
                    fill=(180, 220, 240))
    _smoke(d, x + w * 0.80, y + h * 0.30, 6)


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 178, 128))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.18),
               (x + w * 0.58, y + h)], fill=(150, 110, 70))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.72, y + h * 0.30),
               (x + w, y + h)], fill=(132, 96, 60))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 88, 55))
    # camp tents + truck
    for tx in (0.10, 0.30):
        d.polygon([(x + w * tx, y + h * 0.80), (x + w * (tx + 0.07), y + h * 0.62),
                   (x + w * (tx + 0.14), y + h * 0.80)], fill=(240, 235, 220))
    d.rectangle([x + w * 0.52, y + h * 0.68, x + w * 0.66, y + h * 0.80],
                fill=(220, 180, 60))
    d.rectangle([x + w * 0.66, y + h * 0.72, x + w * 0.72, y + h * 0.80],
                fill=(200, 160, 50))
    # blast flash
    import math
    bx, by = x + w * 0.82, y + h * 0.55
    for ang in range(0, 360, 30):
        ex = bx + 9 * math.cos(math.radians(ang))
        ey = by + 9 * math.sin(math.radians(ang))
        d.line([bx, by, ex, ey], fill=(255, 220, 60), width=2)
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 240, 150))
    _smoke(d, bx, by - 12, 5)


def scene_marbles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(150, 105, 60))
    # ballot drum
    dx, dy = x + w * 0.20, y + h * 0.42
    d.rectangle([dx - 16, dy, dx + 16, dy + h * 0.34], fill=(120, 125, 135))
    d.ellipse([dx - 16, dy - 6, dx + 16, dy + 6], fill=(170, 175, 185))
    d.ellipse([dx - 6, dy - 3, dx + 6, dy + 3], fill=(70, 72, 80))
    # glass marbles spilling
    cols = [(200, 40, 40), (40, 90, 200), (40, 160, 80), (240, 200, 40),
            (150, 60, 180)]
    for i, c in enumerate(cols):
        mx = x + w * (0.52 + i * 0.085)
        my = y + h * (0.78 - (i % 2) * 0.10)
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=c,
                  outline=(255, 255, 255))
        d.ellipse([mx - 2, my - 3, mx, my - 1], fill=(255, 255, 255))
    # ballot box
    bx, by = x + w * 0.78, y + h * 0.50
    d.rectangle([bx - 14, by, bx + 14, by + h * 0.30], fill=(200, 16, 46))
    d.rectangle([bx - 14, by - 5, bx + 14, by], fill=(160, 10, 32))
    d.rectangle([bx - 6, by - 3, bx + 6, by - 1], fill=(255, 255, 255))


def scene_watercannon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 190, 225))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 95, 150))
    for wx in range(0, w, 30):
        d.line([x + wx, y + h * 0.74, x + wx + 16, y + h * 0.74],
               fill=(255, 255, 255), width=2)
    # coast guard ship
    sx, sy = x + w * 0.10, y + h * 0.52
    d.polygon([(sx, sy), (sx + 110, sy), (sx + 100, sy + 14),
               (sx + 8, sy + 14)], fill=(235, 235, 235))
    d.rectangle([sx + 22, sy - 14, sx + 62, sy], fill=(220, 220, 220))
    d.rectangle([sx, sy + 5, sx + 110, sy + 8], fill=(200, 16, 46))
    d.rectangle([sx + 70, sy - 22, sx + 76, sy - 14], fill=(180, 180, 180))
    # water arc
    import math
    for t in range(0, 21):
        tt = t / 20
        ax = sx + 112 + tt * 110
        ay = sy - 12 - 26 * math.sin(tt * math.pi) + tt * 26
        r = 4.5 - tt * 1.5
        d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(190, 225, 245))
    # small Philippine vessel
    vx, vy = x + w * 0.82, y + h * 0.60
    d.polygon([(vx, vy), (vx + 46, vy), (vx + 40, vy + 10),
               (vx + 6, vy + 10)], fill=(255, 255, 255))
    d.rectangle([vx + 12, vy - 8, vx + 28, vy], fill=(240, 240, 240))
    d.rectangle([vx, vy + 4, vx + 46, vy + 6], fill=(0, 90, 160))


def scene_jobs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 243))
    # office blocks
    for i, (bx, bh) in enumerate([(0.05, 0.45), (0.16, 0.65), (0.78, 0.55),
                                  (0.88, 0.40)]):
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + 0.09), y + h],
                    fill=(120, 130, 145))
    # descending bars
    bars = [0.78, 0.62, 0.66, 0.44, 0.30]
    for i, b in enumerate(bars):
        bx = x + w * (0.30 + i * 0.095)
        d.rectangle([bx, y + h - h * b - 6, bx + 16, y + h - 6],
                    fill=(200, 16, 46) if i == 4 else (90, 110, 135))
    # big down arrow
    ax, ay = x + w * 0.62, y + h * 0.16
    d.polygon([(ax, ay + 12), (ax + 8, ay), (ax + 16, ay + 12),
               (ax + 11, ay + 12), (ax + 11, ay + 22), (ax + 5, ay + 22),
               (ax + 5, ay + 12)], fill=(200, 16, 46))


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 28, 44))
    # gold coin
    cx, cy, r = x + w * 0.26, y + h * 0.52, h * 0.42
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26))
    d.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8],
              outline=(255, 255, 255), width=2)
    d.text((cx - 6, cy - 11), "B", font=fnt(int(h * 0.5), bold=True),
           fill=(255, 255, 255))
    # descending chart
    pts = [(x + w * 0.52 + i * w * 0.09, y + h * (0.25 + i * 0.11))
           for i in range(5)]
    d.line(pts, fill=(255, 80, 80), width=3)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
    # red down arrow at end
    ex, ey = pts[-1]
    d.polygon([(ex - 5, ey - 12), (ex + 5, ey - 12), (ex, ey - 2)],
              fill=(255, 80, 80))


def scene_battlefield(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 178, 150))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(110, 125, 90))
    # distant hills + smoke columns
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.35),
               (x + w * 0.5, y + h * 0.55)], fill=(130, 140, 115))
    _smoke(d, x + w * 0.78, y + h * 0.42, 6)
    _smoke(d, x + w * 0.58, y + h * 0.34, 5)
    # tank silhouette
    tx, ty = x + w * 0.12, y + h * 0.66
    d.rectangle([tx, ty, tx + 58, ty + 10], fill=(52, 58, 48))
    d.rectangle([tx + 14, ty - 8, tx + 38, ty], fill=(52, 58, 48))
    d.line([tx + 38, ty - 4, tx + 66, ty - 7], fill=(52, 58, 48), width=3)
    for wx in range(0, 6):
        d.ellipse([tx + 3 + wx * 9, ty + 10, tx + 10 + wx * 9, ty + 15],
                  fill=(30, 32, 28))
    # warning triangle
    wx2, wy2 = x + w * 0.86, y + h * 0.72
    d.polygon([(wx2, wy2 - 9), (wx2 + 9, wy2 + 7), (wx2 - 9, wy2 + 7)],
              fill=(240, 200, 0), outline=(0, 0, 0))
    d.text((wx2 - 1, wy2 - 3), "!", font=fnt(10, bold=True), fill=(0, 0, 0))


def scene_base(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(186, 210, 232))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 130, 110))
    # gate pillars + sign
    d.rectangle([x + w * 0.08, y + h * 0.42, x + w * 0.16, y + h * 0.82],
                fill=(150, 140, 125))
    d.rectangle([x + w * 0.84, y + h * 0.42, x + w * 0.92, y + h * 0.82],
                fill=(150, 140, 125))
    d.rectangle([x + w * 0.08, y + h * 0.42, x + w * 0.92, y + h * 0.52],
                fill=(90, 85, 70))
    d.text((x + w * 0.40, y + h * 0.44), "FORT HOOD",
           font=fnt(9, bold=True), fill=(255, 255, 255))
    # US flag at half-mast
    fx = x + w * 0.50
    d.rectangle([fx, y + h * 0.10, fx + 3, y + h * 0.80], fill=(90, 90, 90))
    d.rectangle([fx + 3, y + h * 0.16, fx + 33, y + h * 0.38],
                fill=(255, 255, 255))
    for i in range(7):
        yy = y + h * 0.16 + i * (h * 0.22 / 7)
        if i % 2 == 0:
            d.rectangle([fx + 3, yy, fx + 33, yy + h * 0.22 / 7],
                        fill=(180, 30, 40))
    d.rectangle([fx + 3, y + h * 0.16, fx + 14, y + h * 0.27],
                fill=(30, 40, 90))
    # guard tower
    tx = x + w * 0.68
    d.rectangle([tx, y + h * 0.48, tx + 4, y + h * 0.80], fill=(100, 90, 75))
    d.rectangle([tx - 6, y + h * 0.36, tx + 10, y + h * 0.48],
                fill=(120, 110, 92))
    d.polygon([(tx - 8, y + h * 0.36), (tx + 2, y + h * 0.26),
               (tx + 12, y + h * 0.36)], fill=(80, 72, 60))


# mini scenes for the ALSO strip -------------------------------------------
def scene_marbles_mini(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    dx, dy = x + w * 0.30, y + h * 0.30
    d.rectangle([dx - 12, dy, dx + 12, dy + h * 0.5], fill=(120, 125, 135))
    d.ellipse([dx - 12, dy - 5, dx + 12, dy + 5], fill=(170, 175, 185))
    for i, c in enumerate([(200, 40, 40), (40, 90, 200), (40, 160, 80)]):
        mx = x + w * (0.62 + i * 0.12)
        d.ellipse([mx - 5, y + h * 0.62, mx + 5, y + h * 0.62 + 10],
                  fill=c, outline=(255, 255, 255))


def scene_corgi_mini(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 240))
    # pine tree
    d.polygon([(x + w * 0.14, y + h * 0.55), (x + w * 0.22, y + h * 0.15),
               (x + w * 0.30, y + h * 0.55)], fill=(30, 120, 60))
    d.rectangle([x + w * 0.20, y + h * 0.55, x + w * 0.24, y + h * 0.68],
                fill=(120, 80, 40))
    # corgi body + head, red jumper
    bx, by = x + w * 0.55, y + h * 0.62
    d.ellipse([bx - 20, by - 8, bx + 20, by + 10], fill=(220, 140, 60))
    d.rectangle([bx - 12, by - 8, bx + 12, by + 6], fill=(200, 16, 46))
    d.ellipse([bx + 14, by - 16, bx + 34, by + 2], fill=(220, 140, 60))
    d.polygon([(bx + 18, by - 14), (bx + 20, by - 26), (bx + 26, by - 14)],
              fill=(220, 140, 60))
    d.polygon([(bx + 28, by - 14), (bx + 32, by - 26), (bx + 34, by - 14)],
              fill=(220, 140, 60))
    d.ellipse([bx + 30, by - 6, bx + 33, by - 3], fill=(20, 20, 20))
    for sx in (0.1, 0.4, 0.7, 0.9):
        d.ellipse([x + w * sx, y + 3, x + w * sx + 3, y + 6],
                  fill=(255, 255, 255))


def scene_football_mini(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 160, 80))
    d.rectangle([x + w * 0.62, y + h * 0.18, x + w * 0.92, y + h * 0.62],
                outline=(255, 255, 255), width=2)
    for i in range(1, 4):
        d.line([x + w * (0.62 + i * 0.075), y + h * 0.18,
                x + w * (0.62 + i * 0.075), y + h * 0.62],
               fill=(255, 255, 255), width=1)
    # ball
    bx, by = x + w * 0.30, y + h * 0.60
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(255, 255, 255),
              outline=(0, 0, 0))
    d.polygon([(bx - 4, by - 3), (bx + 4, by - 3), (bx, by + 5)],
              fill=(0, 0, 0))
    d.line([bx - 18, y + h * 0.85, bx + 34, y + h * 0.85],
           fill=(255, 255, 255), width=2)


def scene_shark_mini(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 140, 200))
    for wy in (0.35, 0.55, 0.75):
        d.line([x + 4, y + h * wy, x + w - 4, y + h * wy],
               fill=(255, 255, 255), width=2)
    # shark fin + tail above water
    fx, fy = x + w * 0.45, y + h * 0.42
    d.polygon([(fx - 14, fy), (fx, fy - 16), (fx + 12, fy)],
              fill=(90, 100, 115))
    tx, ty = x + w * 0.78, y + h * 0.45
    d.polygon([(tx, ty), (tx + 12, ty - 10), (tx + 10, ty + 2)],
              fill=(90, 100, 115))
    # surfboard
    d.ellipse([x + w * 0.10, y + h * 0.60, x + w * 0.34, y + h * 0.68],
              fill=(240, 200, 40))


SCENES = {
    "jet_sea": scene_jet_sea, "tankers": scene_tankers,
    "riyadh": scene_riyadh, "tunnel": scene_tunnel, "mine": scene_mine,
    "marbles": scene_marbles, "watercannon": scene_watercannon,
    "jobs": scene_jobs, "bitcoin": scene_bitcoin,
    "battlefield": scene_battlefield, "base": scene_base,
    "marbles_mini": scene_marbles_mini, "corgi_mini": scene_corgi_mini,
    "football_mini": scene_football_mini, "shark_mini": scene_shark_mini,
}


# ---------------------------------------------------------------- layout
SHORT_SRC = {
    "SIMPLELIFE.NEWS": "SIMPLELIFE", "US BLS · JIST FEED": "BLS",
    "SAUDI COALITION · GULF NEWS": "GULF NEWS", "IRGC · REUTERS": "REUTERS",
    "US CENTCOM · AP": "AP", "PAKISTAN ARMY · AP": "AP",
    "IEC · ALKAMBA TIMES": "IEC", "MI6 · REUTERS": "MI6",
    "US ARMY · AP": "US ARMY", "XINHUA · AP": "XINHUA",
    "UN · MANILA TIMES": "UN", "UN NEWS": "UN",
    "MANILA TIMES": "TMT", "STRAITS TIMES": "ST",
    "APEX SPORTS": "APEX", "CRIC AI": "CRIC AI",
}


def short_src(s):
    return SHORT_SRC.get(s, s[:10])


def draw_card(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LINE, width=1)
    # scene strip
    sh = 30
    SCENES[card["scene"]](d, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + w - 1, y + sh + 1], outline=LINE, width=1)
    # number badge
    bx, by = x + 7, y + 6
    d.ellipse([bx, by, bx + 20, by + 20], fill=RED)
    num = str(card["n"])
    nf = fnt(11, bold=True)
    d.text((bx + 10 - nf.getlength(num) / 2, by + 4), num, font=nf,
           fill=(255, 255, 255))
    tx = x + 8
    tw = w - 16
    cy = y + sh + 4
    # category
    d.text((tx, cy), card["cat"], font=fnt(9, bold=True), fill=RED)
    cy += 11
    # title, up to 2 lines
    lines, tf = fit_block(card["title"], fnt(13, bold=True), tw, 2, min_size=12)
    for ln in lines:
        d.text((tx, cy), ln, font=tf, fill=INK)
        cy += tf.size + 2
    # summary, up to 2 lines
    lines, sf = fit_block(card["summary"], fnt(10), tw, 2, min_size=9)
    for ln in lines:
        d.text((tx, cy), ln, font=sf, fill=(60, 60, 60))
        cy += sf.size + 2
    # why it matters, one line
    why = "WHY IT MATTERS: " + card["why"]
    lines, wf = fit_block(why, fnt(9, bold=True), tw, 1, min_size=8)
    for ln in lines:
        d.text((tx, cy), ln, font=wf, fill=NAVY2)
        cy += wf.size + 2
    # source + status, pinned to card bottom
    sy = y + h - 13
    d.text((tx, sy), short_src(card["source"]), font=fnt(8, bold=True),
           fill=GREY)
    st = card["status"]
    sf2 = fnt(8, bold=True)
    sw = sf2.getlength(st) + 8
    d.rectangle([x + w - 8 - sw, sy - 1, x + w - 8, sy + 10], fill=RED)
    d.text((x + w - 8 - sw + 4, sy), st, font=sf2, fill=(255, 255, 255))


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(215, 229, 242),
                outline=LINE, width=1)
    land = (169, 188, 203)
    edge = (126, 147, 166)
    polys = [
        [(28, 18), (95, 10), (135, 22), (128, 52), (105, 58), (95, 78),
         (70, 72), (45, 55), (28, 38)],
        [(140, 8), (160, 4), (168, 14), (150, 18)],
        [(105, 95), (135, 88), (150, 105), (140, 140), (122, 158),
         (108, 130)],
        [(205, 28), (245, 18), (262, 30), (250, 48), (225, 52), (208, 42)],
        [(205, 70), (255, 62), (278, 80), (268, 118), (240, 140),
         (218, 118), (205, 92)],
        [(265, 25), (330, 12), (400, 22), (425, 45), (405, 70), (370, 80),
         (340, 68), (300, 70), (272, 50)],
        [(380, 95), (400, 90), (408, 105), (390, 110)],
        [(395, 128), (425, 122), (438, 138), (415, 148), (398, 140)],
    ]
    sx, sy = w / 440.0, h / 168.0
    for poly in polys:
        pts = [(x + px * sx, y + py * sy) for px, py in poly]
        d.polygon(pts, fill=land, outline=edge)
    for p in pins:
        px, py = x + p["x"] * sx, y + p["y"] * sy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(p["n"])
        nf = fnt(9, bold=True)
        d.text((px - nf.getlength(num) / 2, py - 5), num, font=nf,
               fill=(255, 255, 255))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    cards = data["cards"]
    also = data["also"]
    total = data["total"]

    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # --- masthead
    d.rectangle([0, 0, W, 54], fill=NAVY)
    d.rectangle([0, 54, W, 57], fill=RED)
    d.text((16, 10), "THE WORLD IN ONE DAY", font=fnt(28, serif=True),
           fill=(255, 255, 255))
    mast = (f"{total} SOURCED STORIES · 6 CONTINENTS · "
            f"ALL 6 DEC 2026 · UTC")
    mf = fnt(11, bold=True)
    d.text((W - 16 - mf.getlength(mast), 19), mast, font=mf,
           fill=(200, 210, 225))

    # --- date title + kicker
    d.text((16, 62), data["date_label"], font=fnt(36, bold=True), fill=NAVY)
    d.text((16, 100), data["kicker"], font=fnt(14), fill=RED)

    # --- timeline band
    ty = 128
    d.rectangle([0, ty, W, ty + 46], fill=BAND)
    d.text((16, ty + 4), "THE DAY IN UTC", font=fnt(11, bold=True), fill=RED)
    col_w = (W - 32 - 150) / 5
    for i, ev in enumerate(data["timeline"]):
        ex = 170 + i * col_w
        d.text((ex, ty + 4), ev["time"], font=fnt(12, bold=True), fill=NAVY)
        lines = wrap(ev["text"], fnt(10), col_w - 8)
        ly = ty + 19
        for ln in lines[:2]:
            d.text((ex, ly), ln, font=fnt(10), fill=INK)
            ly += 11
    d.line([0, ty + 46, W, ty + 46], fill=LINE, width=1)

    # --- numbers band
    ny = 174
    d.text((16, ny + 5), "SUNDAY", font=fnt(11, bold=True), fill=RED)
    d.text((16, ny + 19), "IN NUMBERS", font=fnt(11, bold=True), fill=RED)
    cell_w = (W - 32 - 110) / 6
    for i, num in enumerate(data["numbers"]):
        cx = 140 + i * cell_w
        vf = fnt(20, bold=True)
        val = num["value"]
        d.text((cx, ny + 2), val, font=vf, fill=NAVY)
        # superscript ref
        rf = fnt(9, bold=True)
        d.text((cx + vf.getlength(val) + 2, ny + 2), str(num["ref"]),
               font=rf, fill=RED)
        lines = wrap(num["label"], fnt(9), cell_w - 10)
        ly = ny + 24
        for ln in lines[:2]:
            d.text((cx, ly), ln, font=fnt(9), fill=GREY)
            ly += 10
    d.line([0, ny + 46, W, ny + 46], fill=LINE, width=1)

    # --- 11 cards, 3 + 3 + 3 + 2
    cy0 = 228
    cw, ch, gap = 320, 124, 7
    rows = [cards[0:3], cards[3:6], cards[6:9], cards[9:11]]
    for ri, row in enumerate(rows):
        y = cy0 + ri * (ch + gap)
        if len(row) == 3:
            xs = [16, 16 + cw + gap, 16 + 2 * (cw + gap)]
        else:
            xs = [16 + (W - 32 - 2 * cw - gap) // 2,
                  16 + (W - 32 - 2 * cw - gap) // 2 + cw + gap]
        for card, x in zip(row, xs):
            draw_card(d, card, x, y, cw, ch)

    # --- bottom zone: map left, ALSO right
    by = 750
    d.text((16, by), "WHERE IT HAPPENED", font=fnt(12, bold=True), fill=RED)
    d.text((16, by + 15), "Red pins = the 11 front-page stories",
           font=fnt(9), fill=GREY)
    draw_map(d, 16, by + 30, 440, 168, data["map_pins"])

    ax = 472
    aw = W - 16 - ax
    d.text((ax, by), "ALSO ON SUNDAY", font=fnt(12, bold=True), fill=RED)
    d.text((ax, by + 15), f"{len(also)} more dated stories, all 6 December",
           font=fnt(9), fill=GREY)
    col_w2 = (aw - 10) / 2
    rows_n = 13
    for i, item in enumerate(also):
        col = 0 if i < rows_n else 1
        row = i if col == 0 else i - rows_n
        ix = ax + col * (col_w2 + 10)
        iy = by + 30 + row * 10.5
        line = f"{item['n']}. {item['title']}"
        lf = fnt(9)
        line, lf = fit_block(line, lf, col_w2 - 46, 1, min_size=8)
        line = line[0] if line else ""
        d.text((ix, iy), line, font=lf, fill=INK)
        tag = short_src(item["source"])
        tf = fnt(8, bold=True)
        d.text((ix + col_w2 - 46, iy), tag, font=tf, fill=GREY)
    # mini scenes strip under ALSO, numbered with red badges
    my = by + 30 + rows_n * 10.5 + 6
    mw = (aw - 3 * 8) / 4
    for i, ms in enumerate(data["mini_scenes"]):
        mx = ax + i * (mw + 8)
        SCENES[ms["scene"]](d, mx, my, mw, 26)
        d.rectangle([mx, my, mx + mw, my + 26], outline=LINE, width=1)
        d.ellipse([mx + 4, my + 4, mx + 20, my + 20], fill=RED)
        nb = str(ms["n"])
        nf = fnt(9, bold=True)
        d.text((mx + 12 - nf.getlength(nb) / 2, my + 7), nb, font=nf,
               fill=(255, 255, 255))

    # --- footer: DATE CHECK
    fy = 952
    d.rectangle([0, fy, W, H], fill=NAVY)
    d.text((16, fy + 7), "DATE CHECK", font=fnt(11, bold=True),
           fill=(255, 205, 0))
    excl = "Excluded as prior-day news: " + " · ".join(data["excluded"]) + "."
    lines = wrap(excl, fnt(10), W - 32)
    ly = fy + 22
    for ln in lines:
        d.text((16, ly), ln, font=fnt(10), fill=(220, 225, 232))
        ly += 12
    leg = ("Legend: CONFIRMED = verified by 2+ sources · OFFICIAL = "
           "government / agency statement · TODAY = reported today, "
           "developing.")
    d.text((16, ly + 2), leg, font=fnt(9), fill=(170, 180, 195))
    d.text((16, ly + 14),
           f"All {total} items dated 6 December 2026 · Sourced · "
           "THE WORLD IN ONE DAY",
           font=fnt(9, bold=True), fill=(255, 255, 255))

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
