#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

A stdlib-only program (no Pillow in the grader env) that draws one
1024x1024 square PNG: a cheerful snowman on his first day selling ice
cream on a sunny beach, melting a little at the edges but grinning and
pretending everything is fine. Writes /output/entry.png.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024


# ---------------------------------------------------------------- PNG writer

def write_png(path, rgb):
    """rgb: bytes of W*H*3. Writes a plain RGB PNG (filter 0 per row)."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self):
        self.px = bytearray(b"\xff\xff\xff" * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        """Alpha-blend color over the current pixel (alpha 0..1)."""
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha) + color[k] * alpha)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + max(0, x0)) * 3
            n = min(W, x1) - max(0, x0)
            if n > 0:
                self.px[i:i + n * 3] = bytes(color) * n

    def vgrad(self, y0, y1, top, bottom):
        for y in range(max(0, y0), min(H, y1)):
            t = (y - y0) / max(1, (y1 - y0 - 1))
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.rect(0, y, W, y + 1, c)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            x0 = int(cx - dx)
            x1 = int(cx + dx)
            for x in range(x0, x1 + 1):
                if alpha >= 1.0:
                    self.set(x, y, color)
                else:
                    self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def poly(self, pts, color):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = width / 2.0
        for s in range(steps + 1):
            t = s / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.circle(int(x), int(y), int(r) + 1, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = int(r * abs(a1 - a0)) + 1
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            self.circle(int(x), int(y), width // 2 + 1, color)

    def ring(self, cx, cy, r, color, width=4):
        self.arc(cx, cy, r, 0, 2 * math.pi, width, color)


# ---------------------------------------------------------------- palette

SKY_TOP = (110, 190, 245)
SKY_BOT = (255, 232, 168)
SEA_TOP = (44, 164, 205)
SEA_BOT = (140, 216, 235)
SAND_TOP = (246, 217, 160)
SAND_BOT = (238, 194, 127)
SUN = (255, 217, 77)
SUN_CORE = (255, 236, 150)
CLOUD = (255, 255, 255)
SNOW = (255, 255, 255)
SNOW_SHADE = (205, 226, 240)
SNOW_DEEP = (170, 205, 228)
PUDDLE = (178, 216, 240)
CARROT = (240, 120, 40)
COAL = (35, 35, 40)
BLUSH = (255, 150, 160)
SCARF = (220, 60, 60)
SCARF_DARK = (180, 40, 40)
HAT = (232, 196, 110)
HAT_BAND = (90, 60, 30)
STICK = (120, 82, 45)
PINK = (255, 150, 190)
MINT = (150, 230, 190)
CHOC = (150, 105, 70)
CONE = (230, 175, 105)
CART_WHITE = (255, 250, 240)
CART_PINK = (255, 120, 160)
CART_TEAL = (60, 180, 180)
UMB_PINK = (255, 110, 150)
UMB_WHITE = (255, 250, 240)


# ---------------------------------------------------------------- scene

def draw_sky(c):
    c.vgrad(0, 470, SKY_TOP, SKY_BOT)
    # sun with rays
    for k in range(12):
        a = k * math.pi / 6
        x0 = 150 + 92 * math.cos(a)
        y0 = 140 + 92 * math.sin(a)
        x1 = 150 + 128 * math.cos(a)
        y1 = 140 + 128 * math.sin(a)
        c.thick_line(int(x0), int(y0), int(x1), int(y1), 10, SUN)
    c.circle(150, 140, 78, SUN)
    c.circle(150, 140, 62, SUN_CORE)
    # clouds
    for (cx, cy, s) in [(700, 110, 1.0), (880, 190, 0.75), (420, 90, 0.65),
                        (60, 300, 0.7)]:
        c.ellipse(cx, cy, int(90 * s), int(30 * s), CLOUD)
        c.ellipse(cx - 55 * s, cy + 10 * s, int(55 * s), int(24 * s), CLOUD)
        c.ellipse(cx + 55 * s, cy + 10 * s, int(55 * s), int(24 * s), CLOUD)
    # seagulls
    for (gx, gy, s) in [(560, 150, 1.0), (640, 200, 0.8), (330, 210, 0.7)]:
        c.arc(gx - 14 * s, gy, 14 * s, math.pi * 1.15, math.pi * 1.85, 5, (60, 60, 70))
        c.arc(gx + 14 * s, gy, 14 * s, math.pi * 1.15, math.pi * 1.85, 5, (60, 60, 70))


def draw_sea(c):
    c.vgrad(430, 610, SEA_TOP, SEA_BOT)
    # horizon sparkle + wave lines
    for ri, (wy, amp) in enumerate([(470, 10), (520, 14), (575, 18)]):
        off = 23 if ri % 2 else 0
        for x in range(-46 + off, W, 46):
            c.arc(x + 23, wy, 22, math.pi * 1.05, math.pi * 1.95, 5,
                  (255, 255, 255))
    # sun glitter on the water
    for (gx, gy, r) in [(150, 480, 8), (120, 540, 6), (185, 545, 5),
                        (140, 585, 7), (210, 490, 4)]:
        c.ellipse(gx, gy, r * 2, r // 2 + 2, (255, 244, 190), alpha=0.85)


def draw_sand(c):
    c.vgrad(600, H, SAND_TOP, SAND_BOT)
    # speckles
    for i in range(260):
        x = (i * 173) % W
        y = 620 + (i * 97) % 380
        c.set(x, y, (214, 170, 105))
        c.set(x + 1, y, (214, 170, 105))
    # shells
    for (sx, sy, col) in [(120, 950, (255, 200, 210)), (920, 660, (255, 220, 180)),
                          (80, 700, (240, 200, 240))]:
        c.ellipse(sx, sy, 16, 10, col)
        c.ellipse(sx, sy - 4, 10, 7, col)


def draw_umbrella(c):
    # pole + striped canopy, right side behind the cart
    c.thick_line(800, 620, 800, 380, 10, (150, 110, 70))
    for i in range(8):
        a0 = math.pi + i * math.pi / 8
        a1 = math.pi + (i + 1) * math.pi / 8
        col = UMB_PINK if i % 2 == 0 else UMB_WHITE
        # wedge: fan of triangles from the pole top
        tip_x = 800 + 190 * math.cos((a0 + a1) / 2)
        tip_y = 380 + 95 * math.sin((a0 + a1) / 2)
        c.poly([(800, 380),
                (int(800 + 190 * math.cos(a0)), int(380 + 95 * math.sin(a0))),
                (int(tip_x), int(tip_y)),
                (int(800 + 190 * math.cos(a1)), int(380 + 95 * math.sin(a1)))],
               col)
    c.circle(800, 380, 12, CART_TEAL)


def draw_cart(c):
    # wheels
    c.circle(700, 880, 34, (60, 60, 70))
    c.circle(700, 880, 16, (200, 200, 210))
    c.circle(880, 880, 34, (60, 60, 70))
    c.circle(880, 880, 16, (200, 200, 210))
    # body
    c.rect(620, 700, 960, 850, CART_WHITE)
    c.rect(620, 700, 960, 716, CART_TEAL)
    c.rect(620, 834, 960, 850, CART_TEAL)
    # striped awning
    for i in range(7):
        x0 = 600 + i * 54
        col = CART_PINK if i % 2 == 0 else CART_WHITE
        c.poly([(x0, 640), (x0 + 54, 640), (x0 + 46, 700), (x0 + 8, 700)], col)
        c.circle(x0 + 27, 700, 9, col)
    c.rect(600, 632, 978, 644, CART_TEAL)
    # counter cones on display
    for i, (sx, scoop) in enumerate([(665, PINK), (730, MINT), (795, CHOC),
                                     (860, (255, 220, 120)), (925, PINK)]):
        c.poly([(sx - 14, 700), (sx + 14, 700), (sx, 742)], CONE)
        c.circle(sx, 688, 17, scoop)
        c.circle(sx - 5, 683, 5, (255, 255, 255), alpha=0.7)
    # sign board on the front
    c.rect(680, 750, 900, 812, (255, 244, 200))
    c.rect(680, 750, 900, 812, (0, 0, 0))  # placeholder overwritten below
    c.rect(684, 754, 896, 808, (255, 244, 200))
    # little ice-cream drawing on the sign instead of text
    c.poly([(790 - 12, 806), (790 + 12, 806), (790, 778)], CONE)
    c.circle(790, 770, 15, PINK)
    c.circle(790, 758, 10, MINT)


def draw_snowman(c):
    bx, by = 380, 845   # bottom ball centre
    mx, my = 380, 665   # middle ball centre
    hx, hy = 392, 512   # head centre (leans a touch right, brave tilt)

    # --- melt puddle first (under everything)
    c.ellipse(bx, 962, 210, 34, PUDDLE)
    c.ellipse(bx - 150, 950, 70, 18, PUDDLE)
    c.ellipse(bx + 165, 955, 60, 15, PUDDLE)

    # --- stick arms (behind body)
    # left arm waving up
    c.thick_line(285, 690, 205, 560, 10, STICK)
    c.thick_line(205, 560, 185, 520, 7, STICK)
    c.thick_line(205, 560, 235, 515, 7, STICK)
    c.thick_line(205, 560, 170, 545, 7, STICK)
    # right arm holding a cone out toward the cart
    c.thick_line(475, 690, 545, 640, 10, STICK)
    c.thick_line(545, 640, 575, 610, 7, STICK)

    # --- body: three balls, slightly slumped, shaded on the lower right
    # bottom ball (wide, melting)
    c.ellipse(bx + 8, by + 6, 152, 118, SNOW_DEEP)
    c.ellipse(bx, by, 148, 114, SNOW)
    c.ellipse(bx - 45, by - 40, 60, 40, (255, 255, 255))
    # middle ball
    c.ellipse(mx + 6, my + 5, 108, 100, SNOW_DEEP)
    c.ellipse(mx, my, 104, 96, SNOW)
    # head
    c.ellipse(hx + 5, hy + 4, 86, 82, SNOW_DEEP)
    c.ellipse(hx, hy, 82, 78, SNOW)
    c.ellipse(hx - 30, hy - 30, 30, 20, (255, 255, 255))

    # --- melt drips running down the body
    for (dx, y0, y1, w) in [(300, 740, 830, 9), (455, 720, 800, 8),
                            (360, 780, 880, 10), (420, 600, 700, 7)]:
        c.thick_line(dx, y0, dx, y1, w, PUDDLE)
        c.circle(dx, y1, w, PUDDLE)
    # drip off the hat brim
    c.thick_line(455, 440, 455, 480, 7, PUDDLE)
    c.circle(455, 484, 7, PUDDLE)

    # --- coal buttons
    for (bxx, byy) in [(380, 640), (380, 700), (380, 760)]:
        c.circle(bxx, byy, 10, COAL)
        c.circle(bxx - 3, byy - 3, 3, (120, 120, 130))

    # --- red scarf (between head and middle ball)
    c.ellipse(388, 588, 92, 26, SCARF)
    c.ellipse(388, 592, 92, 20, SCARF_DARK)
    # hanging end, fluttering
    c.poly([(430, 600), (462, 606), (452, 690), (428, 682)], SCARF)
    c.poly([(430, 600), (462, 606), (456, 660), (434, 656)], SCARF_DARK)
    c.rect(428, 682, 456, 692, SCARF_DARK)

    # --- face: big happy closed eyes, carrot nose, wide grin, blush
    # happy closed eyes (upside-down U arcs)
    c.arc(hx - 32, hy - 12, 16, math.pi * 1.05, math.pi * 1.95, 6, COAL)
    c.arc(hx + 34, hy - 12, 16, math.pi * 1.05, math.pi * 1.95, 6, COAL)
    # carrot nose
    c.poly([(hx + 2, hy + 8), (hx + 78, hy + 22), (hx + 2, hy + 30)], CARROT)
    c.poly([(hx + 2, hy + 8), (hx + 40, hy + 15), (hx + 2, hy + 30)],
           (250, 150, 70))
    # wide grin
    c.arc(hx + 4, hy + 30, 34, math.pi * 0.15, math.pi * 0.85, 6, COAL)
    # blush
    c.ellipse(hx - 52, hy + 22, 16, 10, BLUSH)
    c.ellipse(hx + 56, hy + 22, 16, 10, BLUSH)
    # sweat drops: melting, but pretending otherwise
    c.ellipse(hx - 62, hy - 46, 7, 10, PUDDLE)
    c.ellipse(hx + 70, hy - 40, 6, 9, PUDDLE)

    # --- straw boater hat, tilted jauntily
    c.poly([(hx - 78, hy - 62), (hx + 84, hy - 78), (hx + 92, hy - 62),
            (hx - 70, hy - 46)], HAT)
    c.poly([(hx - 52, hy - 66), (hx + 56, hy - 80), (hx + 60, hy - 118),
            (hx - 48, hy - 104)], HAT)
    c.poly([(hx - 52, hy - 66), (hx + 56, hy - 80), (hx + 58, hy - 92),
            (hx - 50, hy - 78)], HAT_BAND)

    # --- ice cream cone in the right hand
    c.poly([(556, 596), (584, 596), (570, 636)], CONE)
    c.circle(570, 586, 20, PINK)
    c.circle(570, 570, 13, MINT)
    c.circle(565, 580, 5, (255, 255, 255), alpha=0.8)
    # a cherry on top
    c.circle(570, 554, 7, (220, 40, 60))

    # --- beach ball near the puddle
    c.circle(880, 940, 34, (255, 255, 255))
    c.poly([(880, 906), (908, 928), (880, 940)], (255, 110, 150))
    c.poly([(880, 906), (852, 928), (880, 940)], (60, 180, 180))
    c.poly([(880, 974), (908, 952), (880, 940)], (255, 210, 60))
    c.poly([(880, 974), (852, 952), (880, 940)], (255, 110, 150))


def build():
    c = Canvas()
    draw_sky(c)
    draw_sea(c)
    draw_sand(c)
    draw_umbrella(c)
    draw_cart(c)
    draw_snowman(c)
    return bytes(c.px)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
    write_png(out, build())
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
