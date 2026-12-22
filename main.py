#!/usr/bin/env python3
"""Corgi astronaut slurping ramen in zero gravity — one 1024x1024 PNG."""
import math
import os
from PIL import Image, ImageDraw

S = 2  # supersample, then downscale for smooth edges
W = 1024
INK = (24, 32, 64)
CREAM = (255, 248, 232)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), (10, 18, 48))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill, outline=None, width=7):
        self.d.ellipse(box(*b), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=7):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def rrect(self, b, rad, fill, outline=None, width=7):
        self.d.rounded_rectangle(box(*b), radius=sc(rad), fill=fill,
                                 outline=outline, width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=None, width=7):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.line(seq + [seq[0]], outline, width)

    def line(self, seq, fill, width=7):
        p = pts(seq)
        self.d.line(p, fill=fill, width=sc(width), joint="curve")
        r = width / 2
        for x, y in seq:
            self.circle(x, y, r, fill)

    def arc(self, b, a0, a1, fill, width=7):
        self.d.arc(box(*b), a0, a1, fill=fill, width=sc(width))

    def bezier(self, p0, p1, p2, p3, fill, width=7, n=48):
        seq = []
        for i in range(n + 1):
            t = i / n
            u = 1 - t
            x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
            y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
            seq.append((x, y))
        self.line(seq, fill, width)
        return seq


def gradient(c):
    top, bot = (16, 26, 72), (38, 74, 110)
    for y in range(W):
        t = y / W
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        c.d.rectangle([0, sc(y), W * S, sc(y + 1)], fill=col)


def stars(c, x0, y0, x1, y1, count, seed=7):
    for i in range(count):
        x = x0 + ((i * 173 + seed * 61) % max(1, int(x1 - x0)))
        y = y0 + ((i * 269 + seed * 97) % max(1, int(y1 - y0)))
        r = 1.6 + (i % 4) * 0.9
        a = 120 + (i % 5) * 28
        c.circle(x, y, r, (255, 246, 205, min(255, a)))
        if i % 9 == 0:
            c.line([(x - 9, y), (x + 9, y)], (255, 246, 205, 150), 2.5)
            c.line([(x, y - 9), (x, y + 9)], (255, 246, 205, 150), 2.5)


def window(c):
    cx, cy, r = 706, 342, 336
    # cabin wall panel behind
    c.rrect((38, 38, 986, 986), 46, None, (90, 140, 175, 110), 5)
    # porthole frame
    c.circle(cx, cy, r, (154, 178, 198), INK, 10)
    c.circle(cx, cy, r - 26, (104, 132, 158), INK, 6)
    # clipped space + Earth view
    layer = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(cx - r + 48, cy - r + 48, cx + r - 48, cy + r - 48),
               fill=(7, 16, 54, 255))
    sub = Canvas.__new__(Canvas)
    sub.img, sub.d = layer, ld
    stars(sub, cx - 270, cy - 270, cx + 270, cy + 270, 90, seed=3)
    # Earth: big blue limb rising from lower right of the porthole
    sub.circle(884, 668, 372, (38, 118, 205), (140, 220, 255), 7)
    sub.circle(884, 668, 340, (52, 142, 222))
    # continents
    for (x, y, rx, ry) in [(760, 492, 92, 58), (822, 522, 62, 44), (716, 536, 54, 38),
                           (918, 626, 86, 62), (862, 660, 56, 42), (660, 648, 66, 52),
                           (706, 688, 48, 36)]:
        sub.ellipse((x - rx, y - ry, x + rx, y + ry), (74, 190, 128))
    # cloud swirls
    for (x, y, wdt) in [(720, 520, 150), (880, 486, 120), (790, 640, 170),
                        (950, 660, 110), (650, 660, 100)]:
        sub.ellipse((x - wdt / 2, y - 17, x + wdt / 2, y + 17), (255, 255, 255, 205))
        sub.ellipse((x - wdt / 4, y - 30, x + wdt / 4, y + 8), (255, 255, 255, 190))
    # atmosphere glow arc
    sub.arc((884 - 386, 668 - 386, 884 + 386, 668 + 386), 150, 300,
            (150, 226, 255, 220), 12)
    mask = Image.new("L", (W * S, W * S), 0)
    ImageDraw.Draw(mask).ellipse(box(cx - r + 48, cy - r + 48, cx + r - 48, cy + r - 48),
                                 fill=255)
    c.img.paste(layer, (0, 0), mask)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # glass sheen + rivets
    c.arc((cx - r + 78, cy - r + 78, cx + r - 78, cy + r - 78), 185, 258,
          (255, 255, 255, 120), 20)
    for k in range(12):
        a = math.radians(k * 30 + 12)
        x, y = cx + (r - 13) * math.cos(a), cy + (r - 13) * math.sin(a)
        c.circle(x, y, 9, (222, 234, 244), INK, 4)
    # warm cabin light strip, top-left
    c.rrect((66, 70, 330, 104), 17, (255, 214, 130), INK, 6)
    c.rrect((84, 80, 312, 94), 7, (255, 240, 190))
    stars(c, 40, 130, 330, 430, 22, seed=11)


def corgi(c):
    # --- tail + far leg behind the suit ---
    c.ellipse((196, 690, 300, 790), (238, 146, 64), INK, 8)          # stubby tail
    c.ellipse((222, 712, 286, 772), CREAM)
    # --- suit body, tilted by the pose of the limbs ---
    c.ellipse((252, 452, 612, 792), (244, 248, 252), INK, 10)
    c.ellipse((316, 540, 560, 768), (255, 255, 255), (176, 196, 214), 6)  # belly
    # orange suit stripes
    c.arc((268, 470, 596, 776), 96, 168, (245, 124, 52), 26)
    c.arc((268, 470, 596, 776), 18, 74, (245, 124, 52), 26)
    # chest control pack
    c.rrect((372, 596, 508, 700), 22, (52, 84, 128), INK, 7)
    for (x, y, col) in [(404, 630, (255, 92, 92)), (440, 630, (96, 220, 150)),
                        (476, 630, (255, 205, 84)), (404, 668, (120, 200, 255)),
                        (440, 668, (255, 150, 200))]:
        c.circle(x, y, 13, col, INK, 4)
    c.rrect((462, 654, 492, 682), 6, (220, 240, 255), INK, 4)
    # paw mission patch
    c.circle(548, 560, 34, (255, 205, 84), INK, 6)
    c.ellipse((534, 548, 562, 578), (160, 84, 40))
    for dx, dy in [(-20, -14), (-7, -22), (8, -22), (20, -13)]:
        c.ellipse((548 + dx - 8, 560 + dy - 8, 548 + dx + 8, 560 + dy + 8), (160, 84, 40))
    # air hose looping weightless from pack to helmet ring
    c.bezier((392, 620), (250, 600), (238, 470), (330, 452), (120, 170, 205), 22)
    c.bezier((392, 620), (250, 600), (238, 470), (330, 452), (190, 220, 245), 9)

    # --- legs kicking in zero gravity, orange boots ---
    c.line([(348, 752), (286, 812), (306, 862)], (244, 248, 252), 74)
    c.ellipse((238, 824, 366, 906), (245, 124, 52), INK, 9)          # left boot
    c.rrect((238, 874, 366, 906), 14, (196, 84, 36), INK, 6)
    c.line([(512, 758), (588, 796), (606, 844)], (244, 248, 252), 74)
    c.ellipse((548, 800, 682, 880), (245, 124, 52), INK, 9)          # right boot
    c.rrect((548, 848, 682, 880), 14, (196, 84, 36), INK, 6)
    for x in (272, 308, 584, 622):
        c.line([(x, 842), (x, 868)], (255, 220, 190), 7)

    # --- left arm waving up ---
    c.line([(300, 548), (196, 452)], (244, 248, 252), 66)
    c.circle(184, 438, 46, (245, 124, 52), INK, 8)                   # glove
    for dx, dy in [(-34, -30), (-10, -44), (16, -40)]:
        c.line([(184 + dx * 0.4, 438 + dy * 0.4), (184 + dx, 438 + dy)],
               (245, 124, 52), 24)
    # --- right arm reaching for the chopsticks ---
    c.line([(566, 580), (664, 540)], (244, 248, 252), 66)
    c.circle(676, 536, 44, (245, 124, 52), INK, 8)

    # --- head inside the helmet ---
    # ears first (tall corgi ears, pink inside)
    c.poly([(322, 330), (300, 168), (404, 252)], (238, 146, 64), INK, 9)
    c.poly([(330, 306), (322, 214), (378, 262)], (255, 176, 178))
    c.poly([(548, 330), (574, 168), (468, 252)], (238, 146, 64), INK, 9)
    c.poly([(540, 306), (552, 214), (494, 262)], (255, 176, 178))
    # face
    c.ellipse((296, 238, 580, 540), (246, 166, 82), INK, 9)
    c.ellipse((350, 356, 548, 542), CREAM)                           # muzzle blaze
    c.ellipse((398, 252, 478, 420), CREAM)                           # forehead blaze
    c.circle(340, 442, 30, (255, 160, 150, 170))                     # cheeks
    c.circle(540, 442, 30, (255, 160, 150, 170))
    # eyes: bright, glancing right at the noodles
    for cx in (386, 496):
        c.ellipse((cx - 30, 348, cx + 30, 420), (255, 255, 255), INK, 6)
        c.circle(cx + 11, 388, 17, (38, 30, 44))
        c.circle(cx + 17, 380, 6, (255, 255, 255))
    c.arc((348, 316, 424, 366), 200, 330, INK, 9)                    # happy brows
    c.arc((458, 316, 534, 366), 210, 340, INK, 9)
    # nose + slurping mouth (small O the noodle dives into)
    c.ellipse((420, 428, 478, 472), (52, 36, 48), INK, 5)
    c.ellipse((434, 436, 458, 452), (255, 255, 255, 200))
    c.circle(498, 502, 21, (122, 52, 52), INK, 6)
    c.circle(498, 508, 11, (255, 130, 140))
    c.arc((398, 462, 492, 528), 18, 128, INK, 8)                     # grin line
    # helmet bubble + ring
    c.circle(438, 368, 206, (190, 228, 255, 46), (210, 238, 255), 10)
    c.arc((438 - 206, 368 - 206, 438 + 206, 368 + 206), 168, 262,
          (255, 255, 255, 190), 18)
    c.arc((438 - 178, 368 - 178, 438 + 178, 368 + 178), 196, 244,
          (255, 255, 255, 150), 10)
    c.rrect((330, 528, 548, 580), 24, (154, 178, 198), INK, 8)       # neck ring
    for x in (368, 438, 508):
        c.circle(x, 554, 10, (222, 234, 244), INK, 4)


def ramen(c):
    cup_x, cup_y = 786, 656
    # broth droplets + green onions drifting away from the cup
    for (x, y, r) in [(660, 700, 13), (918, 560, 11), (946, 700, 15),
                      (700, 806, 10), (884, 820, 12), (626, 620, 9)]:
        c.circle(x, y, r, (255, 176, 72), (196, 110, 30), 4)
        c.circle(x - r * 0.35, y - r * 0.35, r * 0.32, (255, 240, 205))
    for (x, y) in [(688, 756), (930, 632), (852, 848), (646, 664)]:
        c.circle(x, y, 11, (96, 200, 110), (46, 140, 70), 4)
        c.circle(x, y, 5, (220, 255, 220))
    # floating narutomaki + half egg, escaped from the cup
    c.circle(918, 438, 34, (255, 250, 242), INK, 6)
    seq = []
    for i in range(60):
        t = i / 59
        a = t * math.pi * 5
        rr = 3 + t * 22
        seq.append((918 + rr * math.cos(a), 438 + rr * math.sin(a)))
    c.line(seq, (255, 120, 150), 7)
    c.ellipse((612, 756, 692, 828), (255, 250, 242), INK, 6)
    c.circle(652, 792, 21, (255, 176, 40), (214, 128, 20), 4)

    # cup body
    c.poly([(cup_x - 118, cup_y), (cup_x + 118, cup_y),
            (cup_x + 88, cup_y + 196), (cup_x - 88, cup_y + 196)],
           (255, 250, 240), INK, 9)
    c.poly([(cup_x - 108, cup_y + 66), (cup_x + 108, cup_y + 66),
            (cup_x + 100, cup_y + 122), (cup_x - 100, cup_y + 122)],
           (232, 62, 62))
    c.circle(cup_x, cup_y + 94, 30, (255, 214, 84), INK, 5)
    c.ellipse((cup_x - 14, cup_y + 84, cup_x + 14, cup_y + 108), (160, 84, 40))
    for dx, dy in [(-20, -12), (-7, -20), (8, -20), (20, -11)]:
        c.ellipse((cup_x + dx - 7, cup_y + 94 + dy - 7,
                   cup_x + dx + 7, cup_y + 94 + dy + 7), (160, 84, 40))
    # broth surface + noodle mound
    c.ellipse((cup_x - 124, cup_y - 40, cup_x + 124, cup_y + 40),
              (255, 186, 84), INK, 9)
    c.ellipse((cup_x - 96, cup_y - 30, cup_x + 96, cup_y + 26), (255, 205, 110))
    for k in range(7):
        y = cup_y - 22 + k * 8
        c.arc((cup_x - 88 + (k % 3) * 18, y - 16, cup_x + 30 + (k % 3) * 18, y + 20),
              0, 360, (255, 232, 150), 7)
    # weightless noodle loops rising from cup to sticks to mouth
    c.bezier((790, 620), (742, 512), (842, 470), (806, 596), (255, 226, 140), 11)
    c.bezier((822, 624), (884, 528), (772, 452), (828, 600), (255, 238, 170), 10)
    c.bezier((762, 626), (700, 540), (760, 486), (742, 606), (255, 218, 124), 10)
    # the hero strand: one long noodle from the sticks straight to the slurp
    c.bezier((800, 592), (700, 470), (610, 560), (516, 500), (255, 230, 148), 12)
    c.bezier((812, 604), (716, 506), (624, 586), (522, 512), (255, 240, 180), 9)
    # chopsticks on top of the loops, glove gripping their ends
    c.line([(664, 512), (818, 612)], (110, 62, 30), 16)
    c.line([(676, 548), (842, 624)], (150, 92, 48), 16)
    c.circle(666, 530, 42, (245, 124, 52), INK, 8)
    c.arc((636, 500, 696, 560), 300, 80, (196, 84, 36), 8)
    # steam curls drifting sideways (no up in space)
    for (x, y) in [(700, 452), (880, 420)]:
        c.bezier((x, y), (x - 34, y - 40), (x + 36, y - 66), (x - 6, y - 108),
                 (255, 255, 255, 150), 9)


def main():
    c = Canvas()
    gradient(c)
    window(c)
    # floor shadow glow under the floating corgi (soft, no gravity)
    c.ellipse((260, 916, 640, 964), (8, 14, 40, 46))
    corgi(c)
    ramen(c)
    # a few foreground sparkles
    stars(c, 60, 560, 240, 900, 14, seed=23)
    img = c.img.resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
