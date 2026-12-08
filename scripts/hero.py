"""Banner assets/hero.png (1200x320). Needs Pillow and Windows fonts; run by hand, not in CI.
Usage: python scripts/hero.py assets/hero.png"""
import sys
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
S = 3  # supersample, then downscale for smooth edges
W, H = 1200, 320
PAPER, INK, COBALT, MUTED, GRID = "#F5F0E6", "#171A20", "#2549C4", "#4A4F5A", "#ECE6D6"
F = "C:/Windows/Fonts/"


def font(f, px):
    return ImageFont.truetype(F + f, px * S)


def P(*xy):
    return [v * S for v in xy]


im = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(im)
for x in range(0, W + 1, 40):  # faint blueprint grid
    d.line(P(x, 0, x, H), fill=GRID, width=S)
for y in range(0, H + 1, 40):
    d.line(P(0, y, W, y), fill=GRID, width=S)

d.text(P(64, 44), "H U B 3 7 T", font=font("seguisb.ttf", 18), fill=COBALT)
d.text(P(60, 64), "Hubert Cendana", font=font("GARA.TTF", 108), fill=INK)
d.text(P(64, 208), "AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN",
       font=font("segoeui.ttf", 27), fill=MUTED)

# cobalt route: straight runs with rounded 90° turns, like a trace on a technical diagram
w, r = 3 * S, 26 * S
y1, y2, x1 = 268 * S, 96 * S, 920 * S
x0, x2 = 64 * S, 1136 * S
d.line([(x0, y1), (x1 - r, y1)], fill=COBALT, width=w)
d.arc([x1 - 2 * r, y1 - 2 * r, x1, y1], 0, 90, fill=COBALT, width=w)
d.line([(x1, y1 - r), (x1, y2 + r)], fill=COBALT, width=w)
d.arc([x1, y2, x1 + 2 * r, y2 + 2 * r], 180, 270, fill=COBALT, width=w)
d.line([(x1 + r, y2), (x2, y2)], fill=COBALT, width=w)
n = 9 * S
d.ellipse([x0 - n, y1 - n, x0 + n, y1 + n], fill=PAPER, outline=COBALT, width=w)
d.ellipse([x2 - n, y2 - n, x2 + n, y2 + n], fill=COBALT)

im.resize((W, H), Image.LANCZOS).save(out, optimize=True)
