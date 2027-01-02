#!/usr/bin/env python3
"""Builds the РЕПОРТАЖ frames from the original template (reportazh_frame.png):
  frame_v.png  1080x1920, window x=92 y=158 896x1596 (original, logo replaced by the full sword mark)
  frame_h.png  1920x1080, window x=WX y=WY WWxWH (printed), assembled from pieces of the original.
Header logo: tools/logo_vs.png (Musa, 02.01.2027)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(os.path.join(D, 'reportazh_frame.png')).convert('RGB')
EMB = Image.open(os.path.join(D, '..', 'logo_vs.png')).convert('RGBA')
BORDER = (84, 65, 65)

def outlined(emb, h):
    e = emb.resize((round(emb.width * h / emb.height), h), Image.LANCZOS)
    pad = 4
    c = Image.new('RGBA', (e.width + 2 * pad, e.height + 2 * pad), (0, 0, 0, 0))
    a = e.getchannel('A').point(lambda v: 255 if v > 60 else 0)
    ring = Image.new('L', c.size, 0); ring.paste(a, (pad, pad)); ring = ring.filter(ImageFilter.MaxFilter(5))
    c.paste((225, 225, 215, 235), (0, 0), ring)
    c.alpha_composite(e, (pad, pad))
    return c

def clean_logo(img, box):
    x0, y0, x1, y1 = box
    a = np.array(img).astype(np.float32)
    L, R = a[y0:y1, x0 - 1], a[y0:y1, x1]
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    a[y0:y1, x0:x1] = L[:, None] * (1 - t) + R[:, None] * t
    return Image.fromarray(a.astype(np.uint8))

def header_logo(img, x, y, h):
    im = img.convert('RGBA'); e = EMB.resize((round(EMB.width * h / EMB.height), h), Image.LANCZOS); im.alpha_composite(e, (x, y)); return im.convert('RGB')

# ---------- vertical
v = clean_logo(SRC, (95, 8, 201, 138))
v = header_logo(v, 100, 16, 116)
v.save(os.path.join(D, 'frame_v.png'))

# ---------- horizontal 1920x1080
W, H = 1920, 1080
a = np.array(SRC).astype(np.float32)
# background: dark green gradient sampled from the original right margin
yy, xx = np.mgrid[0:H, 0:W]
base = np.array([2, 20, 6], np.float32)
g = 1 - 0.5 * np.clip(((xx - W * 0.55) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.9)) ** 2, 0, 1)
bg = base[None, None] * (0.6 + 0.9 * g[..., None])
bg += np.random.default_rng(1).normal(0, 1.6, (H, W, 1))
h = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
# waving flag on the left edge, taken from the original frame's left column
FW = 150
flag = SRC.crop((0, 0, 58, 1920)).resize((FW, 1080), Image.LANCZOS)
fm = Image.new('L', (FW, 1080), 0)
fm.putdata([int(255 * min(1, max(0, (FW - x) / (FW * 0.45)))) for yv in range(1080) for x in range(FW)])
h.paste(flag, (0, 0), fm)
d = ImageDraw.Draw(h)
# header: wordmark text block + map from the original
WX, WY, WW, WH = 236, 132, 1448, 814  # 16:9 window
words = SRC.crop((205, 18, 560, 122))
wm = words.convert('L').point(lambda p: min(255, max(0, (p - 45) * 4))).filter(ImageFilter.GaussianBlur(0.6))
h.paste(words, (WX + 88, 14), wm)
h = header_logo(h, WX, 12, 102)
mp = SRC.crop((846, 8, 996, 148)).resize((122, 114), Image.LANCZOS)
mpm = mp.convert('L').point(lambda p: min(255, max(0, (p - 35) * 5))).filter(ImageFilter.GaussianBlur(0.8))
h.paste(mp, (WX + WW - 124, 6), mpm)
d = ImageDraw.Draw(h)
d.line([(WX, WY - 10), (WX + WW, WY - 10)], fill=(60, 70, 58), width=2)
# window
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([WX - 4, WY + 6, WX + WW + 4, WY + WH + 10], fill=170)
h.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(h)
d.rounded_rectangle([WX - 3, WY - 3, WX + WW + 2, WY + WH + 2], 6, outline=BORDER, width=2)
d.rectangle([WX, WY, WX + WW - 1, WY + WH - 1], fill=(0, 0, 0))
# РЕПОРТАЖ plate + rules from the original bottom
plate = SRC.crop((88, 1779, 462, 1842))
pm = Image.fromarray(((np.array(plate).astype(int)[..., 0] - np.array(plate).astype(int)[..., 1]) > 18).astype(np.uint8) * 255)
pm = pm.filter(ImageFilter.MaxFilter(3))
txt = Image.fromarray((np.array(plate.convert('L')) > 150).astype(np.uint8) * 255)
pm = Image.fromarray(np.maximum(np.array(pm), np.array(txt)))
py = WY + WH + 28
h.paste(plate, (WX, py), pm)
d.line([(WX + 390, py + 30), (WX + WW, py + 30)], fill=(120, 110, 90), width=2)
h.save(os.path.join(D, 'frame_h.png'))
print('frame_h window', WX, WY, WW, WH)
