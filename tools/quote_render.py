"""TQF theme-page quote renderer.
Usage: python3 quote_render.py <bg.png> <out_prefix> "<line1>|<line2>|..." <mode reel|feed>
Wrap the emphasized word in *asterisks* (rendered Playfair italic, gold).
Outputs <out_prefix>_bg.png (cropped/graded background) and <out_prefix>_txt_<n>.png (one transparent
overlay per line, for staggered fades) plus <out_prefix>_still.png (all lines, for feed posts).
Fonts are read from $FONTS (brand/fonts-editorial).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

FONTS = os.environ.get("FONTS", "brand/fonts-editorial")
IVORY = (247, 244, 238); GOLD = (201, 164, 108); NAVY = (20, 28, 42)
bg_path, pre, text, mode = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
W, H = (1080, 1920) if mode == "reel" else (1080, 1350)

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

SERIF = "bodoni-moda-latin-600-normal.ttf"
ITAL = "playfair-display-latin-800-italic.ttf"
SANS = "manrope-latin-600-normal.ttf"

# background: cover-crop, slight desaturation, warm-neutral grade
im = Image.open(bg_path).convert("RGB")
s = max(W / im.width, H / im.height) * (1.12 if mode == "reel" else 1.0)  # headroom for Ken Burns
im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
BW, BH = (int(W * 1.12), int(H * 1.12)) if mode == "reel" else (W, H)
l = (im.width - BW) // 2; t = (im.height - BH) // 2
im = im.crop((l, t, l + BW, t + BH))
im = ImageEnhance.Color(im).enhance(0.88)
im = ImageEnhance.Contrast(im).enhance(0.96)
# navy-charcoal scrim on lower half
scr = Image.new("L", (BW, BH), 0); d = ImageDraw.Draw(scr)
start = int(BH * 0.30)
for y in range(start, BH):
    a = int(225 * min(1, ((y - start) / (BH - start)) ** 0.75)); d.line([(0, y), (BW, y)], fill=a)
im = Image.composite(Image.new("RGB", (BW, BH), NAVY), im, scr)
im.save(pre + "_bg.png")

lines = [x.strip() for x in text.split("|")]
size = 84 if mode == "reel" else 76
F, FI = font(SERIF, size), font(ITAL, int(size * 1.04))
lh = int(size * 1.28)
block_h = lh * len(lines)
y0 = (int(H * 0.60) if mode == "reel" else int(H * 0.62)) - block_h // 2

def draw_line(dr, y, line):
    parts = []
    for i, seg in enumerate(line.split("*")):
        if seg: parts.append((seg, i % 2 == 1))
    widths = [dr.textlength(sg, font=FI if it else F) for sg, it in parts]
    x = (W - sum(widths)) / 2
    for (sg, it), w in zip(parts, widths):
        dr.text((x + 2, y + 3), sg, font=FI if it else F, fill=(0, 0, 0, 110))
        dr.text((x, y), sg, font=FI if it else F, fill=(GOLD if it else IVORY) + (255,))
        x += w

def footer(dr):
    S = font(SANS, 28)
    # gold rule + wordmark
    yb = y0 + block_h + 46
    dr.line([(W / 2 - 40, yb), (W / 2 + 40, yb)], fill=GOLD + (255,), width=2)
    wm = "T R A D E Q U A N T   F U T U R E S"
    dr.text(((W - dr.textlength(wm, font=S)) / 2, yb + 26), wm, font=S, fill=IVORY + (215,))

still = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(still)
for n, line in enumerate(lines):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    draw_line(dr, y0 + n * lh, line); draw_line(ds, y0 + n * lh, line)
    if n == len(lines) - 1: footer(dr)
    ov.save(f"{pre}_txt_{n}.png")
footer(ds)
base = Image.open(pre + "_bg.png").convert("RGBA")
if base.size != (W, H):
    l = (base.width - W) // 2; t = (base.height - H) // 2; base = base.crop((l, t, l + W, t + H))
Image.alpha_composite(base, still).convert("RGB").save(pre + "_still.png", quality=95)
print("ok", pre, len(lines))
