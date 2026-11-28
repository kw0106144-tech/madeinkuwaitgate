"""Placeholder artwork of Made in Kuwait Gate, drawn from data only (no photo of another platform, no flag or logo of another
country): the share picture, the hero and about posters, the call backdrop and one card per governorate (the outline of Kuwait from
data/world.js, Natural Earth, with the governorate's seat marked). The logo is the owner's (tools/kw_owner_images.py). Real photographs replaced
the posters and cards (docs/PHOTO-CREDITS.md, 2026-11-28); a file listed there is never redrawn (real()).
Usage (repo root): python3 -I tools/make_kw_images.py      (needs Pillow with raqm for the Arabic shaping; fonts in tools/assets)"""
import json, math, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
F7, F5 = B + 'tools/assets/Cairo-700.ttf', B + 'tools/assets/Cairo-500.ttf'
MAROON, DEEP, DARK, GOLD, WHITE = (47, 122, 68), (31, 90, 48), (11, 42, 22), (214, 72, 72), (255, 255, 255)

def font(p, n): return ImageFont.truetype(p, n, layout_engine=ImageFont.Layout.RAQM)
def ar(d, xy, t, f, fill, anchor='ra'): d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')
def en(d, xy, t, f, fill, anchor='la'): d.text(xy, t, font=f, fill=fill, anchor=anchor)

w = open(B + 'data/world.js', encoding='utf-8').read()
W = json.loads(w[w.index('['):w.rindex(']') + 1])
KW = next(c for c in W if c.get('id') == '414')['c']

def grad(size, top, bottom):
    im = Image.new('RGB', size, top); d = ImageDraw.Draw(im)
    for y in range(size[1]):
        k = y / max(1, size[1] - 1); d.line([(0, y), (size[0], y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    return im

def band(d, x0, h, wband, depth, fill, points=0):
    """the left edge band: green, white and red stripes (the colours of the logo), no national emblem"""
    third = h / 3.0
    for k, col in enumerate([(47, 122, 68), fill, (184, 41, 45)]):
        d.polygon([(0, k * third), (x0, k * third), (x0 + depth, (k + 1) * third), (0, (k + 1) * third)], fill=col)

def draw_kuwait(im, box, fill, outline, glow=True, dots=()):
    x0, y0, x1, y1 = box
    lon0, lon1, lat0, lat1 = 46.50, 48.50, 28.50, 30.15
    sx = (x1 - x0) / (lon1 - lon0); sy = (y1 - y0) / (lat1 - lat0); s = min(sx, sy)
    ox = x0 + ((x1 - x0) - (lon1 - lon0) * s) / 2; oy = y0 + ((y1 - y0) - (lat1 - lat0) * s) / 2
    P = lambda lon, lat: (ox + (lon - lon0) * s, oy + (lat1 - lat) * s)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for poly in KW:
        for ring in poly:
            d.polygon([P(a, b) for a, b in ring], fill=fill, outline=outline)
    if glow:
        g = lay.filter(ImageFilter.GaussianBlur(18)); im.paste(g, (0, 0), g)
    im.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(im)
    for lon, lat, r, col in dots:
        x, y = P(lon, lat); d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE, width=max(2, r // 3))
    return P

def logo():
    return  # the official logo is the owner's (tools/kw_owner_images.py → img/logo-original.png, img/logo-site.png), never drawn here

def real(path):
    """True for a real photograph listed in docs/PHOTO-CREDITS.md (owner 2026-11-28): it is never redrawn or overwritten here"""
    try:
        return ('`img/%s`' % os.path.basename(path)) in open(B + 'docs/PHOTO-CREDITS.md', encoding='utf-8').read()
    except OSError:
        return False

def poster(path, size, title_ar, title_en, sub=None, jpg_q=84):
    if real(path):
        return  # a real photograph (docs/PHOTO-CREDITS.md)
    im = grad(size, (14, 58, 30), (6, 22, 12)); d = ImageDraw.Draw(im)
    for x in range(0, size[0], 48): d.line([(x, 0), (x, size[1])], fill=(22, 70, 38), width=1)
    for y in range(0, size[1], 48): d.line([(0, y), (size[0], y)], fill=(22, 70, 38), width=1)
    band(d, int(size[0] * .055), size[1], 0, int(size[0] * .018), (250, 250, 248))
    h = size[1]
    draw_kuwait(im, (int(size[0] * .08), int(h * .08), int(size[0] * .46), int(h * .92)), (60, 150, 86, 235), (240, 240, 235, 255),
               dots=[(47.98, 29.37, max(6, h // 70), GOLD), (48.00, 29.23, max(5, h // 90), GOLD), (47.75, 29.31, max(5, h // 90), GOLD), (48.12, 29.04, max(5, h // 90), GOLD)])
    d = ImageDraw.Draw(im)
    ar(d, (int(size[0] * .94), int(h * .30)), title_ar, font(F7, max(28, h // 11)), WHITE)
    en(d, (int(size[0] * .94), int(h * .48)), title_en, font(F7, max(20, h // 18)), (240, 200, 200), anchor='ra')
    if sub: ar(d, (int(size[0] * .94), int(h * .62)), sub, font(F5, max(16, h // 30)), (226, 240, 230))
    im.save(path, quality=jpg_q, optimize=True, progressive=True)

MUN = [("CAP", "العاصمة", "Capital", 47.978, 29.369), ("HAW", "حولي", "Hawalli", 48.028, 29.333), ("FAR", "الفروانية", "Farwaniya", 47.958, 29.277),
       ("AHM", "الأحمدي", "Ahmadi", 48.061, 29.089), ("JAH", "الجهراء", "Jahra", 47.658, 29.337), ("MUB", "مبارك الكبير", "Mubarak Al-Kabeer", 48.087, 29.193)]

def governorate_cards():
    for code, a, e, lon, lat in MUN:
        if real(B + 'img/rg-%s.jpg' % code):
            continue  # a real photograph (docs/PHOTO-CREDITS.md)
        size = (1200, 675); im = grad(size, (12, 54, 28), (5, 20, 11)); d = ImageDraw.Draw(im)
        band(d, 60, size[1], 0, 22, (250, 250, 248))
        draw_kuwait(im, (150, 40, 640, 640), (56, 140, 80, 230), (240, 240, 235, 255), dots=[(lon, lat, 16, GOLD)])
        d = ImageDraw.Draw(im)
        ar(d, (1140, 210), 'محافظة ' + a, font(F7, 64), WHITE)
        en(d, (1140, 330), e + ' Governorate', font(F7, 40), (240, 200, 200), anchor='ra')
        ar(d, (1140, 430), 'منصة صنع في الكويت', font(F5, 32), (226, 240, 230))
        im.save(B + 'img/rg-%s.jpg' % code, quality=82, optimize=True, progressive=True)

if __name__ == '__main__':
    logo()
    poster(B + 'img/og-cover.jpg', (1200, 630), 'منصة صنع في الكويت', 'Made in Kuwait Gate', 'الصناعة والتوريدات والمشتريات والتصدير')
    poster(B + 'img/hero.jpg', (1600, 900), 'منصة صنع في الكويت', 'Made in Kuwait Gate', 'المصانع الكويتية محلياً وخليجياً وعالمياً')
    poster(B + 'img/hero-poster.jpg', (1600, 900), 'منصة صنع في الكويت', 'Made in Kuwait Gate', 'المصانع الكويتية محلياً وخليجياً وعالمياً')
    poster(B + 'img/about-poster.jpg', (1600, 900), 'عن منصة صنع في الكويت', 'About Made in Kuwait Gate', 'تحت مظلة اتحاد الصناعات لدول مجلس التعاون الخليجي')
    poster(B + 'img/office-backdrop.jpg', (1600, 900), 'منصة صنع في الكويت', 'Made in Kuwait Gate')
    governorate_cards()
    print('ok')
