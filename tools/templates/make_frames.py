#!/usr/bin/env python3
"""Builds the base РЕПОРТАЖ frames (no rubric plate; frame_text.py adds it) from pieces of the original
template (reportazh_frame.png): waving flag, wordmark text, map. Header logo: tools/logo_vs.png.
Windows are as large as the header and plate allow (Musa, 02.01.2027: bigger frame for viewing):
  frame_v_base.png  1080x1920, window x=54  y=96 972x1728 (9:16)
  frame_h_base.png  1920x1080, window x=144 y=86 1632x918 (16:9)
Keep these numbers in sync with frame_text.py and reportazh.sh."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(os.path.join(D, 'reportazh_frame.png')).convert('RGB')
LOGO = Image.open(os.path.join(D, '..', 'logo_vs.png')).convert('RGBA')
BORDER = (84, 65, 65)
WORDS = SRC.crop((205, 18, 560, 122))          # "VAYN SIY" + "МЕДИА • АНАЛИТИКА • ИСТОРИЯ" and divider
MAP = SRC.crop((846, 8, 996, 148))

def soft_mask(img, lo, k):
    return img.convert('L').point(lambda p: min(255, max(0, (p - lo) * k))).filter(ImageFilter.GaussianBlur(0.7))

def build(W, H, win, hdr_h, flag_w, out):
    WX, WY, WW, WH = win
    yy, xx = np.mgrid[0:H, 0:W]
    g = 1 - 0.5 * np.clip(((xx - W * 0.55) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.9)) ** 2, 0, 1)
    bg = np.array([2, 20, 6], np.float32)[None, None] * (0.6 + 0.9 * g[..., None])
    bg += np.random.default_rng(1).normal(0, 1.6, (H, W, 1))
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
    # waving flag on the left edge, from the original frame's left column
    flag = SRC.crop((0, 0, 58, 1920)).resize((flag_w, H), Image.LANCZOS)
    fm = Image.new('L', (flag_w, H)); fm.putdata([int(255 * min(1, max(0, (flag_w - x) / (flag_w * 0.45))))
                                                  for _ in range(H) for x in range(flag_w)])
    im.paste(flag, (0, 0), fm)
    # header: logo | wordmark text, map on the right
    lh = hdr_h - 20
    lg = LOGO.resize((round(LOGO.width * lh / LOGO.height), lh), Image.LANCZOS)
    im.alpha_composite(lg, (WX + 4, 8))
    s = (hdr_h - 18) / WORDS.height
    wd = WORDS.resize((round(WORDS.width * s), round(WORDS.height * s)), Image.LANCZOS)
    im.paste(wd, (WX + lg.width + 18, 8), soft_mask(wd, 45, 4))
    mh = hdr_h - 10
    mp = MAP.resize((round(MAP.width * mh / MAP.height), mh), Image.LANCZOS)
    im.paste(mp, (WX + WW - mp.width, 2), soft_mask(mp, 35, 5))
    d = ImageDraw.Draw(im)
    d.line([(WX, WY - 8), (WX + WW, WY - 8)], fill=(60, 70, 58), width=2)
    # window with shadow and thin border
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([WX - 4, WY + 6, WX + WW + 4, WY + WH + 10], fill=170)
    im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([WX - 3, WY - 3, WX + WW + 2, WY + WH + 2], 6, outline=BORDER, width=2)
    d.rectangle([WX, WY, WX + WW - 1, WY + WH - 1], fill=(0, 0, 0))
    im.convert('RGB').save(os.path.join(D, out))
    print(out, 'window', win)

build(1080, 1920, (54, 96, 972, 1728), 96, 58, 'frame_v_base.png')
build(1920, 1080, (144, 86, 1632, 918), 86, 120, 'frame_h_base.png')
