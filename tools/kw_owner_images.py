"""The owner's pictures of Made in Kuwait Gate (2026-11-28) into the site's own file names, the way the Qatar platform uses its own:
  - the official logo (kuwait-logo.png, 744×718 on white) → img/logo-original.png (white outside made transparent, trimmed) and
    img/logo-site.png (the same, 320 px wide: header, favicon, apple-touch icon, JSON-LD, the invoice header);
  - the photos of the two assistants, دانة (visitor assistant) and مبارك (partner advisor) → the sizes and crops of the Qatar
    assistants' files (img/dana*.{jpg,webp}, img/dana/head.webp, img/mubarak*.{jpg,png,webp}, img/mubarak/head.webp).
Usage (repo root): python3 -I tools/kw_owner_images.py <folder with kuwait-logo.png, kuwait-dana.jpg, kuwait-mubarak.jpg>"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SRC = sys.argv[1]

def logo():
    im = Image.open(os.path.join(SRC, 'kuwait-logo.png')).convert('RGB')
    w, h = im.size
    # the white that touches the border becomes transparent (flood fill), with a soft edge
    mask = Image.new('L', (w + 2, h + 2), 0)
    grey = Image.new('L', (w + 2, h + 2), 255); grey.paste(im.convert('L'), (1, 1))
    flood = grey.point(lambda v: 255 if v >= 236 else 0).convert('RGB')
    ImageDraw.floodfill(flood, (0, 0), (9, 9, 9), thresh=0)
    bg = flood.split()[0].point(lambda v: 255 if v == 9 else 0).crop((1, 1, w + 1, h + 1))
    alpha = Image.eval(bg, lambda v: 255 - v).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert('RGBA'); out.putalpha(alpha)
    out = out.crop(out.getbbox())
    out.save(B + 'img/logo-original.png', optimize=True)
    s = out.resize((320, round(320 * out.height / out.width)), Image.LANCZOS)
    s.save(B + 'img/logo-site.png', optimize=True)

def cover(im, size, fy=0.30):
    """fill size, cropping the overflow; fy = where the vertical crop is centred (0 top, 1 bottom)"""
    tw, th = size; sw, sh = im.size; k = max(tw / sw, th / sh)
    im = im.resize((max(tw, round(sw * k)), max(th, round(sh * k))), Image.LANCZOS)
    x = (im.width - tw) // 2; y = round((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    o = im.convert('RGBA'); o.putalpha(m); return o

def head(im, size, fy):
    return cover(im, size, fy)

def assistants():
    d = Image.open(os.path.join(SRC, 'kuwait-dana.jpg')).convert('RGB')
    m = Image.open(os.path.join(SRC, 'kuwait-mubarak.jpg')).convert('RGB')
    # دانة (sizes of the Qatar assistant's files)
    cover(d, (1117, 1144), .18).save(B + 'img/dana.jpg', quality=86, optimize=True, progressive=True)
    cover(d, (192, 192), .16).save(B + 'img/dana.webp', quality=86)
    cover(d, (160, 160), .14).save(B + 'img/dana/head.webp', quality=86)
    # dana-desk.webp and dana-cut.webp are her Anam avatar's first frame since 2026-11-28 (the clips' still picture): never redrawn here
    if not os.path.exists(B + 'img/dana-desk.webp'): cover(d, (1152, 768), .20).save(B + 'img/dana-desk.webp', quality=84)
    if not os.path.exists(B + 'img/dana-cut.webp'): rounded(cover(d, (580, 600), .18), 40).save(B + 'img/dana-cut.webp', quality=86)
    rounded(cover(d, (560, 750), .10), 40).save(B + 'img/dana-stand.webp', quality=86)
    # مبارك
    cover(m, (525, 350), .18).save(B + 'img/mubarak.jpg', quality=86, optimize=True, progressive=True)
    cover(m, (360, 360), .10).save(B + 'img/mubarak.png', optimize=True)
    cover(m, (192, 192), .08).save(B + 'img/mubarak.webp', quality=86)
    cover(m, (160, 160), .06).save(B + 'img/mubarak/head.webp', quality=86)
    if not os.path.exists(B + 'img/mubarak-desk.webp'): cover(m, (1152, 768), .18).save(B + 'img/mubarak-desk.webp', quality=84)  # his avatar's first frame since 2026-11-28

if __name__ == '__main__':
    logo(); assistants(); print('ok')
