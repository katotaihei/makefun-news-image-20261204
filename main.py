#!/usr/bin/env python3
"""The World Today - one-image summary of world news, Friday 4 December 2026.

Draws a newspaper front page (1024x1024 PNG) with pure-stdlib Python.
No network, deterministic output. Writes entry.png to MAKEFUN_OUTPUT_DIR
if set, else to the current directory.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph: 7 rows of 5 characters ('#' = ink).
FONT = {
'A': [" ### ","#   #","#   #","#####","#   #","#   #","#   #"],
'B': ["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'C': [" ####","#    ","#    ","#    ","#    ","#    "," ####"],
'D': ["#### ","#   #","#   #","#   #","#   #","#   #","#### "],
'E': ["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'F': ["#####","#    ","#    ","#### ","#    ","#    ","#    "],
'G': [" ####","#    ","#    ","#.###","#   #","#   #"," ### "],
'H': ["#   #","#   #","#   #","#####","#   #","#   #","#   #"],
'I': [" ### ","  #  ","  #  ","  #  ","  #  ","  #  "," ### "],
'J': ["  ###","   # ","   # ","   # ","   # ","#  # "," ##  "],
'K': ["#   #","#  # ","# #  ","##   ","# #  ","#  # ","#   #"],
'L': ["#    ","#    ","#    ","#    ","#    ","#    ","#####"],
'M': ["#   #","## ##","# # #","# # #","#   #","#   #","#   #"],
'N': ["#   #","##  #","##  #","# # #","#  ##","#  ##","#   #"],
'O': [" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'P': ["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'Q': [" ### ","#   #","#   #","#   #","# # #","#  # "," ## #"],
'R': ["#### ","#   #","#   #","#### ","# #  ","#  # ","#   #"],
'S': [" ####","#    ","#    "," ### ","    #","    #","#### "],
'T': ["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
'U': ["#   #","#   #","#   #","#   #","#   #","#   #"," ### "],
'V': ["#   #","#   #","#   #","#   #","#   #"," # # ","  #  "],
'W': ["#   #","#   #","#   #","# # #","# # #","## ##","#   #"],
'X': ["#   #","#   #"," # # ","  #  "," # # ","#   #","#   #"],
'Y': ["#   #","#   #"," # # ","  #  ","  #  ","  #  ","  #  "],
'Z': ["#####","    #","   # ","  #  "," #   ","#    ","#####"],
'a': ["     ","     "," ####","    #"," ####","#   #"," ### "],
'b': ["#    ","#    ","#### ","#   #","#   #","#   #","#### "],
'c': ["     ","     "," ####","#    ","#    ","#    "," ####"],
'd': ["    #","    #"," ####","#   #","#   #","#   #"," ### "],
'e': ["     ","     "," ### ","#   #","#####","#    "," ### "],
'f': ["  ## "," #  # "," #   ","#### "," #   "," #   "," #   "],
'g': ["     ","     "," ### ","#   #","#   #"," ####","    #"],
'h': ["#    ","#    ","#### ","#   #","#   #","#   #","#   #"],
'i': ["     ","  #  ","     "," ##  ","  #  ","  #  "," ### "],
'j': ["     ","   # ","     ","  ## ","   # ","   # ","   # "],
'k': ["#    ","#    ","#  # ","# #  ","##   ","# #  ","#  # "],
'l': [" ##  ","  #  ","  #  ","  #  ","  #  ","  #  "," ### "],
'm': ["     ","     ","## # ","# # #","# # #","# # #","# # #"],
'n': ["     ","     ","#### ","#   #","#   #","#   #","#   #"],
'o': ["     ","     "," ### ","#   #","#   #","#   #"," ### "],
'p': ["     ","     ","#### ","#   #","#   #","#### ","#    "],
'q': ["     ","     "," ####","#   #","#   #"," ####","    #"],
'r': ["     ","     ","# #  ","## # ","#    ","#    ","#    "],
's': ["     ","     "," ####","#    "," ### ","    #","#### "],
't': ["     "," #   ","#### "," #   "," #   "," #   ","  ## "],
'u': ["     ","     ","#   #","#   #","#   #","#   #"," ### "],
'v': ["     ","     ","#   #","#   #","#   #"," # # ","  #  "],
'w': ["     ","     ","#   #","# # #","# # #","# # #"," # # "],
'x': ["     ","     ","#   #"," # # ","  #  "," # # ","#   #"],
'y': ["     ","     ","#   #","#   #","#   #"," ####","    #"],
'z': ["     ","     ","#####","   # ","  #  "," #   ","#####"],
'0': [" ### ","#   #","#  ##","# # #","##  #","#   #"," ### "],
'1': ["  #  "," ##  ","  #  ","  #  ","  #  ","  #  "," ### "],
'2': [" ### ","#   #","    #","   # ","  #  "," #   ","#####"],
'3': ["#### ","    #","    #"," ### ","    #","    #","#### "],
'4': ["   # ","  ## "," # # ","#  # ","#####","   # ","   # "],
'5': ["#####","#    ","#### ","    #","    #","#   #"," ### "],
'6': [" ### ","#    ","#    ","#### ","#   #","#   #"," ### "],
'7': ["#####","    #","   # ","  #  ","  #  ","  #  ","  #  "],
'8': [" ### ","#   #","#   #"," ### ","#   #","#   #"," ### "],
'9': [" ### ","#   #","#   #"," ####","    #","    #"," ### "],
' ': ["     ","     ","     ","     ","     ","     ","     "],
'.': ["     ","     ","     ","     ","     ","     "," ##  "],
',': ["     ","     ","     ","     ","     "," ##  ","  #  "],
':': ["     "," ##  ","     ","     "," ##  ","     ","     "],
';': ["     "," ##  ","     "," ##  "," ##  ","  #  ","     "],
"'": ["  #  ","  #  ","     ","     ","     ","     ","     "],
'"': [" # # "," # # ","     ","     ","     ","     ","     "],
'!': ["  #  ","  #  ","  #  ","  #  ","  #  ","     ","  #  "],
'?': [" ### ","#   #","    #","   # ","  #  ","     ","  #  "],
'-': ["     ","     ","     ","#####","     ","     ","     "],
'\u2014': ["     ","     ","     ","#####","#####","     ","     "],
'\u00b7': ["     ","     ","     ","  #  ","     ","     ","     "],
'(': ["   ##","  #  "," #   "," #   "," #   ","  #  ","   ##"],
')': ["##   ","  #  ","   # ","   # ","   # ","  #  ","##   "],
'/': ["    #","    #","   # ","  #  "," #   ","#    ","#    "],
'%': ["#   #","#  # ","   # ","  #  "," #   ","#  # ","#   #"],
'$': ["  #  "," ####","# # #"," ### ","  # #","#### ","  #  "],
'\u00a3': ["  ###"," #   ","#    ","#### ","#    ","#    ","#### "],
'\u20ac': [" ####","#    ","#####","#    ","#####","#    "," ####"],
'\u20b9': ["#####","#   #","#### "," # # ","  #  ","  #  ","  #  "],
'&': [" ##  ","#  # ","#  # "," #   ","# # #","#  # "," ## #"],
'+': ["     ","  #  ","  #  ","#####","  #  ","  #  ","     "],
'=': ["     ","     ","#####","     ","#####","     ","     "],
'*': ["     "," # # ","  #  ","#####","  #  "," # # ","     "],
'_': ["     ","     ","     ","     ","     ","     ","#####"],
'#': [" # # "," # # ","#####"," # # ","#####"," # # "," # # "],
'@': [" ### ","#   #","#.###","# # #","# #  ","#    "," ### "],
'<': ["   # ","  #  "," #   ","#    "," #   ","  #  ","   # "],
'>': ["#    "," #   ","  #  ","   # ","  #   "," #   ","#    "],
'[': [" ### "," #   "," #   "," #   "," #   "," #   "," ### "],
']': [" ### ","   # ","   # ","   # ","   # ","   # "," ### "],
}
FALLBACK = FONT['?']

# ---------------------------------------------------------------- palette
INK    = (20, 20, 20)
PAPER  = (255, 253, 246)
RED    = (176, 0, 32)
BLUE   = (18, 64, 148)
GOLD   = (176, 132, 0)
LGREY  = (228, 228, 222)
MGREY  = (160, 160, 152)
DGREY  = (90, 90, 86)
SKY    = (196, 216, 235)
SEA    = (64, 120, 180)
ORANGE = (232, 110, 20)
YELLOW = (250, 200, 40)
GREEN  = (30, 120, 60)
TEAL   = (20, 110, 110)

# ---------------------------------------------------------------- canvas
px = bytearray(PAPER * W * H)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = c

def fill_rect(x, y, w, h, c):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i+1], px[i+2] = c

def rect(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)

def hline(x, y, w, c, t=1):
    fill_rect(x, y, w, t, c)

def vline(x, y, h, c, t=1):
    fill_rect(x, y, t, h, c)

def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x0 += sx
        if e2 < dx:
            err += dx; y0 += sy

def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d2 <= r * r:
                    set_px(xx, yy, c)
            else:
                if r * r - 2 * r <= d2 <= r * r:
                    set_px(xx, yy, c)

def poly(points, c):
    """Scanline fill of a polygon (list of (x, y))."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                set_px(x, y, c)
    for i in range(len(points)):
        line(points[i][0], points[i][1],
             points[(i + 1) % len(points)][0], points[(i + 1) % len(points)][1], c)

# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(x, y, s, scale=1, c=INK):
    cx = x
    for ch in s:
        g = FONT.get(ch, FALLBACK)
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '#':
                    fill_rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx

def draw_text_cx(cx, y, s, scale=1, c=INK):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)

def wrap(s, max_w, scale):
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def para(x, y, s, max_w, scale=1, c=INK, lh=None):
    lh = lh or (9 * scale)
    yy = y
    for ln in wrap(s, max_w, scale):
        draw_text(x, yy, ln, scale, c)
        yy += lh
    return yy

# ---------------------------------------------------------------- PNG
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)

# ---------------------------------------------------------------- scenes
def scene_kyiv(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    # distant skyline
    fill_rect(x, y + h - 46, w, 46, (120, 140, 165))
    # buildings
    bw = [(0, 62, 52), (56, 48, 40), (100, 70, 46), (150, 40, 44),
          (198, 58, 50), (252, 44, 42), (298, 66, 46), (348, 50, 44),
          (396, 72, 48), (448, 55, 24)]
    for bx, bh, bwid in bw:
        fill_rect(x + bx, y + h - bh, bwid, bh, (52, 58, 72))
        for wy in range(y + h - bh + 6, y + h - 6, 12):
            for wx in range(x + bx + 5, x + bx + bwid - 4, 11):
                fill_rect(wx, wy, 5, 6, YELLOW)
    # explosion burst over the mall (centre-left)
    ex, ey = x + 130, y + 52
    burst = []
    import math
    for k in range(16):
        a = k * math.pi / 8
        r = 34 if k % 2 == 0 else 16
        burst.append((int(ex + r * math.cos(a)), int(ey + r * math.sin(a))))
    poly(burst, ORANGE)
    poly([(int(ex + r * 0.55 * math.cos(k * math.pi / 8)),
           int(ey + r * 0.55 * math.sin(k * math.pi / 8)))
          for k, r in [(k, 34 if k % 2 == 0 else 16) for k in range(16)]], YELLOW)
    circle(ex, ey, 9, (255, 240, 160))
    # smoke
    circle(x + 175, y + 30, 16, (110, 110, 110))
    circle(x + 195, y + 22, 12, (140, 140, 140))
    circle(x + 215, y + 32, 10, (110, 110, 110))
    # ground + label
    fill_rect(x, y + h - 8, w, 8, DGREY)
    draw_text(x + 8, y + 6, "KYIV, UKRAINE", 1, INK)
    draw_text(x + w - 118, y + 6, "3 DEC 2026", 1, INK)

def scene_chip(x, y, w, h):
    fill_rect(x, y, w, h, (16, 28, 56))
    # chip (fits inside the scene: half-size 38 + pins 10 = 48)
    cx, cy = x + 112, y + 54
    fill_rect(cx - 38, cy - 38, 76, 76, (20, 90, 50))
    rect(cx - 38, cy - 38, 76, 76, (200, 220, 200), 2)
    fill_rect(cx - 24, cy - 24, 48, 48, (30, 130, 70))
    rect(cx - 24, cy - 24, 48, 48, (220, 240, 220), 1)
    draw_text(cx - 24, cy - 6, "NVDA", 2, (255, 255, 255))
    for k in range(6):
        fill_rect(cx - 38 + k * 13 + 2, cy - 48, 8, 9, GOLD)
        fill_rect(cx - 38 + k * 13 + 2, cy + 39, 8, 9, GOLD)
        fill_rect(cx - 48, cy - 38 + k * 13 + 2, 9, 8, GOLD)
        fill_rect(cx + 39, cy - 38 + k * 13 + 2, 9, 8, GOLD)
    # red arrow to a "CHINA" pin
    ax, ay = x + w - 92, y + 30
    for dy in (-1, 0, 1):
        line(cx + 44, cy - 30 + dy, ax - 4, ay + 4 + dy, RED)
    line(ax, ay, ax - 12, ay - 2, RED)
    line(ax, ay, ax - 4, ay + 12, RED)
    circle(ax + 8, ay + 4, 12, RED)
    poly([(ax + 8, ay + 22), (ax - 2, ay + 2), (ax + 18, ay + 2)], RED)
    draw_text(x + w - 108, y + h - 20, "TO CHINA", 1, (255, 255, 255))
    draw_text(x + 10, y + 6, "WASHINGTON", 1, (255, 220, 120))

def scene_elnino(x, y, w, h):
    fill_rect(x, y, w, h, (255, 236, 190))
    # sun
    sx, sy = x + 52, y + 40
    for k in range(12):
        import math
        a = k * math.pi / 6
        line(int(sx + 26 * math.cos(a)), int(sy + 26 * math.sin(a)),
             int(sx + 38 * math.cos(a)), int(sy + 38 * math.sin(a)), ORANGE)
    circle(sx, sy, 24, ORANGE)
    circle(sx, sy, 18, YELLOW)
    # waves
    for wy in (y + h - 42, y + h - 30, y + h - 18):
        for xx in range(x + 4, x + w - 4, 24):
            line(xx, wy, xx + 12, wy - 7, SEA)
            line(xx + 12, wy - 7, xx + 24, wy, SEA)
    fill_rect(x, y + h - 8, w, 8, SEA)
    # thermometer (fits inside the scene)
    tx = x + w - 52
    fill_rect(tx, y + 10, 14, 44, (255, 255, 255))
    rect(tx, y + 10, 14, 44, INK, 1)
    fill_rect(tx + 2, y + 30, 10, 22, RED)
    circle(tx + 7, y + 60, 9, RED)
    draw_text(tx - 52, y + 14, "+3.6C", 2, RED)
    draw_text(x + 10, y + h - 26, "PACIFIC SEAS", 1, INK)

def scene_nobel(x, y, w, h):
    fill_rect(x, y, w, h, (24, 32, 64))
    # ribbon (small, top)
    poly([(x + 118, y + 4), (x + 138, y + 4), (x + 144, y + 24), (x + 112, y + 24)], RED)
    poly([(x + 138, y + 4), (x + 158, y + 4), (x + 164, y + 24), (x + 144, y + 24)], BLUE)
    # medal (fits inside the scene)
    circle(x + 138, y + 54, 26, GOLD)
    circle(x + 138, y + 54, 22, (240, 200, 60))
    draw_text(x + 138 - 15, y + 47, "NOBEL", 1, (120, 80, 0))
    draw_text(x + 138 - 15, y + 57, "PEACE", 1, (120, 80, 0))
    draw_text(x + 10, y + h - 20, "OSLO", 1, (255, 255, 255))
    draw_text(x + w - 118, y + 6, "10 DEC 2026", 1, (255, 255, 255))

def scene_nato(x, y, w, h):
    fill_rect(x, y, w, h, (18, 40, 90))
    # NATO compass star (fits inside the scene)
    cx, cy = x + 78, y + 42
    import math
    star = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2
        r = 30 if k % 2 == 0 else 8
        star.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(star, (255, 255, 255))
    circle(cx, cy, 6, BLUE)
    # missile arc
    for t in range(0, 21):
        ax = x + 170 + t * 6
        ay = int(y + 74 - 30 * math.sin(t * math.pi / 20))
        set_px(ax, ay, YELLOW)
        set_px(ax, ay + 1, YELLOW)
    # missile
    mx, my = x + 170 + 20 * 6, y + 74
    fill_rect(mx - 8, my - 22, 10, 22, (220, 220, 220))
    poly([(mx - 8, my - 22), (mx + 2, my - 22), (mx - 3, my - 32)], (220, 220, 220))
    draw_text(x + 168, y + 12, "POLAND ASKS:", 1, (255, 255, 255))
    draw_text(x + 168, y + 26, "SHOOT THEM", 1, (255, 255, 255))
    draw_text(x + 168, y + 40, "DOWN?", 1, (255, 255, 255))
    draw_text(x + 10, y + h - 20, "BRUSSELS", 1, (255, 255, 255))

# ---------------------------------------------------------------- world map
# rough continent outlines in (lon, lat)
CONTINENTS = [
    [(-168,66),(-140,70),(-120,72),(-95,80),(-80,73),(-60,62),(-55,47),
     (-70,42),(-75,35),(-80,26),(-90,21),(-97,16),(-105,20),(-115,30),
     (-125,40),(-125,49),(-140,60),(-158,58),(-168,66)],
    [(-80,10),(-60,8),(-50,0),(-35,-8),(-40,-20),(-48,-28),(-58,-35),
     (-70,-40),(-73,-50),(-70,-55),(-75,-35),(-80,-20),(-80,10)],
    [(-10,36),(-9,43),(-2,48),(0,51),(5,58),(10,57),(18,56),(21,55),
     (28,60),(30,70),(40,68),(45,60),(40,50),(30,45),(28,41),(23,36),
     (19,40),(12,44),(8,44),(3,43),(-2,37),(-10,36)],
    [(-17,15),(-10,30),(0,36),(10,37),(20,32),(30,31),(35,28),(43,12),
     (51,11),(48,0),(40,-10),(35,-25),(28,-33),(20,-35),(15,-30),
     (12,-18),(9,-1),(9,4),(-8,5),(-17,15)],
    [(40,68),(55,72),(70,72),(90,75),(110,77),(130,72),(150,70),(170,67),
     (178,65),(170,60),(162,56),(158,52),(142,50),(140,40),(135,35),
     (130,33),(127,35),(122,38),(120,30),(115,22),(108,18),(105,10),
     (100,8),(98,12),(95,16),(90,22),(85,20),(80,15),(77,8),(75,12),
     (72,20),(68,23),(62,25),(57,26),(52,28),(50,30),(48,30),(44,29),
     (40,32),(38,36),(36,36),(30,36),(28,41),(30,45),(35,50),(40,55),
     (45,60),(40,68)],
    [(113,-22),(114,-30),(115,-35),(124,-33),(130,-32),(137,-35),(140,-38),
     (147,-39),(150,-37),(153,-27),(150,-22),(146,-19),(142,-11),
     (136,-12),(132,-11),(126,-14),(122,-17),(118,-20),(113,-22)],
]
MARKERS = [
    # (lon, lat, label, label dx, label dy)
    (30.5, 50.4, "KYIV", 7, -3), (10.7, 59.9, "OSLO", 7, -3),
    (-77.0, 38.9, "WASH.", 7, -3),
    (77.2, 28.6, "DELHI", 7, -3), (116.4, 39.9, "BEIJING", 7, -3),
    (6.1, 46.2, "GENEVA", -48, -3),
    (32.9, 39.9, "ANKARA", 7, 8), (-118.2, 34.0, "L.A.", 7, -3),
]

def draw_map(x, y, w, h):
    fill_rect(x, y, w, h, (214, 230, 242))
    rect(x, y, w, h, INK, 1)
    def proj(lon, lat):
        px_ = x + int((lon + 170) / 360.0 * (w - 8)) + 4
        py_ = y + int((75 - lat) / 130.0 * (h - 8)) + 4
        return (px_, py_)
    for cont in CONTINENTS:
        poly([proj(lo, la) for lo, la in cont], (178, 190, 168))
    for lon, lat, name, dx, dy in MARKERS:
        mx, my = proj(lon, lat)
        circle(mx, my, 4, RED)
        circle(mx, my, 2, (255, 255, 255))
        lx = mx + dx
        if lx + text_w(name, 1) > x + w - 4:
            lx = mx - 7 - text_w(name, 1)
        draw_text(lx, my + dy, name, 1, INK)
    draw_text(x + 8, y + 6, "WHERE THE NEWS HAPPENED", 1, BLUE)

# ---------------------------------------------------------------- content
BRIEFS = [
    "INDIA PASSES WOMEN'S RESERVATION BILLS; RAJYA SABHA VOTES 177-65 (ET, 3 Dec)",
    "EISENKOT BID TO OUST NETANYAHU BACK ON TRACK IN ISRAEL (Reuters, 3 Dec)",
    "EX-ASSAD AIDE HELD IN FRANCE OVER 2013 CHEMICAL ATTACK (Edex Live, 4 Dec)",
    "UK TO BAN SCHOOLS AND HOSPITALS PAYING RANSOM DEMANDS (Japan Times, 4 Dec)",
    "CHINA TESTED NEW SPACE WEAPON IN ORBIT IN OCTOBER: REPORT (Al Jazeera, 3 Dec)",
    "CHINA HAS NOT ACCEPTED N. KOREA AS NUCLEAR STATE: SEOUL (The Hindu, 3 Dec)",
    "HASINA SAYS SHE MAY RETURN BEFORE OR AFTER 16 DECEMBER (ET, 3 Dec)",
    "DHAKA AIDE SAYS HASINA VERDICT TO BE BROADCAST LIVE (ET, 3 Dec)",
    "NEPAL DECLARES THOUSANDS MISSING IN AUGUST FLOODS DEAD (Al Jazeera, 3 Dec)",
    "GUKESH DRAWS GAME 7 VS SINDAROV AT WORLD CHESS CHAMPIONSHIP (ET, 3 Dec)",
    "ANTHROPIC TO OPEN APPLIED AI LAB IN INDIA IN EARLY 2027 (Edex Live, 4 Dec)",
    "FLIPKART NAMES ROHIT BHAGAT CEO FROM FEBRUARY 2027 (ET, 3 Dec)",
    "MAGNITUDE 5.5 QUAKE STRIKES TURKEY'S CORUM PROVINCE (Jagran Josh, 4 Dec)",
    "MAGNITUDE 4.0 QUAKE OFF MANHATTAN BEACH SHAKES LOS ANGELES (Sunday Guardian, 4 Dec)",
    "NEW JERSEY PORT BLOCKS RUSSIAN FUEL TANKERS (Sunday Guardian, 4 Dec)",
    "SANDERS DECLARES 'NATIONAL EMERGENCY' ON AI (Newsmriti, 3 Dec)",
    "UAE WITHDRAWS FROM QUAD GROUP ON SUDAN (Jagran Josh, 4 Dec)",
    "UN SEEKS $2.8BN TO FIGHT HUNGER IN HORN OF AFRICA (Jagran Josh, 4 Dec)",
    "FOUR TIGERS FOUND DEAD IN MAHARASHTRA SANCTUARY (ET, 3 Dec)",
    "GERMAN EMBASSY HIT IN RUSSIAN STRIKES ON KYIV (TOI, 3 Dec)",
    "80 UK MPS URGE GOVERNMENT TO GET AID INTO GAZA (Al Jazeera, 4 Dec)",
    "SAUDI ARABIA VOWS FIRM RESPONSE TO HOUTHI ATTACKS (Newsmriti, 3 Dec)",
    "US NOT LOOKING FOR AGREEMENT WITH IRAN: TRUMP (The Hindu, 3 Dec)",
    "TRUMP'S DIESEL DEAL WITH PUTIN ENDS WITH NO DELIVERY (OilPrice, 3 Dec)",
    "TWO SENIOR US JUSTICE OFFICIALS QUIT IMMIGRATION ROLES (Sunday Guardian, 4 Dec)",
    "TORNADO WATCH ACROSS SE TEXAS, LOUISIANA AND ARKANSAS (Sunday Guardian, 4 Dec)",
    "BODY FOUND ON SWISS GLACIER MAY BE OVER 100 YEARS OLD (Sunday Guardian, 4 Dec)",
    "GAGAN NARANG SET TO HEAD INDIAN OLYMPIC ASSOCIATION (ET, 3 Dec)",
    "LADAKH TO HOLD FIRST ELECTIONS TO EIGHT HILL COUNCILS (Edex Live, 4 Dec)",
    "NOVEMBER HEAT HIT LEVELS NOT EXPECTED UNTIL THE 2030s (NPR, 3 Dec)",
]

def feature_panel(x, y, w, h, scene, headline, body, accent):
    rect(x, y, w, h, INK, 2)
    sh = 108 if h >= 190 else 84
    scene(x + 2, y + 2, w - 4, sh)
    hy = y + sh + 8
    yy = hy
    for ln in wrap(headline, w - 16, 2):
        draw_text(x + 8, yy, ln, 2, accent)
        yy += 17
    para(x + 8, yy + 2, body, w - 16, 1, INK, 10)

def build():
    fill_rect(0, 0, W, H, PAPER)
    rect(8, 8, W - 16, H - 16, INK, 2)

    # ---- masthead
    draw_text_cx(512, 22, "THE WORLD TODAY", 7, INK)
    hline(24, 80, 976, INK, 2)
    draw_text_cx(512, 88, "FRIDAY 4 DECEMBER 2026", 3, RED)
    hline(24, 112, 976, INK, 1)

    # ---- banner: Trump military budget
    draw_text_cx(512, 120,
                 "TRUMP URGES CONGRESS TO PASS $1.5TN MILITARY BUDGET, CITING CHINA",
                 1, BLUE)
    hline(24, 134, 976, INK, 1)

    # ---- feature row 1 (two large panels)
    fy = 142
    fh = 196
    feature_panel(16, fy, 488, fh, scene_kyiv,
                  "RUSSIAN STRIKE HITS KYIV MALL; FOUR KILLED",
                  "A Russian aerial attack struck a shopping mall in Kyiv on "
                  "Thursday, killing four people, officials said - the third "
                  "straight day of strikes on Ukraine. (Reuters, 3 Dec)",
                  RED)
    feature_panel(520, fy, 488, fh, scene_chip,
                  "NVIDIA CHIEF ADMITS CHIPS SMUGGLED TO CHINA",
                  "Jensen Huang told a US Senate hearing he believes computers "
                  "with Nvidia chips are being smuggled to China, after months "
                  "of denials. (Reuters, 3 Dec)",
                  BLUE)

    # ---- feature row 2 (three panels)
    fy2 = 348
    fh2 = 178
    pw = 320
    feature_panel(16, fy2, pw, fh2, scene_elnino,
                  "STRONGEST EL NINO ON RECORD TO LAST INTO 2027",
                  "WMO: near-100% chance conditions persist through March "
                  "2027; seas 3.6C above normal. (WMO, 3 Dec)",
                  ORANGE)
    feature_panel(352, fy2, pw, fh2, scene_nobel,
                  "NORWAY OUSTS NOBEL PEACE PRIZE CHIEF",
                  "Labour denies Jorgen Watne Frydnes a second term - a first "
                  "in 125 years. Trump says it proves the prize is "
                  "'politically controlled'. (CNN/Reuters, 3 Dec)",
                  GOLD)
    feature_panel(688, fy2, pw, fh2, scene_nato,
                  "RUBIO WARNS UKRAINE WAR MAY SPREAD",
                  "US backs Poland shooting down Russian missiles over Ukraine "
                  "with Kyiv's consent; NATO split on joint action. "
                  "(AP, 2 Dec)",
                  BLUE)

    # ---- world map strip
    draw_map(16, 536, 992, 126)

    # ---- ALSO TODAY briefs: 3 columns x 10
    by = 674
    draw_text(16, by, "ALSO TODAY", 2, INK)
    draw_text(880, by, "30 BRIEFS", 1, RED)
    hline(16, by + 16, 992, INK, 2)
    col_x = [16, 352, 688]
    col_w = 320
    row_pitch = 30
    for i, b in enumerate(BRIEFS):
        col = i // 10
        row = i % 10
        bx = col_x[col]
        byy = by + 24 + row * row_pitch
        lines = wrap(b, col_w, 1)
        yy = byy
        for ln in lines[:2]:
            draw_text(bx, yy, ln, 1, INK)
            yy += 9
        if col < 2:
            vline(bx + col_w + 8, byy, 20, LGREY, 1)

    # ---- footer
    fy3 = 992
    hline(16, fy3, 992, INK, 1)
    draw_text(16, fy3 + 6,
              "Sources: Reuters, AP, Al Jazeera, WMO, CNN, Nikkei, The Hindu, Economic Times, "
              "Japan Times, NPR, OilPrice. Compiled 4 Dec 2026.",
              1, DGREY)

def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))

if __name__ == "__main__":
    main()
