#!/usr/bin/env python3
"""Adds the rubric plate (and, in the horizontal frame, the date and channel links) to a base РЕПОРТАЖ frame.
  python3 frame_text.py v|h OUT.png [--rubric РЕПОРТАЖ] [--date 02.01.2027] [--links "t.me/vaynsiy · YouTube @VAYNSIY"]
The date and links are drawn only in the horizontal frame."""
import argparse, datetime, os
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(D, '..', 'fonts', 'DejaVuSans-Bold.ttf')
FR = os.path.join(D, '..', 'fonts', 'DejaVuSans.ttf')
PLATE = (62, 13, 27); TEXT = (245, 222, 225); RULE = (116, 124, 108); SOFT = (170, 178, 160)

ap = argparse.ArgumentParser()
ap.add_argument('mode', choices=['v', 'h']); ap.add_argument('out')
ap.add_argument('--rubric', default='РЕПОРТАЖ')
ap.add_argument('--date', default=datetime.date.today().strftime('%d.%m.%Y'))
ap.add_argument('--links', default='t.me/vaynsiy  ·  YouTube @VAYNSIY')
A = ap.parse_args()
rub = A.rubric.upper()

def plate(d, x, y, h, size):
    """burgundy plate with a slanted right edge, as in the original template"""
    f = ImageFont.truetype(FB, size); tw = d.textlength(rub, font=f)
    pad = round(h * 0.47); slant = round(h * 0.4); w = pad + tw + pad + slant
    d.polygon([(x, y), (x + w, y), (x + w - slant, y + h), (x, y + h)], fill=PLATE, outline=(120, 92, 92), width=2)
    d.text((x + pad, y + h / 2 + 1), rub, font=f, fill=TEXT, anchor='lm')
    return x + w

if A.mode == 'v':
    im = Image.open(os.path.join(D, 'frame_v_base.png')).convert('RGB'); d = ImageDraw.Draw(im)
    WX, WY, WW, WH = 54, 96, 972, 1728
    y = WY + WH + 16; h = 56
    x1 = plate(d, WX, y, h, 31)
    d.line([(x1 + 20, y + h // 2), (WX + WW, y + h // 2)], fill=RULE, width=2)
else:
    im = Image.open(os.path.join(D, 'frame_h_base.png')).convert('RGB'); d = ImageDraw.Draw(im)
    WX, WY, WW, WH = 144, 86, 1632, 918
    y = WY + WH + 14; h = 52
    x1 = plate(d, WX, y, h, 29)
    fd = ImageFont.truetype(FB, 28); fl = ImageFont.truetype(FR, 26)
    d.text((x1 + 26, y + h / 2), A.date, font=fd, fill=TEXT, anchor='lm')
    xd = x1 + 26 + d.textlength(A.date, font=fd)
    xl = WX + WW - d.textlength(A.links, font=fl)
    d.text((WX + WW, y + h / 2), A.links, font=fl, fill=SOFT, anchor='rm')
    if xl - xd > 80:
        d.line([(xd + 30, y + h / 2), (xl - 30, y + h / 2)], fill=RULE, width=2)
im.save(A.out)
