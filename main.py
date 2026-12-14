#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot proudly hoists its first sourdough.

Pure-stdlib procedural illustration. Draws a 1024x1024 scene into an RGB
buffer with hand-rolled raster helpers and encodes the PNG by hand.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


# ---------------------------------------------------------------- raster core
def blend_px(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        if alpha >= 255:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            inv = 255 - alpha
            buf[i] = (color[0] * alpha + buf[i] * inv) // 255
            buf[i + 1] = (color[1] * alpha + buf[i + 1] * inv) // 255
            buf[i + 2] = (color[2] * alpha + buf[i + 2] * inv) // 255


def hspan(x0, x1, y, color, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    if alpha >= 255:
        row = bytes(color) * (x1 - x0 + 1)
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row
    else:
        for x in range(x0, x1 + 1):
            blend_px(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    y0 = max(0, int(cy - ry))
    y1 = min(H - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        hspan(cx - dx, cx + dx, y, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def soft_disc(cx, cy, r, color, peak_alpha):
    """Radial falloff disc, drawn as many stacked translucent ellipses
    so the gradient stays smooth with no visible banding rings."""
    steps = 38 if r <= 130 else 22
    for s in range(steps, 0, -1):
        rr = r * s / steps
        a = int(peak_alpha * (1.0 - s / (steps + 1)) ** 1.6)
        if a > 0:
            ellipse(cx, cy, rr, rr, color, min(255, a))


def polygon(points, color, alpha=255):
    ys = [p[1] for p in points]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = points[i]
            x2, yy2 = points[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(xs[i], xs[i + 1], y, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=255):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / max(2.0, width * 0.3)))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def quad_curve(p0, p1, p2, width, color, alpha=255):
    steps = 60
    prev = p0
    for s in range(1, steps + 1):
        t = s / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        thick_line(prev[0], prev[1], x, y, width, color, alpha)
        prev = (x, y)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=255):
    steps = 64
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def rounded_rect(x0, y0, x1, y1, r, color, alpha=255):
    for y in range(int(y0), int(y1) + 1):
        inset = 0
        if y < y0 + r:
            inset = r - math.sqrt(max(0.0, r * r - (y - (y0 + r)) ** 2))
        elif y > y1 - r:
            inset = r - math.sqrt(max(0.0, r * r - (y - (y1 - r)) ** 2))
        hspan(x0 + inset, x1 - inset, y, color, alpha)


def lerp_color(c0, c1, t):
    return tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))


# deterministic speckle generator (own tiny LCG, fixed seed)
_seed = 987654321


def rnd():
    global _seed
    _seed = (_seed * 1103515245 + 12345) % (2 ** 31)
    return _seed / 2 ** 31


def speckles(cx, cy, rx, ry, count, color, rmax=5, alpha=200):
    for _ in range(count):
        a = rnd() * math.tau
        d = math.sqrt(rnd())
        x = cx + math.cos(a) * rx * d
        y = cy + math.sin(a) * ry * d
        circle(x, y, 1.5 + rnd() * rmax, color, int(alpha * (0.45 + 0.55 * rnd())))


# ------------------------------------------------------------------- palette
INK = (64, 38, 34)          # warm dark outline
TEAL = (63, 158, 152)
TEAL_DARK = (38, 110, 110)
TEAL_LIGHT = (128, 205, 192)
CREAM = (255, 240, 214)
CREAM_SHADE = (238, 210, 172)
APRON = (252, 246, 232)
APRON_SHADE = (226, 208, 182)
FLOUR = (255, 252, 246)
CRUST = (198, 116, 44)
CRUST_DARK = (150, 80, 30)
CRUST_LIGHT = (236, 170, 86)
SCORE = (250, 226, 176)
WOOD = (166, 106, 60)
WOOD_DARK = (120, 70, 38)
PINK = (248, 150, 138)
GLOW = (140, 240, 230)


# --------------------------------------------------------------------- scene
def draw_background():
    # warm wall gradient, dusky plum up top melting into amber
    top, mid, low = (110, 64, 78), (214, 128, 92), (238, 168, 108)
    for y in range(0, 812):
        t = y / 812
        c = lerp_color(top, mid, t / 0.55) if t < 0.55 else lerp_color(mid, low, (t - 0.55) / 0.45)
        hspan(0, W - 1, y, c)
    # wooden floor with plank seams
    for y in range(812, H):
        t = (y - 812) / (H - 812)
        hspan(0, W - 1, y, lerp_color((168, 104, 62), (116, 66, 38), t))
    for i, y in enumerate(range(812, H, 46)):
        hspan(0, W - 1, y, (96, 54, 30), 150)
        for x in range((i * 173) % 340, W, 340):
            for yy in range(y, min(H, y + 46)):
                hspan(x, x + 3, yy, (96, 54, 30), 110)

    # big round window halo behind the hero (cheap stepped halo rings)
    circle(512, 420, 362, (255, 214, 150), 52)
    circle(512, 420, 340, (255, 220, 162), 72)
    circle(512, 420, 318, (255, 228, 178))
    circle(512, 420, 318, (255, 240, 200), 90)
    arc(512, 420, 318, 318, 0, math.tau, 20, (122, 72, 48))
    # mullions, kept faint so the silhouette stays clean
    thick_line(512, 110, 512, 730, 12, (160, 100, 66), 48)
    thick_line(202, 420, 822, 420, 12, (160, 100, 66), 48)
    # evening sky tint + a couple of early stars in the window corners
    ellipse(512, 240, 290, 130, (250, 190, 140), 70)
    for sx, sy in ((300, 210), (720, 190), (780, 300), (250, 330)):
        circle(sx, sy, 4, (255, 250, 230), 170)

    # low-contrast shelves with jars at both edges, kept dim and small
    # so the robot stays the one obvious focal point
    for side in (0, 1):
        x0 = 24 if side == 0 else 844
        for sy in (392, 580):
            rounded_rect(x0, sy, x0 + 156, sy + 13, 6, (104, 58, 44), 130)
            for j in range(3):
                jx = x0 + 18 + j * 48
                jh = 42 + ((j * 29 + sy) % 24)
                rounded_rect(jx, sy - jh, jx + 32, sy, 9,
                             (140, 84, 70) if j % 2 else (96, 120, 112), 115)
                rounded_rect(jx + 7, sy - jh - 10, jx + 25, sy - jh, 4, (90, 52, 40), 115)

    # pendant lamps glowing softly in the top corners
    for lx in (104, 920):
        thick_line(lx, 0, lx, 70, 6, (70, 42, 40))
        polygon([(lx - 44, 120), (lx + 44, 120), (lx + 20, 68), (lx - 20, 68)], (88, 120, 116))
        soft_disc(lx, 146, 88, (255, 206, 130), 95)
        circle(lx, 128, 14, (255, 232, 170))


def draw_props():
    # ground shadow pooling under the robot
    ellipse(512, 916, 300, 46, (70, 36, 26), 120)
    ellipse(512, 910, 230, 34, (70, 36, 26), 110)

    # tipped flour sack, lower left, spilling a white puddle
    ellipse(168, 902, 128, 30, FLOUR, 235)
    ellipse(128, 894, 74, 22, FLOUR, 235)
    polygon([(96, 902), (120, 782), (196, 742), (258, 800), (238, 902)], (216, 188, 146))
    polygon([(120, 782), (196, 742), (258, 800), (226, 824), (150, 812)], (196, 164, 120))
    ellipse(196, 772, 62, 30, FLOUR)                 # flour heaped at the mouth
    ellipse(178, 760, 36, 20, FLOUR)
    thick_line(128, 838, 240, 826, 6, (168, 128, 88), 170)   # sack seam
    # rolled cuff + stamped wheat mark so it reads as a flour sack
    arc(196, 772, 62, 30, 0.05 * math.pi, 0.95 * math.pi, 9, (176, 140, 96))
    thick_line(178, 884, 178, 852, 5, (176, 128, 76))
    for s in (-1, 1):
        for k in range(3):
            thick_line(178, 878 - k * 8, 178 + s * 15, 868 - k * 8, 6, (196, 148, 84))
    speckles(190, 880, 130, 34, 46, FLOUR, 4, 220)

    # mixing bowl, lower right, flour mound + wooden spoon resting in it
    ellipse(862, 906, 118, 26, (70, 36, 26), 110)
    thick_line(884, 812, 952, 706, 17, WOOD)
    ellipse(958, 696, 24, 34, WOOD)
    ellipse(862, 820, 112, 34, TEAL_DARK)
    ellipse(862, 812, 112, 32, FLOUR)                # flour surface
    ellipse(846, 796, 58, 26, FLOUR)
    polygon([(750, 820), (974, 820), (936, 902), (788, 902)], TEAL)
    polygon([(750, 820), (974, 820), (958, 856), (766, 856)], TEAL_LIGHT, 120)
    speckles(862, 892, 120, 26, 30, FLOUR, 4, 200)


def draw_robot():
    # stubby legs and proudly planted feet
    for fx in (428, 596):
        rounded_rect(fx - 34, 806, fx + 34, 886, 26, TEAL_DARK)
        ellipse(fx, 900, 78, 30, INK)
        ellipse(fx, 894, 74, 28, TEAL_DARK)
        ellipse(fx - 18, 884, 34, 13, TEAL_LIGHT, 130)

    # arms raised high and bowed well out past the head, so the hoisting
    # pose reads at a glance. Dark underlay first for a bold silhouette.
    for sx, hx, bend, hy in ((352, 330, 196, 238), (672, 694, 828, 262)):
        quad_curve((sx, 636), (bend, 452), (hx, hy), 74, INK)
    for sx, hx, bend, hy in ((352, 330, 196, 238), (672, 694, 828, 262)):
        quad_curve((sx, 636), (bend, 452), (hx, hy), 57, TEAL)
        quad_curve((sx - 8, 620), (bend + (12 if sx < 512 else -12), 452), (hx - 6, hy + 18),
                   16, TEAL_LIGHT, 140)
    # flour smears along the forearms
    speckles(240, 410, 32, 120, 24, FLOUR, 6, 190)
    speckles(784, 420, 32, 120, 24, FLOUR, 6, 190)

    # round body with dark outline pass, then shading and rim light
    ellipse(512, 692, 202, 196, INK)
    ellipse(512, 688, 194, 188, TEAL)
    ellipse(512, 760, 170, 120, TEAL_DARK, 110)     # belly shade
    ellipse(420, 600, 96, 110, TEAL_LIGHT, 90)       # key-light side
    arc(512, 688, 190, 184, -0.42 * math.pi, 0.34 * math.pi, 13, (255, 224, 170), 170)
    # rivets / chest light peeking above the apron
    circle(512, 560, 17, INK)
    circle(512, 560, 13, (255, 196, 92))
    circle(508, 555, 5, (255, 244, 200))

    # apron: bib, skirt, straps, pocket, flour handprint
    polygon([(428, 586), (596, 586), (640, 842), (384, 842)], INK)
    polygon([(434, 592), (590, 592), (632, 836), (392, 836)], APRON)
    ellipse(512, 838, 122, 20, APRON_SHADE, 160)
    thick_line(452, 596, 478, 540, 17, APRON)
    thick_line(572, 596, 546, 540, 17, APRON)
    arc(512, 556, 52, 40, 0.1 * math.pi, 0.9 * math.pi, 15, APRON)
    rounded_rect(462, 724, 562, 806, 16, APRON_SHADE)
    rounded_rect(470, 732, 554, 798, 12, APRON)
    thick_line(470, 756, 554, 756, 6, APRON_SHADE)
    # little wheat sprig stitched on the pocket
    thick_line(512, 794, 512, 762, 5, (206, 150, 72))
    for s in (-1, 1):
        for k in range(3):
            thick_line(512, 788 - k * 9, 512 + s * 17, 776 - k * 9, 6, (222, 172, 88))
    speckles(512, 700, 108, 118, 60, FLOUR, 6, 210)
    # flour handprint pressed on the apron skirt
    ellipse(438, 676, 21, 25, FLOUR, 225)
    for dx, dy in ((-24, -30), (-9, -38), (7, -38), (22, -29)):
        ellipse(438 + dx, 676 + dy, 7, 13, FLOUR, 225)

    # head: big cream dome set lower, leaving a clear air gap under the
    # board so the loaf never reads as a hat. Ear caps, outline, rim light.
    for ex in (308, 716):
        circle(ex, 496, 46, INK)
        circle(ex, 496, 40, TEAL_DARK)
        circle(ex, 496, 21, (240, 158, 84))
        circle(ex, 496, 10, (255, 214, 150))
    ellipse(512, 496, 212, 172, INK)
    ellipse(512, 492, 204, 164, CREAM)
    ellipse(512, 580, 172, 86, CREAM_SHADE, 120)    # jaw shade
    ellipse(410, 416, 100, 78, (255, 250, 236), 130)  # forehead sheen
    arc(512, 492, 200, 160, -0.46 * math.pi, 0.30 * math.pi, 13, (255, 230, 182), 190)
    # antenna bulb peeking into the gap, tilted away from the sagging loaf
    thick_line(500, 334, 478, 306, 10, TEAL_DARK)
    circle(474, 300, 15, INK)
    soft_disc(474, 300, 42, (255, 206, 120), 110)
    circle(474, 300, 12, (255, 206, 110))

    # face: one wide glowing eye, one squinting shut with pride
    soft_disc(442, 488, 58, GLOW, 125)
    circle(442, 488, 34, INK)
    circle(442, 488, 28, (36, 64, 72))
    circle(442, 490, 17, GLOW)
    circle(433, 477, 8, (255, 255, 255))
    circle(452, 500, 4, (255, 255, 255), 220)
    arc(584, 496, 34, 26, 1.08 * math.pi, 1.92 * math.pi, 13, INK)   # happy squint
    # raised hopeful brows
    arc(442, 454, 38, 22, 1.15 * math.pi, 1.85 * math.pi, 10, INK)
    arc(584, 452, 36, 20, 1.15 * math.pi, 1.85 * math.pi, 10, INK)
    # button nose and a wide proud grin, chin up
    ellipse(512, 524, 13, 10, (238, 168, 120))
    ellipse(512, 528, 8, 6, (222, 138, 96))
    ellipse(512, 554, 46, 36, INK)
    polygon([(466, 550), (558, 550), (512, 594)], INK)
    ellipse(512, 578, 25, 15, (214, 102, 102))       # tongue
    rounded_rect(486, 540, 538, 558, 7, (255, 252, 246))  # two front teeth
    thick_line(512, 542, 512, 556, 4, INK, 140)
    # rosy cheeks
    soft_disc(392, 550, 44, PINK, 145)
    soft_disc(632, 550, 44, PINK, 145)
    # flour dusting: broken white smears (never one solid cap), speckles
    ellipse(438, 366, 84, 30, FLOUR, 165)
    ellipse(548, 352, 58, 24, FLOUR, 140)
    ellipse(626, 386, 40, 20, FLOUR, 120)
    ellipse(640, 528, 30, 19, FLOUR, 125)
    speckles(512, 440, 186, 140, 70, FLOUR, 5, 195)


def draw_loaf_and_board():
    # board hoisted clear above the head, tilted so the loaf's slide reads
    # instantly: left edge high, right edge low, loaf escaping downhill.
    # The board is drawn AFTER the loaf mass below via a second pass, so
    # its front edge stays visible as the thing the droop hangs over.
    board = [(216, 216), (812, 262), (812, 298), (216, 252)]

    # THE LOAF: proud dome on the left, whole right side sagging over the
    # board's low edge like warm dough giving up on dignity.
    ellipse(478, 162, 234, 100, INK)                 # outline mass
    ellipse(738, 262, 88, 122, INK)                  # outline of the droop
    ellipse(478, 156, 226, 94, CRUST)
    ellipse(738, 258, 80, 114, CRUST)                # sagging flank
    ellipse(746, 352, 58, 42, CRUST)                 # drip blob at the bottom
    ellipse(478, 196, 208, 62, CRUST_DARK, 130)      # underside shade
    ellipse(746, 306, 62, 76, CRUST_DARK, 110)
    ellipse(424, 110, 154, 52, CRUST_LIGHT, 190)     # baked highlight
    ellipse(684, 178, 58, 38, CRUST_LIGHT, 150)
    # flour dusting settled into the crust
    ellipse(414, 96, 106, 32, FLOUR, 150)
    ellipse(572, 108, 72, 24, FLOUR, 120)
    speckles(492, 138, 204, 70, 60, FLOUR, 4, 165)
    # scored slashes opening along the dome, following the tilt
    for cx, cy, ln in ((350, 128, 74), (472, 106, 88), (592, 122, 76)):
        quad_curve((cx - ln / 2, cy + 16), (cx, cy - 20), (cx + ln / 2, cy + 10),
                   17, SCORE)
        quad_curve((cx - ln / 2, cy + 20), (cx, cy - 12), (cx + ln / 2, cy + 14),
                   7, CRUST_DARK, 130)
    # one sad score line stretching down the sagging flank
    quad_curve((722, 208), (758, 272), (744, 340), 14, SCORE, 220)

    # board front edge over the loaf's underside (not over the droop,
    # which hangs in FRONT of the board's right end)
    polygon([(x, y + 9) for x, y in board], INK)
    polygon(board, WOOD)
    polygon([(216, 216), (812, 262), (812, 277), (216, 231)], (198, 140, 84))
    for t in (0.3, 0.65):                           # wood grain
        y = 226 + t * 22
        thick_line(238, y - 4, 700, y + 32, 4, WOOD_DARK, 120)
    # droop re-asserted in front of the board's right end
    ellipse(746, 318, 66, 72, CRUST)
    ellipse(746, 356, 54, 38, CRUST)
    ellipse(752, 332, 44, 52, CRUST_DARK, 100)
    ellipse(726, 292, 34, 40, CRUST_LIGHT, 140)
    quad_curve((738, 272), (760, 316), (748, 362), 12, SCORE, 200)
    # a drip of dough about to detach, with a thin strand still holding it
    thick_line(756, 388, 756, 414, 9, CRUST)
    ellipse(756, 434, 18, 27, CRUST)
    ellipse(756, 426, 10, 16, CRUST_LIGHT, 180)

    # hands gripping the board underside, floury fingers curled over it
    for hx, hy in ((330, 256), (694, 284)):
        circle(hx, hy, 34, INK)
        circle(hx, hy, 29, CREAM)
        for f in (-18, 0, 18):
            ellipse(hx + f, hy - 30, 10, 16, CREAM)
            arc(hx + f, hy - 30, 10, 16, math.pi, 2 * math.pi, 4, INK, 160)
        speckles(hx, hy, 26, 22, 14, FLOUR, 4, 220)


def draw_flour_air():
    # one soft flour puff bursting off the board's high corner, a smaller
    # wisp escaping the sagging side, and sparse motes in the warm light.
    # Kept faint: flour, not lens flare.
    for cx, cy, r in ((238, 196, 54), (292, 152, 40), (196, 252, 36)):
        soft_disc(cx, cy, r, FLOUR, 78)
    for cx, cy, r in ((836, 330, 40), (812, 386, 30)):
        soft_disc(cx, cy, r, FLOUR, 62)
    speckles(512, 300, 400, 260, 64, FLOUR, 3.2, 130)
    speckles(512, 640, 360, 280, 36, (255, 236, 200), 2.8, 95)


def draw_finish():
    # warm vignette: layered translucent frame, darker toward the corners
    for i in range(90):
        a = int(105 * (1 - i / 90) ** 2)
        if a <= 0:
            continue
        hspan(0, W - 1, i, (46, 24, 30), a)
        hspan(0, W - 1, H - 1 - i, (46, 24, 30), a)
        for y in range(H):
            blend_px(i, y, (46, 24, 30), a)
            blend_px(W - 1 - i, y, (46, 24, 30), a)


def render():
    draw_background()
    draw_props()
    draw_robot()
    draw_loaf_and_board()
    draw_flour_air()
    draw_finish()
    return bytes(buf)


# ---------------------------------------------------------------- PNG writer
def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    rgb = render()
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png("/output/entry.png", rgb)
        print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")
    except OSError:
        os.makedirs("output", exist_ok=True)
        size = write_png(os.path.join("output", "entry.png"), rgb)
        print(f"wrote output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
