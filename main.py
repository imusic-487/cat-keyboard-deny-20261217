#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.
Pure-stdlib deterministic raster illustration -> entry.png (1024x1024).
"""
import os, struct, zlib, math
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)

def C(hexs):
    return (int(hexs[1:3],16), int(hexs[3:5],16), int(hexs[5:7],16))

INK   = C("#2b1608")
BG1   = C("#141b3a"); BG2 = C("#2a2148")
DESK  = C("#7a4a22"); DESK2 = C("#96602e")
MON   = C("#1d2333"); SCREEN = C("#c9f2e4"); SCREEN2 = C("#9fe3d2")
ORANGE= C("#f59a2e"); ORANGE_D = C("#d97706"); CREAM = C("#fff1d6")
PINK  = C("#ff8fab"); RED = C("#e63946"); WHITE = C("#ffffff")
KEY   = C("#f4ead8"); KEY_D = C("#cbb894"); KB = C("#333a52")
TEAL  = C("#0e7c86"); YELLOW = C("#ffd23f"); BLUE = C("#4cc9f0")

def put(x, y, col):
    x = int(x); y = int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = col

def blend_put(x, y, col, a):
    x = int(x); y = int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i]   = int(px[i]   * (1-a) + col[0] * a)
        px[i+1] = int(px[i+1] * (1-a) + col[1] * a)
        px[i+2] = int(px[i+2] * (1-a) + col[2] * a)

def rect(x, y, w, h, col):
    x0, y0 = max(0,int(x)), max(0,int(y))
    x1, y1 = min(W,int(x+w)), min(H,int(y+h))
    row = bytes(col) * max(0, x1-x0)
    for yy in range(y0, y1):
        i = (yy*W + x0)*3
        px[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, col):
    for yy in range(int(cy-ry), int(cy+ry)+1):
        if yy < 0 or yy >= H: continue
        t = (yy-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        rect(cx-dx, yy, dx*2, 1, col)

def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)

def ellipse_outline(cx, cy, rx, ry, col, thick=8):
    steps = max(72, int((rx+ry)*2))
    for s in range(steps+1):
        a = 2*math.pi*s/steps
        circle(cx+rx*math.cos(a), cy+ry*math.sin(a), thick/2, col)

def disc(cx, cy, rx, ry, fill, outline=None, thick=9):
    ellipse(cx, cy, rx, ry, fill)
    if outline:
        ellipse_outline(cx, cy, rx, ry, outline, thick)

def polygon(points, col, alpha=None):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys)), int(max(ys))+1):
        if yy < 0 or yy >= H: continue
        xs = []
        n = len(points)
        for i in range(n):
            x1,y1 = points[i]; x2,y2 = points[(i+1)%n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            if alpha is None:
                rect(xs[i], yy, xs[i+1]-xs[i], 1, col)
            else:
                for xx in range(int(xs[i]), int(xs[i+1])):
                    blend_put(xx, yy, col, alpha)

def poly_outline(points, col, thick=9):
    n = len(points)
    for i in range(n):
        line(points[i][0], points[i][1], points[(i+1)%n][0], points[(i+1)%n][1], col, thick)

def line(x1, y1, x2, y2, col, thick=6):
    d = max(1, int(math.hypot(x2-x1, y2-y1)))
    for s in range(d+1):
        t = s/d
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, thick/2, col)

def arc(cx, cy, rx, ry, a0, a1, col, thick=7):
    steps = 90
    prev = None
    for s in range(steps+1):
        a = a0 + (a1-a0)*s/steps
        p = (cx+rx*math.cos(a), cy+ry*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], col, thick)
        prev = p

def rrect(x, y, w, h, r, col):
    rect(x+r, y, w-2*r, h, col)
    rect(x, y+r, w, h-2*r, col)
    for cx, cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]:
        circle(cx, cy, r, col)

def rrect_o(x, y, w, h, r, fill, outline=INK, thick=9):
    rrect(x, y, w, h, r, fill)
    line(x+r, y, x+w-r, y, outline, thick)
    line(x+r, y+h, x+w-r, y+h, outline, thick)
    line(x, y+r, x, y+h-r, outline, thick)
    line(x+w, y+r, x+w, y+h-r, outline, thick)
    arc(x+r, y+r, r, r, math.pi, 1.5*math.pi, outline, thick)
    arc(x+w-r, y+r, r, r, 1.5*math.pi, 2*math.pi, outline, thick)
    arc(x+w-r, y+h-r, r, r, 0, 0.5*math.pi, outline, thick)
    arc(x+r, y+h-r, r, r, 0.5*math.pi, math.pi, outline, thick)

# ---- 5x7 bitmap font ----
FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","01010","00100","00100","00100","01010","10001"],
'Y':["10001","01010","00100","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00010","00100","01000","11111"],
'3':["11111","00010","00100","00010","00001","10001","01110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["00110","01000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00010","01100"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'?':["01110","10001","00001","00010","00100","00000","00100"],
';':["00000","00100","00100","00000","00100","00100","01000"],
':':["00000","00100","00100","00000","00100","00100","00000"],
'-':["00000","00000","00000","01110","00000","00000","00000"],
'.':["00000","00000","00000","00000","00000","00000","00100"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
' ':["00000"]*7,
}
def text(s, x, y, scale, col):
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(cx+rx*scale, y+ry*scale, scale, scale, col)
        cx += 6*scale
    return cx - x

def text_c(s, cx, y, scale, col):
    w = len(s)*6*scale - scale
    text(s, cx - w/2, y, scale, col)

def paw_print(cx, cy, s, col):
    ellipse(cx, cy+14*s, 20*s, 16*s, col)
    for dx, dy in [(-24,-8),(-8,-18),(8,-18),(24,-8)]:
        ellipse(cx+dx*s, cy+dy*s, 8*s, 11*s, col)

def draw():
    # background gradient
    for y in range(H):
        t = y/H
        col = tuple(int(BG1[i]*(1-t)+BG2[i]*t) for i in range(3))
        rect(0, y, W, 1, col)
    # spotlight beam from top-left (caught in the act)
    polygon([(60,0),(330,0),(880,1024),(120,1024)], YELLOW, alpha=0.13)
    polygon([(130,0),(270,0),(760,1024),(300,1024)], WHITE, alpha=0.08)
    # desk
    polygon([(0,760),(1024,760),(1024,1024),(0,1024)], DESK)
    polygon([(0,760),(1024,760),(1024,800),(0,800)], DESK2)
    line(0,760,1024,760,INK,8)

    # ---- monitor ----
    rrect_o(92, 58, 840, 520, 34, MON, INK, 12)
    rrect(126, 92, 772, 420, 18, SCREEN)
    rect(126, 92, 772, 58, TEAL)
    for i, c in enumerate([RED, YELLOW, C("#2ec4b6")]):
        circle(168+i*46, 121, 15, c); ellipse_outline(168+i*46,121,15,15,INK,5)
    text("CHAT", 330, 104, 5, WHITE)
    paw_print(830, 118, 0.9, WHITE)
    # SENT banner up top where the cat cannot hide it (the twist)
    rrect_o(150, 162, 724, 72, 16, RED, INK, 8)
    text_c("SENT TO BOSS!", 512, 178, 6, WHITE)
    # gibberish, huge
    text("ASDFJKL; QWERTY", 158, 252, 7, INK)
    text("ZXCVBNM 12345", 158, 322, 7, C("#5a3a8a"))
    text("!!!!", 158, 396, 8, RED)
    text("????", 742, 396, 8, RED)
    paw_print(812, 330, 1.1, ORANGE_D)
    # cursor block
    rect(700, 322, 30, 50, INK)
    # monitor stand
    polygon([(452,578),(572,578),(612,660),(412,660)], MON)
    poly_outline([(452,578),(572,578),(612,660),(412,660)], INK, 8)
    rrect_o(372, 652, 280, 34, 14, MON, INK, 8)

    # ---- keyboard (foreground, bottom) ----
    kb = [(40,700),(984,700),(1024,1006),(0,1006)]
    polygon(kb, KB); poly_outline(kb, INK, 12)
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for ri, row in enumerate(rows):
        y = 724 + ri*78
        kw = 88; gap = 10
        total = len(row)*kw + (len(row)-1)*gap
        x0 = 512 - total/2
        for ci, ch in enumerate(row):
            x = x0 + ci*(kw+gap)
            pressed = (ri == 1 and ch in "FGHJ") or (ri == 2 and ch in "BN")
            dy = 10 if pressed else 0
            rrect_o(x, y+dy, kw, 62, 12, KEY_D if pressed else KEY, INK, 6)
            text_c(ch, x+kw/2, y+dy+14, 5, INK)
    # spacebar + enter
    rrect_o(292, 952, 440, 46, 14, KEY_D, INK, 7)
    rrect_o(852, 946, 140, 54, 12, YELLOW, INK, 7)
    text_c("ENTER", 922, 960, 3, INK)

    # ---- tail curling onto ENTER ----
    arc(760, 830, 190, 130, -0.4, 1.9, ORANGE, 52)
    arc(760, 830, 190, 130, -0.4, 1.9, INK, 6)
    for a in [0.2, 0.7, 1.2]:
        x = 760+190*math.cos(a); y = 830+130*math.sin(a)
        line(x-14, y-20, x+14, y+20, ORANGE_D, 13)
    disc(884, 918, 40, 28, ORANGE, INK, 9)  # tail tip pressing ENTER, label stays readable

    # ---- cat body sitting on keyboard ----
    disc(512, 760, 268, 205, ORANGE, INK, 12)
    disc(512, 800, 158, 140, CREAM, None)
    for dx in [-190,-120,120,190]:
        arc(512+dx, 700, 44, 90, 0.3, 2.6, ORANGE_D, 15)
    # haunches / feet on keys
    disc(292, 918, 112, 62, ORANGE, INK, 11)
    disc(732, 918, 112, 62, ORANGE, INK, 11)
    for fx in [252, 292, 332, 692, 732, 772]:
        line(fx, 892, fx, 936, INK, 7)

    # raised paw (left, "not me / stop")
    line(330, 720, 196, 560, ORANGE, 92)
    disc(178, 528, 86, 96, ORANGE, INK, 12)
    disc(178, 552, 40, 34, PINK, None)
    for dx, dy in [(-48,-42),(-16,-58),(16,-58),(48,-42)]:
        disc(178+dx, 528+dy, 17, 22, PINK, INK, 6)

    # ---- ears ----
    polygon([(318,420),(352,238),(478,352)], ORANGE); poly_outline([(318,420),(352,238),(478,352)], INK, 12)
    polygon([(350,382),(366,292),(432,352)], PINK)
    # flattened ear (right, guilty)
    polygon([(560,330),(770,300),(716,452)], ORANGE); poly_outline([(560,330),(770,300),(716,452)], INK, 12)
    polygon([(600,348),(716,332),(692,414)], PINK)

    # ---- head ----
    disc(512, 512, 252, 218, ORANGE, INK, 13)
    # forehead stripes
    for dx in [-90, 0, 90]:
        line(512+dx, 318, 512+dx, 384, ORANGE_D, 20)
    # muzzle
    disc(512, 618, 150, 92, CREAM, None)

    # enormous innocent eyes, pupils darted sideways (up-right)
    for ex in [408, 616]:
        disc(ex, 500, 82, 96, WHITE, INK, 11)
        circle(ex+38, 462, 40, INK)
        circle(ex+52, 446, 14, WHITE)
        circle(ex+24, 480, 8, WHITE)
    # raised eyebrows
    arc(408, 402, 78, 44, math.pi*1.12, math.pi*1.88, INK, 13)
    arc(616, 402, 78, 44, math.pi*1.12, math.pi*1.88, INK, 13)
    # nose + tiny o mouth
    polygon([(486,590),(538,590),(512,620)], PINK); poly_outline([(486,590),(538,590),(512,620)], INK, 7)
    disc(512, 656, 26, 32, C("#7a2e2e"), INK, 8)
    # blush + sweat drop
    ellipse(330, 606, 46, 26, PINK)
    ellipse(694, 606, 46, 26, PINK)
    polygon([(792,392),(830,470),(754,470)], BLUE); poly_outline([(792,392),(830,470),(754,470)], INK, 7)
    circle(792, 470, 38, BLUE); ellipse_outline(792,470,38,38,INK,7)
    circle(778, 456, 10, WHITE)
    # whiskers
    for dy, tilt in [(-26,-34),(0,0),(26,34)]:
        line(372, 600+dy, 196, 600+dy+tilt, INK, 7)
        line(652, 600+dy, 828, 600+dy+tilt, INK, 7)

    # planted front paw, huge in foreground on keys (toe beans)
    line(650, 740, 742, 884, ORANGE, 104)
    disc(762, 906, 118, 84, ORANGE, INK, 13)
    disc(762, 928, 52, 38, PINK, INK, 7)
    for dx, dy in [(-72,-34),(-26,-56),(26,-56),(72,-34)]:
        disc(762+dx, 906+dy, 22, 28, PINK, INK, 7)

    # computer mouse gag, bottom-left, eyeing the cat
    arc(70, 828, 46, 40, 2.6, 5.6, INK, 6)  # cord
    disc(78, 916, 44, 62, C("#e8e8f2"), INK, 9)
    line(78, 858, 78, 902, INK, 6)
    circle(62, 926, 12, WHITE); ellipse_outline(62,926,12,12,INK,5); circle(68, 922, 6, INK)
    circle(96, 926, 12, WHITE); ellipse_outline(96,926,12,12,INK,5); circle(102, 922, 6, INK)

def png_bytes():
    raw = bytearray()
    stride = W*3
    for y in range(H):
        raw.append(0)
        raw += px[y*stride:(y+1)*stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

def main():
    draw()
    data = png_bytes()
    candidates = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        candidates.append(Path(env) / "entry.png")
    candidates.append(Path("/output/entry.png"))
    for path in candidates:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return
        except OSError:
            continue
    (Path(__file__).resolve().parent / "entry.png").write_bytes(data)

if __name__ == "__main__":
    main()
