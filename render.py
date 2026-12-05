#!/usr/bin/env python3
"""Draw the Cutest Cat Photo Contest entry: a ginger kitten asleep in a
sunbeam (candidate #1, "Sunbeam nap").

Original procedural illustration, drawn with Pillow only. No photo, no
external asset, no network, no clock: a fixed seed makes the output
byte-identical on every run. The script draws at 2048x2048 and downscales
to 1024x1024 with LANCZOS so the edges stay smooth.

Layout (2048 canvas): warm cream room, a diagonal sunbeam from the upper
left, a folded blanket along the bottom, and the kitten curled nose-to-tail
in the middle, head resting on its own curled body, one paw tucked under
its chin, eyes closed, mid-nap.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
EDGE = 2048          # working size; final is EDGE // 2
FINAL = 1024
SEED = 20261206

# -- palette (warm, honeyed, nothing cold) -----------------------------------
CREAM_TOP = (255, 246, 224)
CREAM_BOT = (250, 224, 182)
BEAM = (255, 252, 236)
BLANKET = (244, 226, 192)
BLANKET_FOLD = (233, 208, 168)
GINGER = (236, 155, 84)
GINGER_DARK = (214, 128, 62)
GINGER_DEEP = (188, 102, 48)
GINGER_LIGHT = (248, 183, 118)
CREAM_FUR = (252, 232, 198)
PINK = (232, 138, 138)
PINK_DEEP = (214, 110, 110)
BROWN_LINE = (122, 72, 38)
SHADOW = (146, 94, 46)
CAPTION_INK = (150, 104, 58)


def soft_blob(size, box, fill, blur):
    """An RGBA layer holding one blurred ellipse; for glows and shadows."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse(box, fill=fill)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def vgrad(size, top, bottom):
    """Vertical linear gradient, warm top to honeyed bottom."""
    w, h = size
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return base.resize((w, h))


def arc_points(cx, cy, rx, ry, a0, a1, n=60):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def main():
    rng = random.Random(SEED)
    img = vgrad((EDGE, EDGE), CREAM_TOP, CREAM_BOT).convert("RGBA")

    # Sunbeam: a wide soft diagonal band of light from the upper left.
    beam = Image.new("RGBA", (EDGE, EDGE), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(0, 0), (1150, 0), (2048, 1500), (2048, 2048),
                (900, 2048), (0, 700)], fill=BEAM + (46,))
    beam = beam.filter(ImageFilter.GaussianBlur(180))
    img.alpha_composite(beam)
    img.alpha_composite(soft_blob((EDGE, EDGE), (-300, -320, 1250, 750),
                                  (255, 252, 240, 90), 120))

    draw = ImageDraw.Draw(img)

    # Blanket: a soft mound along the bottom. (No fold lines: thin arcs read
    # as wires across the picture, so the blanket stays a plain warm mound
    # with a soft top edge instead.)
    draw.rounded_rectangle([(-80, 1470), (EDGE + 80, EDGE + 80)],
                           radius=320, fill=BLANKET + (255,))
    img.alpha_composite(soft_blob((EDGE, EDGE), (-80, 1420, EDGE + 80, 1520),
                                  BLANKET_FOLD + (90,), 18))
    draw = ImageDraw.Draw(img)

    # Contact shadow under the cat.
    img.alpha_composite(soft_blob((EDGE, EDGE), (420, 1560, 1650, 1780),
                                  SHADOW + (70,), 60))
    draw = ImageDraw.Draw(img)

    cx, cy = 1024, 1300          # centre of the curled body
    rx, ry = 580, 430

    # Tail: a thick ginger curl hugging the body's lower left, tip resting
    # on the blanket. One colour, close to the body so it reads as one
    # curled cat, with round caps so neither end is a blunt cut.
    tail = Image.new("RGBA", (EDGE, EDGE), (0, 0, 0, 0))
    td = ImageDraw.Draw(tail)
    tcx, tcy, trx, try_ = cx - 24, cy + 30, 605, 450
    tpts = arc_points(tcx, tcy, trx, try_, 105, 232, 80)
    td.line(tpts, fill=GINGER + (255,), width=105, joint="curve")
    for (ex, ey) in (tpts[0], tpts[-1]):
        td.ellipse([ex - 52, ey - 52, ex + 52, ey + 52], fill=GINGER + (255,))
    tail = tail.filter(ImageFilter.GaussianBlur(3))
    img.alpha_composite(tail)
    draw = ImageDraw.Draw(img)
    # Tail stripes, soft and short, following the tail's curve.
    for a in (130, 160, 190, 218):
        x = tcx + trx * math.cos(math.radians(a))
        y = tcy + try_ * math.sin(math.radians(a))
        draw.line([(x - 12, y - 34), (x + 12, y + 34)],
                  fill=GINGER_DEEP + (130,), width=12)

    # Body: the curled ball, ginger with a cream belly crescent and a warm
    # shaded edge on the lower right for volume.
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=GINGER + (255,))
    shade = Image.new("RGBA", (EDGE, EDGE), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([cx - rx + 330, cy - ry + 120, cx + rx + 40, cy + ry + 30],
               fill=GINGER_DARK + (90,))
    shade = shade.filter(ImageFilter.GaussianBlur(70))
    img.alpha_composite(shade)
    draw = ImageDraw.Draw(img)
    draw.ellipse([cx - 360, cy + 170, cx + 200, cy + ry - 40],
                 fill=(250, 228, 190, 255))        # warm cream belly showing
    # Back stripes: short, soft, angled to follow the body's curve.
    for i, (sx, sy, ln, tilt) in enumerate([(730, 960, 70, 18),
                                            (880, 905, 85, 10),
                                            (1030, 885, 85, 0),
                                            (1180, 905, 80, -10),
                                            (1310, 945, 65, -18)]):
        draw.line([(sx, sy), (sx + tilt, sy + ln)],
                  fill=GINGER_DEEP + (90,), width=12)

    # Fur tufts around the body's outline: short, soft strokes, only along
    # the upper edge where the light catches, so the silhouette stays soft
    # instead of spiky.
    for i in range(110):
        a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        ex = cx + (rx + 4) * math.cos(a)
        ey = cy + (ry + 4) * math.sin(a)
        ln = rng.uniform(6, 14)
        tone = rng.choice([GINGER_LIGHT, GINGER, GINGER_DARK])
        draw.line([(ex, ey),
                   (ex + ln * math.cos(a), ey + ln * math.sin(a))],
                  fill=tone + (140,), width=4)

    # Head, resting on the body's upper right curve.
    hx, hy, hr = 1150, 960, 305
    # Ears first (behind the head circle): small, upright, rounded triangles
    # with a small pink inner ear low inside each one.
    for ex, ey, tilt in [(950, 730, -14), (1350, 730, 14)]:
        ear = Image.new("RGBA", (EDGE, EDGE), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ear)
        ed.polygon([(ex - 72, ey + 70), (ex, ey - 85), (ex + 72, ey + 70)],
                   fill=GINGER + (255,))
        ed.polygon([(ex - 34, ey + 40), (ex, ey - 30), (ex + 34, ey + 40)],
                   fill=PINK + (255,))
        ear = ear.filter(ImageFilter.GaussianBlur(6))
        ear = ear.rotate(tilt, center=(ex, ey), resample=Image.BICUBIC)
        img.alpha_composite(ear)
    draw = ImageDraw.Draw(img)
    draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=GINGER + (255,))
    # Warm light on the head's upper left, shade on the lower right.
    hl = Image.new("RGBA", (EDGE, EDGE), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.ellipse([hx - hr, hy - hr, hx + 40, hy - 40],
               fill=GINGER_LIGHT + (110,))
    hl = hl.filter(ImageFilter.GaussianBlur(60))
    img.alpha_composite(hl)
    draw = ImageDraw.Draw(img)

    # Forehead tabby stripes: short, soft, angled to follow the head's
    # curve, tucked between the ears.
    for sx, sy, ln, tilt in [(1065, 715, 55, -8), (1135, 700, 68, -2),
                             (1210, 700, 68, 4), (1280, 715, 55, 10)]:
        draw.line([(sx, sy), (sx + tilt, sy + ln)],
                  fill=GINGER_DEEP + (100,), width=11)

    # Cream muzzle: two soft cheeks and a chin.
    draw.ellipse([hx - 185, hy + 105, hx + 5, hy + 265], fill=CREAM_FUR + (255,))
    draw.ellipse([hx - 5, hy + 105, hx + 185, hy + 265], fill=CREAM_FUR + (255,))
    draw.ellipse([hx - 95, hy + 200, hx + 95, hy + 300], fill=CREAM_FUR + (255,))

    # Closed eyes: content downward curves with a soft shadow beneath and
    # three tiny lashes each. Sleeping, not squinting.
    for ex in (hx - 165, hx + 165):
        draw.arc([ex - 72, hy - 95, ex + 72, hy + 35], start=15, end=165,
                 fill=BROWN_LINE + (255,), width=13)
        draw.arc([ex - 72, hy - 78, ex + 72, hy + 52], start=15, end=165,
                 fill=GINGER_DARK + (70,), width=10)
        for k, la in enumerate((-38, -14, 10)):
            a = math.radians(90 + la)
            x0 = ex + 62 * math.cos(a)
            y0 = hy - 30 + 62 * math.sin(a)
            draw.line([(x0, y0), (x0 + 26 * math.cos(a), y0 + 26 * math.sin(a))],
                      fill=BROWN_LINE + (255,), width=8)

    # Pink nose and the little "w" mouth.
    draw.polygon([(hx - 52, hy + 130), (hx + 52, hy + 130), (hx, hy + 185)],
                 fill=PINK_DEEP + (255,))
    draw.arc([hx - 55, hy + 180, hx + 5, hy + 240], start=0, end=180,
             fill=BROWN_LINE + (255,), width=9)
    draw.arc([hx - 5, hy + 180, hx + 55, hy + 240], start=0, end=180,
             fill=BROWN_LINE + (255,), width=9)

    # Whiskers: short, thin, pale, staying close to the muzzle.
    for side in (-1, 1):
        for wy, tilt in ((hy + 150, -10), (hy + 185, 0), (hy + 220, 10)):
            x0 = hx + side * 120
            draw.line([(x0, wy),
                       (x0 + side * 150, wy + tilt)],
                      fill=(255, 250, 235, 110), width=4)

    # Front paw tucked under the chin.
    draw.ellipse([hx - 205, hy + 230, hx + 45, hy + 360],
                 fill=(250, 228, 190, 255))
    draw.ellipse([hx - 205, hy + 230, hx + 45, hy + 360],
                 outline=GINGER_DARK + (70,), width=5)
    for tx in (hx - 130, hx - 70, hx - 10):
        draw.line([(tx, hy + 305), (tx, hy + 345)],
                  fill=GINGER_DARK + (120,), width=6)

    # Hind paw peeking out at the body's lower edge, mostly tucked in.
    draw.ellipse([cx - 300, cy + 350, cx - 180, cy + 415],
                 fill=(250, 228, 190, 255))

    # Dust motes drifting in the sunbeam: warm, soft, barely-there dots.
    for i in range(14):
        mx = rng.uniform(200, 1200)
        my = rng.uniform(150, 850)
        r = rng.uniform(3, 8)
        img.alpha_composite(soft_blob(
            (EDGE, EDGE), (mx - r, my - r, mx + r, my + r),
            (255, 246, 220, 90), 8))
    draw = ImageDraw.Draw(img)

    # Caption: one quiet line, bottom centre, readable but small.
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 58)
    except OSError:
        font = ImageFont.load_default()
    text = "Mochi fell asleep mid-pounce."
    box = draw.textbbox((0, 0), text, font=font)
    tw = box[2] - box[0]
    draw.text(((EDGE - tw) / 2, 1870), text, font=font,
              fill=CAPTION_INK + (235,))

    final = img.convert("RGB").resize((FINAL, FINAL), Image.LANCZOS)
    final.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s (%dx%d, %d bytes)" % (OUT, FINAL, FINAL, size))
    if size > 1 << 20:
        print("over the 1 MiB cap", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
