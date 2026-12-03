"""Квадратные карточки VAYN SIY в стиле ноября 2026 (1080x1080):
фон-фото с затемнением, золотая двойная рамка, орнамент в углах,
эмблема в зелёном круге, золотой заголовок Cormorant.

make(spec, out)  -> jpg
spec: {bg, kind: 'title'|'kica'|'day', ...}
Буквы Ẋ ẋ Ṫ ṫ и комбинирующая точка (q̇) рисуются вручную: в шрифтах их нет.
"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, 'fonts', n)
CORM, CORMI = F('cormorant-700.ttf'), F('cormorant-600i.ttf')
PLEX, MONO = F('plex-sans-600.ttf'), F('plex-mono-500.ttf')
S = 1080
GOLD = (212, 168, 92)
GOLD_L = (238, 205, 140)
WHITE = (240, 236, 226)
DIM = (170, 160, 140)
GREEN = (14, 40, 30)

DOTTED = {'Ẋ': 'X', 'ẋ': 'x', 'Ṫ': 'T', 'ṫ': 't', 'Ġ': None, 'ġ': None}


def font(p, s):
    return ImageFont.truetype(p, s)


def prep(t):
    """Возвращает (строка без точечных символов, индексы символов с точкой)."""
    out, dots = [], []
    for ch in t:
        if ch == '̇':
            if out:
                dots.append(len(out) - 1)
            continue
        if ch in DOTTED and DOTTED[ch]:
            dots.append(len(out))
            out.append(DOTTED[ch])
            continue
        out.append(ch)
    return ''.join(out), dots


def tlen(t, f, track=0):
    s, _ = prep(t)
    return f.getlength(s) + track * max(len(s) - 1, 0)


def dtext(d, x, y, t, f, fill, track=0, anchor='ls'):
    """Рисует строку от (x, baseline y); track = межбуквенный интервал."""
    s, dots = prep(t)
    pos = []
    cx = x
    if track:
        for ch in s:
            d.text((cx, y), ch, font=f, fill=fill, anchor='ls')
            pos.append(cx)
            cx += f.getlength(ch) + track
    else:
        d.text((x, y), s, font=f, fill=fill, anchor='ls')
        for i in range(len(s)):
            pos.append(x + f.getlength(s[:i]))
    for i in dots:
        ch = s[i]
        w = f.getlength(ch)
        bb = f.getbbox(ch, anchor='ls')
        top = y + bb[1]
        r = max(2, f.size // 16)
        cxd = pos[i] + w / 2 + (f.size * 0.02 if f.path.endswith('i.ttf') else 0)
        cy = top - r * 2.2
        d.ellipse((cxd - r, cy - r, cxd + r, cy + r), fill=fill)


def ctext(d, y, t, f, fill, track=0):
    w = tlen(t, f, track)
    dtext(d, (S - w) / 2, y, t, f, fill, track)


def wrap(t, f, maxw):
    words, lines, cur = t.split(), [], ''
    for w in words:
        nxt = (cur + ' ' + w).strip()
        if tlen(nxt, f) <= maxw:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def gold_text(base, y, t, f, track=0, shadow=True):
    """Золотой текст с вертикальным градиентом и тенью."""
    w = int(tlen(t, f, track)) + 20
    h = int(f.size * 1.6)
    m = Image.new('L', (w, h), 0)
    dtext(ImageDraw.Draw(m), 10, int(f.size * 1.15), t, f, 255, track)
    grad = Image.new('RGB', (w, h))
    gd = ImageDraw.Draw(grad)
    for i in range(h):
        k = i / h
        c = tuple(int(GOLD_L[j] * (1 - k) + GOLD[j] * k) for j in range(3))
        gd.line((0, i, w, i), fill=c)
    x = int((S - w) / 2)
    top = int(y - f.size * 1.15)
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        sh.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.8)))
        base.alpha_composite(sh, (x + 2, top + 4))
    g = grad.convert('RGBA')
    g.putalpha(m)
    base.alpha_composite(g, (x, top))


def background(path, zoom=1.0, shift=(0, 0)):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    s = min(w, h) / zoom
    cx, cy = w / 2 + shift[0] * w, h / 2 + shift[1] * h
    im = im.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2)))
    im = im.resize((S, S), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.62)
    im = im.convert('RGBA')
    ov = Image.new('RGBA', (S, S))
    od = ImageDraw.Draw(ov)
    for y in range(S):
        k = y / S
        a = int(60 + 150 * max(0, k - 0.35) / 0.65) if k > 0.35 else int(60 + 40 * (0.35 - k) / 0.35)
        od.line((0, y, S, y), fill=(6, 14, 12, a))
    im.alpha_composite(ov)
    return im


_corner = None


def corner():
    global _corner
    if _corner is None:
        o = Image.open(os.path.join(HERE, 'ornament.webp')).convert('RGBA')
        c = o.crop((0, 0, 250, 250)).resize((150, 150), Image.LANCZOS)
        _corner = c
    return _corner


def frame(im):
    d = ImageDraw.Draw(im)
    o1, o2 = 34, 42
    d.rectangle((o1, o1, S - o1, S - o1), outline=GOLD, width=3)
    d.rectangle((o2, o2, S - o2, S - o2), outline=GOLD + (150,), width=1)
    c = corner()
    m = 36
    im.alpha_composite(c, (m, m))
    im.alpha_composite(c.transpose(Image.FLIP_LEFT_RIGHT), (S - m - 150, m))
    im.alpha_composite(c.transpose(Image.FLIP_TOP_BOTTOM), (m, S - m - 150))
    im.alpha_composite(c.transpose(Image.ROTATE_180), (S - m - 150, S - m - 150))
    # эмблема в круге, на верхней линии рамки
    r, cy = 80, 58
    d.ellipse((S / 2 - r - 4, cy - r - 4, S / 2 + r + 4, cy + r + 4), fill=GOLD)
    d.ellipse((S / 2 - r, cy - r, S / 2 + r, cy + r), fill=GREEN)
    e = Image.open(os.path.join(HERE, 'emblem.png')).convert('RGBA')
    # синие вставки эмблемы перекрашиваем в зелёный круга
    px = e.load()
    for yy in range(e.size[1]):
        for xx in range(e.size[0]):
            p = px[xx, yy]
            if p[3] > 0 and p[2] > p[0] + 25:
                px[xx, yy] = GREEN + (p[3],)
    eh = 104
    e = e.resize((int(e.size[0] * eh / e.size[1]), eh), Image.LANCZOS)
    im.alpha_composite(e, (int(S / 2 - e.size[0] / 2), int(cy - eh / 2)))


def rule(d, y, w, label=None, f=None):
    if label:
        tw = tlen(label, f, 5)
        gap = 14
        d.line((S / 2 - w / 2, y, S / 2 - tw / 2 - gap, y), fill=GOLD, width=2)
        d.line((S / 2 + tw / 2 + gap, y, S / 2 + w / 2, y), fill=GOLD, width=2)
        ctext(d, y + f.size * 0.36, label, f, GOLD, 5)
    else:
        d.line((S / 2 - w / 2, y, S / 2 + w / 2, y), fill=GOLD, width=2)


def card_title(im, a):
    """Заголовок (DOTTAĠ / ṪOM · 1994), подзаголовок, VAYN SIY, строка, дата."""
    d = ImageDraw.Draw(im)
    size = a.get('title_size', 118)
    ft = font(CORM, size)
    while tlen(a['title'], ft, 4) > 860:
        size -= 4
        ft = font(CORM, size)
    gold_text(im, 668, a['title'], ft, 4)
    d = ImageDraw.Draw(im)
    ctext(d, 738, a['sub'].upper(), font(PLEX, 30), WHITE, 6)
    rule(d, 786, 340, 'VAYN SIY', font(MONO, 22))
    fl = font(PLEX, 34)
    y = 868
    for ln in wrap(a['line'], fl, 760):
        ctext(d, y, ln, fl, WHITE)
        y += 46
    ctext(d, 1000, a['date'], font(MONO, 20), DIM, 5)


def card_kica(im, a):
    d = ImageDraw.Draw(im)
    ctext(d, 178, 'NOXÇIYŊ KICA', font(MONO, 22), GOLD, 6)
    gold_text(im, 268, '«', font(CORM, 70), 0)
    fk = font(CORM, a.get('size', 66))
    lines = wrap(a['kica'], fk, 820)
    y = 370
    for ln in lines:
        gold_text(im, y, ln, fk)
        y += int(fk.size * 1.12)
    d = ImageDraw.Draw(im)
    fr = font(CORMI, 38)
    y += 6
    for ln in wrap(a['ru'], fr, 800):
        ctext(d, y, ln, fr, WHITE)
        y += 48
    rule(d, y + 10, 110)
    ctext(d, 975, 'VAYN SIY · t.me/vaynsiy', font(MONO, 20), GOLD, 3)
    ctext(d, 1008, a['date'], font(MONO, 18), DIM, 5)


def card_day(im, a):
    d = ImageDraw.Draw(im)
    ctext(d, 208, 'Taxana vayna', font(CORM, 44), WHITE)
    gold_text(im, 300, a['day'].upper(), font(CORM, 96), 3)
    d = ImageDraw.Draw(im)
    ctext(d, 352, a['date'], font(MONO, 30), WHITE, 6)
    fl = font(PLEX, 27)
    y = 404
    for ln in wrap(a['note'], fl, 560):
        ctext(d, y, ln, fl, WHITE)
        y += 36
    rule(d, y + 4, 180)
    y += 52
    ctext(d, y, 'DOŞ · СЛОВО ДНЯ', font(MONO, 22), GOLD, 5)
    gold_text(im, y + 100, a['word'], font(CORM, 104), 3)
    d = ImageDraw.Draw(im)
    ctext(d, y + 150, a['word_ru'], font(CORMI, 38), WHITE)
    rule(d, y + 180, 180)
    y += 228
    ctext(d, y, 'NOXÇIYŊ KICA', font(MONO, 22), GOLD, 5)
    fk = font(CORM, 50)
    y += 62
    for ln in wrap(a['kica'], fk, 860):
        gold_text(im, y, ln, fk, shadow=True)
        y += 56
    d = ImageDraw.Draw(im)
    fr = font(CORMI, 32)
    y += 2
    for ln in wrap(a['kica_ru'], fr, 820):
        ctext(d, y, ln, fr, WHITE)
        y += 40
    ctext(d, 1000, 'VAYN SIY · t.me/vaynsiy', font(MONO, 20), GOLD, 3)


KINDS = {'title': card_title, 'kica': card_kica, 'day': card_day}


def render(a, zoom=1.0, shift=(0, 0), text_layer=None):
    im = background(a['bg'], zoom, tuple(a.get('shift', shift)))
    frame(im)
    KINDS[a['kind']](im, a)
    return im


def make(a, out):
    render(a).convert('RGB').save(out, quality=92)


if __name__ == '__main__':
    a = json.load(open(sys.argv[1]))
    make(a, sys.argv[2])
