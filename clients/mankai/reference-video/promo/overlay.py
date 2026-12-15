import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, OUT = sys.argv[1], sys.argv[2]
W, H = 720, 1280
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Bold.ttf", s)
def tsize(t, f):
    bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), t, font=f, direction="rtl", language="he"); return bb
def text(d, xy_center, t, f, fill):
    bb = tsize(t, f); cx, cy = xy_center
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), t, font=f, fill=fill, direction="rtl", language="he")
def shadow(layer, r=8, off=(0, 4), a=110):
    al = layer.split()[3].point(lambda v: v * a // 255).filter(ImageFilter.GaussianBlur(r))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sh.putalpha(al)
    base = Image.new("RGBA", layer.size, (0, 0, 0, 0)); base.alpha_composite(sh, off); base.alpha_composite(layer); return base
def emboss(d, box, r):                                 # soft top highlight + bottom inner shade = raised, embossed capsule
    x0, y0, x1, y1 = box
    d.arc([x0 + 4, y0 + 3, x0 + 4 + 2 * (r - 4), y1 - 3], 200, 270, fill=(255, 255, 255, 90), width=2)
    d.line([x0 + r, y0 + 3, x1 - r, y0 + 3], fill=(255, 255, 255, 90), width=2)
    d.arc([x1 - 4 - 2 * (r - 4), y0 + 3, x1 - 4, y1 - 3], 270, 340, fill=(255, 255, 255, 90), width=2)

# 1) ribbon for the whole video (top band, above every caption)
f1, f2 = FB(24), FB(24)
msg, code = "10% הנחה + משלוח חינם ללקוחות חדשים", "קוד: WELCOME"
bm, bc = tsize(msg, f1), tsize(code, f2)
hgt, chip_pad, pad, gap = 58, 16, 22, 12
cw = bc[2] - bc[0] + 2 * chip_pad; mw = bm[2] - bm[0]
tw = pad + mw + gap + cw + 7
x0 = (W - tw) // 2; y0 = 38
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
d.rounded_rectangle([x0, y0, x0 + tw, y0 + hgt], hgt // 2, fill=GREEN + (250,), outline=LIME + (255,), width=2)
emboss(d, (x0, y0, x0 + tw, y0 + hgt), hgt // 2)
# RTL: message on the right, code chip on the left
text(d, (x0 + tw - pad - mw / 2, y0 + hgt / 2), msg, f1, WHITE)
cx0 = x0 + 7; d.rounded_rectangle([cx0, y0 + 7, cx0 + cw, y0 + hgt - 7], (hgt - 14) // 2, fill=LIME + (255,))
text(d, (cx0 + cw / 2, y0 + hgt / 2 + 1), code, f2, GREEN)
shadow(L).save(f"{OUT}/ribbon.png"); print("ribbon width", tw)

# 2) end-card call to action (between the title and the disclaimer)
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
fa, fb, fc = FB(34), FB(24), FB(20)
a = "10% הנחה + משלוח חינם"; ba = tsize(a, fa); bw = ba[2] - ba[0] + 76; bh = 72; by = 748
bx = (W - bw) // 2
d.rounded_rectangle([bx, by, bx + bw, by + bh], bh // 2, fill=LIME + (255,))

text(d, (W / 2, by + bh / 2 + 1), a, fa, GREEN)
c = "ללקוחות חדשים | קוד: WELCOME"; bcb = tsize(c, fb); cw2 = bcb[2] - bcb[0] + 56; ch = 50; cy = by + bh + 16; cx = (W - cw2) // 2
for i in range(0, int(2 * (cw2 + ch)), 14):            # dashed coupon outline
    pass
d.rounded_rectangle([cx, cy, cx + cw2, cy + ch], ch // 2, outline=LIME + (255,), width=3)
text(d, (W / 2, cy + ch / 2 + 1), c, fb, LIME)
shadow(L, 10, (0, 5), 90).save(f"{OUT}/cta.png")
