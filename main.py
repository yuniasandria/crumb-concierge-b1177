#!/usr/bin/env python3
"""Crumb Concierge - a wordless guard-dog snack heist, drawn with stdlib only.

The proud guard dog salutes and holds the ladder while a masked raccoon
empties the cookie jar into an overflowing sack. No text anywhere.
Output: ENTRY_OUT (file or directory) or /output/entry.png, 1024x1024.
"""
import math
import os
import struct
import zlib

W = H = 1024
INK = (43, 32, 28)
CREAM = (255, 243, 214)
FLOOR = (247, 214, 156)
WOOD = (176, 106, 52)
WOOD_D = (140, 79, 36)
WOOD_L = (214, 150, 88)
DOG = (232, 168, 92)
DOG_D = (122, 72, 38)
BELLY = (255, 231, 196)
PINK = (244, 114, 140)
BLUSH = (250, 178, 160)
NAVY = (38, 64, 120)
RED = (214, 48, 49)
GOLD = (250, 190, 40)
GRAY = (128, 134, 148)
GRAY_D = (70, 74, 88)
GLASS = (186, 226, 238)
COOKIE = (222, 160, 84)
CHIP = (92, 52, 28)
SACK = (160, 110, 64)
WHITE = (255, 255, 255)

px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def bbox(x0, y0, x1, y1):
    return (max(0, int(math.floor(x0))), max(0, int(math.floor(y0))),
            min(W - 1, int(math.ceil(x1))), min(H - 1, int(math.ceil(y1))))


def ellipse(cx, cy, rx, ry, c, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK)
    x0, y0, x1, y1 = bbox(cx - rx, cy - ry, cx + rx, cy + ry)
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        if dy * dy >= 1:
            continue
        span = rx * math.sqrt(1 - dy * dy)
        for x in range(max(x0, int(cx - span)), min(x1, int(cx + span)) + 1):
            put(x, y, c)


def disc(cx, cy, r, c, outline=0):
    ellipse(cx, cy, r, r, c, outline)


def capsule(xa, ya, xb, yb, r, c, outline=0):
    if outline:
        capsule(xa, ya, xb, yb, r + outline, INK)
    x0, y0, x1, y1 = bbox(min(xa, xb) - r, min(ya, yb) - r,
                          max(xa, xb) + r, max(ya, yb) + r)
    dx, dy = xb - xa, yb - ya
    ln2 = dx * dx + dy * dy or 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = max(0.0, min(1.0, ((x - xa) * dx + (y - ya) * dy) / ln2))
            ex, ey = xa + t * dx - x, ya + t * dy - y
            if ex * ex + ey * ey <= r * r:
                put(x, y, c)


def polygon(pts, c, outline=0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        nodes = []
        for i in range(len(pts)):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % len(pts)]
            if (ya <= y < yb) or (yb <= y < ya):
                nodes.append(xa + (y - ya) * (xb - xa) / (yb - ya))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W - 1, int(nodes[i + 1])) + 1):
                put(x, y, c)
    if outline:
        for i in range(len(pts)):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % len(pts)]
            capsule(xa, ya, xb, yb, outline, INK)


def rrect(x0, y0, x1, y1, r, c, outline=0):
    if outline:
        rrect(x0 - outline, y0 - outline, x1 + outline, y1 + outline, r + outline, INK)
    for y in range(max(0, int(y0)), min(H - 1, int(y1)) + 1):
        for x in range(max(0, int(x0)), min(W - 1, int(x1)) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                put(x, y, c)


def arc(cx, cy, r, a0, a1, width, c):
    x0, y0, x1, y1 = bbox(cx - r - width, cy - r - width, cx + r + width, cy + r + width)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= width / 2:
                a = math.degrees(math.atan2(y - cy, x - cx)) % 360
                lo, hi = a0 % 360, a1 % 360
                if (lo <= a <= hi) if lo <= hi else (a >= lo or a <= hi):
                    put(x, y, c)


def cookie(cx, cy, r):
    disc(cx, cy, r, COOKIE, outline=6)
    for fx, fy in ((-0.35, -0.3), (0.3, -0.45), (0.05, 0.1), (-0.45, 0.35), (0.45, 0.3)):
        disc(cx + fx * r, cy + fy * r, max(4, r * 0.16), CHIP)


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    polygon(pts, c, outline=4)


def draw():
    # backdrop: plain bright wall + floor band
    for y in range(H):
        c = CREAM if y < 838 else FLOOR
        row = bytes(c) * W
        px[y * W * 3:(y + 1) * W * 3] = row
    capsule(0, 838, W, 838, 5, INK)

    # counter on the right: slab, cabinet, two doors with knobs
    rrect(596, 428, 996, 472, 14, WOOD_L, outline=7)
    rrect(622, 472, 972, 838, 10, WOOD, outline=7)
    rrect(648, 506, 786, 800, 12, WOOD_D, outline=6)
    rrect(812, 506, 946, 800, 12, WOOD_D, outline=6)
    disc(762, 650, 13, GOLD, outline=5)
    disc(836, 650, 13, GOLD, outline=5)

    # tipped cookie jar on the counter, red lid popped off
    ellipse(852, 362, 96, 72, GLASS, outline=7)
    ellipse(934, 362, 26, 58, (120, 180, 205), outline=6)
    cookie(812, 338, 30)
    cookie(858, 386, 27)
    cookie(880, 322, 24)
    # cookies stay visible through the glass; one white sheen arc sells it
    arc(852, 362, 82, 155, 245, 10, WHITE)
    arc(852, 362, 64, 170, 230, 6, WHITE)
    ellipse(934, 362, 26, 58, (120, 180, 205), outline=6)
    ellipse(966, 452, 44, 16, RED, outline=6)   # lid on the counter edge
    disc(966, 438, 12, RED, outline=5)

    # ladder leaning diagonally up to the counter
    capsule(452, 862, 648, 452, 17, WOOD_D, outline=6)
    capsule(548, 862, 744, 452, 17, WOOD_D, outline=6)
    for i in range(5):
        t = i / 4.0
        ya = 790 - t * 268
        capsule(478 + t * 196, ya, 574 + t * 196, ya, 13, WOOD_L, outline=5)

    # raccoon striped tail hanging down the ladder's left side
    tail = [(618, 452), (578, 516), (548, 584), (540, 652)]
    for i in range(len(tail) - 1):
        capsule(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1],
                30 - i * 4, GRAY if i % 2 == 0 else GRAY_D, outline=5)

    # overflowing snack sack on the raccoon's back
    ellipse(566, 372, 72, 92, SACK, outline=7)
    polygon([(522, 300), (612, 300), (588, 252), (546, 252)], SACK, outline=6)
    cookie(540, 262, 30)
    cookie(592, 250, 33)
    cookie(566, 224, 28)
    arc(566, 372, 52, 20, 160, 7, WOOD_D)

    # dog tail + wag arcs (behind body)
    capsule(452, 742, 548, 664, 34, DOG, outline=7)
    disc(552, 660, 30, DOG_D, outline=6)
    arc(560, 640, 66, 300, 30, 9, INK)
    arc(560, 640, 96, 305, 25, 9, INK)

    # dog feet and body
    ellipse(196, 862, 86, 36, DOG, outline=7)
    ellipse(420, 862, 86, 36, DOG, outline=7)
    ellipse(302, 648, 196, 214, DOG, outline=8)
    ellipse(302, 690, 122, 148, BELLY)
    # arm holding the ladder steady
    capsule(448, 664, 566, 606, 40, DOG, outline=7)
    ellipse(578, 602, 46, 38, BELLY, outline=7)
    for fx in (-22, 0, 22):
        capsule(578 + fx, 580, 578 + fx, 600, 5, INK)
    # saluting arm raised clear of the ear so the salute reads instantly
    capsule(452, 566, 548, 398, 40, DOG, outline=7)
    ellipse(556, 376, 50, 42, BELLY, outline=7)
    for fx in (-25, 0, 25):
        capsule(556 + fx, 350, 556 + fx, 372, 5, INK)

    # dog head: floppy ears, big proud face
    ellipse(148, 348, 56, 128, DOG_D, outline=7)
    ellipse(456, 348, 56, 128, DOG_D, outline=7)
    disc(302, 332, 168, DOG, outline=8)
    ellipse(302, 408, 98, 72, BELLY, outline=6)
    ellipse(302, 372, 40, 28, INK)                    # nose
    disc(288, 362, 10, WHITE)
    arc(262, 414, 42, 15, 95, 8, INK)                 # grin
    arc(342, 414, 42, 85, 165, 8, INK)
    ellipse(336, 472, 30, 46, PINK, outline=6)        # tongue lolling out
    capsule(336, 448, 336, 492, 4, (200, 70, 100))
    arc(232, 322, 34, 200, 340, 11, INK)              # eyes squeezed shut, proud
    arc(372, 322, 34, 200, 340, 11, INK)
    arc(232, 272, 30, 210, 330, 9, DOG_D)             # brows raised
    arc(372, 272, 30, 210, 330, 9, DOG_D)
    disc(196, 396, 26, BLUSH)
    disc(408, 396, 26, BLUSH)

    # backwards cap: dome + brim pointing back, plain badge disc
    for y in range(96, 216):
        for x in range(150, 420):
            if (x - 282) ** 2 + (y - 214) ** 2 <= 118 ** 2 and y <= 214:
                put(x, y, NAVY)
    arc(282, 214, 118, 180, 360, 13, INK)
    ellipse(158, 222, 74, 24, NAVY, outline=7)        # brim at the back
    disc(282, 92, 18, RED, outline=5)                 # button
    disc(352, 168, 26, GOLD, outline=6)               # plain badge, no letters
    star(352, 168, 15, WHITE)

    # collar + plain gold badge on the chest
    arc(302, 470, 128, 25, 155, 30, RED)
    disc(302, 592, 40, GOLD, outline=7)
    star(302, 592, 24, WHITE)

    # raccoon body perched at the ladder top, level with the counter
    ellipse(688, 392, 92, 104, GRAY, outline=7)
    ellipse(688, 428, 56, 66, (214, 218, 228))
    capsule(622, 452, 664, 492, 26, GRAY, outline=6)  # foot braced on a rung
    ellipse(672, 496, 36, 24, GRAY_D, outline=6)
    capsule(756, 420, 806, 470, 26, GRAY, outline=6)  # paw reaching to the jar
    ellipse(814, 474, 34, 26, GRAY_D, outline=6)
    # head with mask, bulging cookie-stuffed cheeks
    polygon([(624, 238), (646, 168), (692, 222)], GRAY, outline=6)
    polygon([(752, 238), (730, 168), (684, 222)], GRAY, outline=6)
    polygon([(640, 226), (650, 192), (674, 220)], PINK)
    polygon([(736, 226), (726, 192), (702, 220)], PINK)
    disc(688, 286, 84, GRAY, outline=7)
    ellipse(688, 282, 78, 38, GRAY_D)                 # bandit mask
    disc(622, 336, 42, (214, 218, 228), outline=6)    # stuffed cheek L
    disc(754, 336, 42, (214, 218, 228), outline=6)    # stuffed cheek R
    ellipse(688, 340, 44, 34, WHITE, outline=5)       # muzzle
    ellipse(688, 326, 16, 12, INK)                    # nose
    arc(688, 338, 26, 25, 155, 7, INK)                # smug grin
    disc(656, 282, 17, WHITE)
    disc(720, 282, 17, WHITE)
    disc(662, 286, 8, INK)                            # pupils glancing at loot
    disc(726, 286, 8, INK)
    disc(665, 282, 3, WHITE)
    disc(729, 282, 3, WHITE)
    for cx, cy in ((610, 322), (632, 352), (748, 318), (766, 350)):
        disc(cx, cy, 6, CHIP)                         # crumbs on the cheeks
    # paw triumphantly holding a cookie aloft
    capsule(762, 372, 812, 306, 26, GRAY, outline=6)
    cookie(828, 282, 40)
    ellipse(806, 316, 30, 24, GRAY_D, outline=6)

    # cookie conveyor: three cookies riding the rungs down toward the sack
    cookie(722, 490, 30)
    cookie(673, 557, 30)
    cookie(624, 624, 30)
    for cx, cy in ((742, 528), (682, 608), (622, 688), (880, 470), (920, 486)):
        disc(cx, cy, 7, CHIP)

    # sparkles of pure pride
    star(96, 128, 30, GOLD)
    star(520, 120, 24, GOLD)
    star(946, 140, 28, GOLD)
    star(108, 560, 22, GOLD)


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out = os.environ.get("ENTRY_OUT") or "/output/entry.png"
    if not out.lower().endswith(".png"):
        out = os.path.join(out, "entry.png")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
