#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Procedural stdlib-only PNG generator (zlib + struct, no PIL/numpy).
A frantic red alarm clock screams through a megaphone and bangs a
frying pan at an enormous orange cat sprawled belly-up on the bed.
The cat covers one ear with a paw, smiles in its sleep, and blows a
drool bubble. No text anywhere. Writes a 1024x1024 PNG to
/output/entry.png (falls back to ./output/entry.png).
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024
CW = W * S

WALL = (38, 92, 104)
WALL_D = (30, 74, 86)
FLOOR = (122, 78, 52)
FLOOR_D = (102, 62, 40)
CREAM = (255, 244, 224)
WHITE = (255, 255, 255)
INK = (43, 32, 28)
RED = (226, 54, 48)
RED_D = (178, 36, 36)
GOLD = (250, 196, 52)
GOLD_D = (222, 158, 24)
ORANGE = (245, 141, 44)
ORANGE_D = (214, 102, 24)
ORANGE_L = (255, 176, 92)
PINK = (247, 150, 158)
PINK_D = (232, 104, 122)
BLUSH = (250, 170, 150)
TEAL = (23, 140, 138)
TEAL_D = (16, 108, 108)
BLANKET = (244, 114, 96)
BLANKET_D = (214, 86, 72)
WOOD = (146, 92, 52)
WOOD_D = (116, 68, 38)
SKY = (168, 222, 242)
SUN = (255, 214, 80)
GREY = (150, 158, 168)
GREY_D = (104, 112, 124)
SWEAT = (120, 205, 245)

canvas = bytearray(bytes(WALL) * (CW * CW))


def hline(x0, x1, y, c):
    if y < 0 or y >= CW:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        hline(int(x * S), int((x + w) * S) - 1, yy, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hline(int(cx - dx), int(cx + dx), y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, rx, ry, thick, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    irx, iry = rx - thick * S, ry - thick * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        ti = (y - cy) / iry if iry > 0 else 2
        if abs(ti) < 1:
            dxi = irx * math.sqrt(1 - ti * ti)
            hline(int(cx - dx), int(cx - dxi), y, c)
            hline(int(cx + dxi), int(cx + dx), y, c)
        else:
            hline(int(cx - dx), int(cx + dx), y, c)


def polygon(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, c)


def rot_ellipse(cx, cy, rx, ry, deg, c):
    a = math.radians(deg)
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    polygon(pts, c)


def thick_line(x0, y0, x1, y1, thick, c):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * S / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)


def arc_line(cx, cy, rx, ry, a0, a1, thick, c):
    steps = 80
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


def burst(cx, cy, r0, r1, n, thick, c, phase=0):
    for i in range(n):
        a = math.radians(phase + 360 * i / n)
        thick_line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                   cx + r1 * math.cos(a), cy + r1 * math.sin(a), thick, c)


def drop(cx, cy, r, c):
    circle(cx, cy, r, c)
    polygon([(cx - r * 0.72, cy - r * 0.3), (cx + r * 0.72, cy - r * 0.3),
             (cx, cy - r * 2.1)], c)


def draw():
    # ---- room: teal wall, floor, morning window ----
    rect(0, 0, 1024, 812, WALL)
    rect(0, 812, 1024, 212, FLOOR)
    for y in range(856, 1024, 52):
        rect(0, y, 1024, 5, FLOOR_D)
    rect(0, 800, 1024, 12, WALL_D)
    # window top-right, sun already up (it is WAY past wake-up)
    rect(724, 56, 244, 252, WOOD_D)
    rect(742, 74, 208, 216, SKY)
    circle(884, 140, 46, SUN)
    burst(884, 140, 58, 78, 8, 9, SUN, 12)
    ellipse(796, 238, 52, 22, WHITE)
    ellipse(838, 224, 42, 20, WHITE)
    rect(838, 74, 14, 216, WOOD_D)
    rect(742, 174, 208, 14, WOOD_D)

    # ---- bed ----
    rect(56, 520, 52, 310, WOOD_D)            # headboard posts
    rect(916, 520, 52, 310, WOOD_D)
    rect(56, 500, 912, 34, WOOD)
    ellipse(512, 872, 486, 66, FLOOR_D)       # shadow
    rect(70, 668, 884, 150, CREAM)            # mattress
    rect(70, 668, 884, 26, WHITE)
    rect(70, 760, 884, 118, BLANKET)          # blanket hanging over side
    for x in range(118, 940, 92):
        rect(x, 760, 12, 118, BLANKET_D)
    rect(70, 760, 884, 16, GOLD)
    # pillow under the cat's head
    rot_ellipse(560, 640, 210, 74, -6, WHITE)
    rot_ellipse(560, 632, 196, 64, -6, (238, 246, 250))

    # ---- the cat: enormous, belly-up, utterly unbothered ----
    # tail curling off the right side of the bed
    arc_line(872, 700, 96, 130, -70, 150, 52, ORANGE)
    arc_line(872, 700, 96, 130, 96, 150, 52, ORANGE_D)
    # body sprawled diagonally
    rot_ellipse(742, 646, 252, 148, -10, ORANGE)
    rot_ellipse(742, 628, 196, 108, -10, ORANGE_L)
    rot_ellipse(748, 640, 150, 82, -10, CREAM)      # belly
    # belly stripes peeking at the edges
    for dx, dy, a in ((-176, -64, -40), (-196, -6, -70), (188, -52, 40),
                      (204, 8, 70)):
        thick_line(742 + dx, 646 + dy, 742 + dx * 0.82, 646 + dy + 34, 17,
                   ORANGE_D)
    # hind paws kicked up in the air, toe beans out
    for px, py, ang in ((916, 520, 24), (838, 462, -14)):
        thick_line(px - 66, py + 96, px, py, 64, ORANGE)
        rot_ellipse(px, py, 58, 46, ang, ORANGE)
        rot_ellipse(px + 6, py + 4, 30, 24, ang, PINK)
        for tx, ty in ((-34, -30), (-10, -42), (16, -40), (36, -24)):
            circle(px + tx, py + ty, 11, PINK)
    # front paw curled contentedly on the belly
    rot_ellipse(664, 596, 66, 40, 32, ORANGE)
    for i in range(3):
        thick_line(692, 572 + i * 18, 716, 582 + i * 18, 7, ORANGE_D)
    # head, sunk into the pillow
    hx, hy = 552, 522
    # ears (one flopped flat over the noisy side)
    polygon([(hx - 118, hy - 74), (hx - 138, hy - 196), (hx - 28, hy - 128)],
             ORANGE)
    polygon([(hx - 104, hy - 96), (hx - 116, hy - 164), (hx - 52, hy - 120)],
             PINK)
    polygon([(hx + 44, hy - 126), (hx + 128, hy - 204), (hx + 132, hy - 66)],
             ORANGE)
    polygon([(hx + 70, hy - 118), (hx + 116, hy - 168), (hx + 116, hy - 92)],
             PINK)
    circle(hx, hy, 146, ORANGE)
    ellipse(hx, hy + 66, 104, 76, ORANGE_L)         # muzzle / cheeks
    ellipse(hx - 104, hy + 44, 34, 22, BLUSH)
    ellipse(hx + 104, hy + 44, 34, 22, BLUSH)
    # forehead stripes
    for dx in (-52, 0, 52):
        thick_line(hx + dx, hy - 140, hx + dx, hy - 96, 16, ORANGE_D)
    # blissfully shut eyes (happy downward arcs)
    arc_line(hx - 66, hy - 34, 40, 30, 15, 165, 13, INK)
    arc_line(hx + 66, hy - 34, 40, 30, 15, 165, 13, INK)
    # tiny nose + smug little smile
    polygon([(hx - 17, hy + 30), (hx + 17, hy + 30), (hx, hy + 50)], PINK_D)
    arc_line(hx - 26, hy + 48, 28, 22, 10, 130, 9, INK)
    arc_line(hx + 26, hy + 48, 28, 22, 50, 170, 9, INK)
    # whiskers, drooping with sleep
    for sx, dy in ((-1, 18), (-1, 44), (1, 18), (1, 44)):
        thick_line(hx + sx * 74, hy + dy, hx + sx * 134, hy + dy + 22, 6,
                   WHITE)
    # drool bubble at the corner of the mouth
    ring(hx + 58, hy + 92, 30, 30, 6, SWEAT)
    circle(hx + 47, hy + 80, 7, WHITE)
    # the other front paw: clamped firmly over the ear facing the clock
    thick_line(hx - 96, hy + 130, hx - 132, hy - 66, 62, ORANGE)
    rot_ellipse(hx - 152, hy - 70, 56, 44, -38, ORANGE)
    for tx, ty in ((-30, -26), (-4, -36), (24, -30)):
        circle(hx - 152 + tx, hy - 70 + ty, 10, PINK)
    # sleep bubbles drifting up from the cat
    for bx, by, br in ((676, 384, 16), (714, 316, 24), (662, 240, 30)):
        ring(bx, by, br, br, 7, (196, 232, 248))
        circle(bx - br * 0.36, by - br * 0.36, br * 0.2, WHITE)

    # ---- the alarm clock: having the worst morning of its life ----
    cx, cy = 216, 486
    # kicking legs + shoes (one planted, one mid-kick toward the cat)
    thick_line(cx - 56, cy + 128, cx - 84, cy + 216, 26, INK)
    rot_ellipse(cx - 78, cy + 228, 48, 22, -6, RED_D)
    thick_line(cx + 58, cy + 122, cx + 142, cy + 176, 26, INK)
    rot_ellipse(cx + 168, cy + 182, 48, 22, 18, RED_D)
    # motion lines by the kicking shoe
    for dy in (-34, 0, 34):
        thick_line(cx + 196, cy + 168 + dy, cx + 238, cy + 156 + dy, 9, GOLD)
    # left arm up high, banging a frying pan with a spoon
    thick_line(cx - 128, cy - 30, cx - 154, cy - 186, 30, INK)
    circle(cx - 154, cy - 192, 24, WHITE)            # glove
    # pan
    rot_ellipse(cx - 98, cy - 292, 58, 58, 0, GREY_D)
    rot_ellipse(cx - 98, cy - 292, 46, 46, 0, GREY)
    rot_ellipse(cx - 98, cy - 292, 32, 32, 0, (188, 196, 206))
    thick_line(cx - 128, cy - 244, cx - 152, cy - 196, 20, INK)  # handle
    burst(cx - 98, cy - 292, 68, 90, 8, 9, GOLD, 20)         # clang!
    # bells on top, rattling
    for sx in (-1, 1):
        thick_line(cx + sx * 62, cy - 128, cx + sx * 104, cy - 182, 20, GREY_D)
        rot_ellipse(cx + sx * 122, cy - 206, 66, 48, sx * 34, GOLD)
        rot_ellipse(cx + sx * 122, cy - 206, 66, 48, sx * 34, GOLD_D)
        rot_ellipse(cx + sx * 116, cy - 216, 52, 34, sx * 34, GOLD)
        circle(cx + sx * 96, cy - 238, 12, WHITE)
    # hammer between the bells, mid-swing
    thick_line(cx, cy - 142, cx + 34, cy - 224, 14, GREY_D)
    circle(cx + 40, cy - 234, 20, RED)
    # ringing arcs off both bells
    arc_line(cx - 150, cy - 206, 96, 96, 130, 230, 11, GOLD)
    arc_line(cx - 150, cy - 206, 128, 128, 140, 220, 11, GOLD)
    arc_line(cx + 150, cy - 206, 96, 96, -50, 50, 11, GOLD)
    arc_line(cx + 150, cy - 206, 128, 128, -40, 40, 11, GOLD)
    # body: red rim, cream face, leaning into the shout
    circle(cx, cy, 158, RED_D)
    circle(cx, cy, 148, RED)
    circle(cx, cy, 124, CREAM)
    # tick marks (no numbers, no text)
    for i in range(12):
        a = math.radians(30 * i)
        big = i % 3 == 0
        r0 = 96 if big else 104
        thick_line(cx + r0 * math.sin(a), cy - r0 * math.cos(a),
                   cx + 116 * math.sin(a), cy - 116 * math.cos(a),
                   11 if big else 7, INK)
    # hands: both pointing accusingly at wake-up o'clock
    thick_line(cx, cy + 2, cx - 40, cy - 34, 13, INK)
    thick_line(cx, cy + 2, cx + 16, cy - 58, 10, RED_D)
    # bulging panicked eyes above the hands
    for sx in (-1, 1):
        circle(cx + sx * 46, cy - 44, 27, WHITE)
        ring(cx + sx * 46, cy - 44, 27, 27, 6, INK)
        circle(cx + sx * 56, cy - 40, 11, INK)       # pupils locked on cat
        circle(cx + sx * 60, cy - 45, 4, WHITE)
        # furious slanted brow
        thick_line(cx + sx * 78, cy - 92, cx + sx * 22, cy - 70, 13, INK)
    # screaming open mouth
    ellipse(cx, cy + 62, 44, 52, (120, 28, 32))
    ellipse(cx, cy + 88, 30, 24, PINK_D)             # tongue
    rect(cx - 34, cy + 14, 68, 20, WHITE)            # teeth
    # sweat flying off in every direction
    for dx, dy, r in ((-168, -96, 15), (-188, -8, 12), (150, -130, 13),
                      (-128, 92, 11), (168, 40, 11)):
        drop(cx + dx, cy + dy, r, SWEAT)

    # ---- megaphone: clock's right arm, blasting the cat's covered ear ----
    thick_line(cx + 128, cy + 34, cx + 168, cy + 6, 30, INK)
    polygon([(cx + 140, cy + 2), (cx + 238, cy - 104), (cx + 262, cy + 26),
             (cx + 162, cy + 58)], TEAL)
    polygon([(cx + 140, cy + 2), (cx + 238, cy - 104), (cx + 248, cy - 44),
             (cx + 152, cy + 30)], TEAL_D)
    rot_ellipse(cx + 250, cy - 39, 22, 70, 10, GOLD)  # flared rim
    rot_ellipse(cx + 250, cy - 39, 12, 56, 10, (120, 84, 20))
    circle(cx + 170, cy + 4, 25, WHITE)              # glove gripping it
    # sound arcs slamming into the paw over the cat's ear... and bouncing off
    arc_line(cx + 262, cy - 39, 40, 58, -54, 54, 11, RED)
    arc_line(cx + 262, cy - 39, 74, 96, -48, 48, 11, GOLD)

def main():
    draw()
    # downsample 2x -> 1024x1024 with box averaging
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * CW * 3
        row1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for ch in range(3):
                raw.append((canvas[i0 + ch] + canvas[i0 + 3 + ch] +
                            canvas[i1 + ch] + canvas[i1 + 3 + ch]) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
    with open(out, "wb") as f:
        f.write(png)
    print(out, len(png), "bytes")


if __name__ == "__main__":
    main()
