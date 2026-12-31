"""Typesets the in-game papers from the game's own text (scripts/main.gd: POEM and the "doc" interaction).
Nothing is copied from the reference photographs. Needs Pillow + numpy.

python tools/3d/make_documents.py <out_dir>
"""
import sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
F = r"C:\Windows\Fonts"
font = lambda n, s: ImageFont.truetype(os.path.join(F, n), s)
rnd = random.Random(12)
nrg = np.random.default_rng(12)


def paper(w, h, base, age):
    n = np.zeros((h, w), np.float32)
    for c, a in ((4, .5), (12, .3), (48, .2)):
        im = Image.fromarray((nrg.random((c * h // w + 2, c)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        n += np.asarray(im, np.float32) / 255 * a
    y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / w
    d = np.clip(1 - e / 0.09, 0, 1) ** 2 * age + (n - 0.5) * 0.35 * age
    col = np.array(base, np.float32) * (1 - d[..., None] * np.array([0.22, 0.29, 0.40]))
    col += nrg.normal(0, 2.0, (h, w, 1))
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))


def fold(im, ys, xs=()):
    a = np.asarray(im, np.float32).copy()
    for y in ys:
        a[y - 1:y + 1] *= 0.90
        a[y + 1:y + 3] *= 1.03
    for x in xs:
        a[:, x - 1:x + 1] *= 0.92
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def hand(im, xy, s, f, ink, ang=0.0, anchor="lm"):
    """Handwriting: drawn on a layer, slightly rotated, ink of uneven density."""
    l = Image.new("L", im.size, 0)
    ImageDraw.Draw(l).text(xy, s, font=f, fill=235, anchor=anchor)
    l = l.rotate(ang + rnd.uniform(-0.5, 0.5), center=xy, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", im.size, ink), (0, 0), l)


def tri(d, c, r, ink, w):
    p = [(c[0], c[1] - r), (c[0] + r * 0.95, c[1] + r * 0.75), (c[0] - r * 0.95, c[1] + r * 0.75)]
    d.line(p + [p[0], p[1]], fill=ink, width=w, joint="curve")


def schedule(fn, rows, total, page, note=None):
    W, H = 1024, 1448
    im = paper(W, H, (229, 222, 203), 0.55)
    d = ImageDraw.Draw(im)
    ink = (48, 46, 44)
    d.text((W / 2, 92), "GECE SERVİS — ÇİZELGE", font=font("courbd.ttf", 50), fill=ink, anchor="mm")
    d.line((90, 140, W - 90, 140), fill=ink, width=3)
    cols = [80, 330, 560, 690, 944]
    top, rh = 190, 68
    for i, t in enumerate(("Ad", "Tarih", "İşaret", "Görevli")):
        d.text(((cols[i] + cols[i + 1]) / 2, top + rh / 2), t, font=font("courbd.ttf", 32), fill=ink, anchor="mm")
    for r in range(total + 2):
        d.line((cols[0], top + r * rh, cols[-1], top + r * rh), fill=(90, 86, 80), width=2)
    for x in cols:
        d.line((x, top, x, top + (total + 1) * rh), fill=(90, 86, 80), width=2)
    pen, hf = (38, 48, 92), font("segoepr.ttf", 33)
    for r, (n, t, g) in rows.items():
        y = top + (r + 1.5) * rh
        hand(im, (cols[0] + 16, y), n, hf, pen)
        hand(im, (cols[1] + 14, y), t, hf, pen)
        hand(im, (cols[3] + 14, y), g, hf, pen)
        tri(ImageDraw.Draw(im), ((cols[2] + cols[3]) / 2, y + 2), 19, pen, 5)
    if note:
        note(im, top + (total + 1) * rh + 50)
    d = ImageDraw.Draw(im)
    d.text((W / 2, H - 46), page, font=font("cour.ttf", 26), fill=(90, 86, 80), anchor="mm")
    im = fold(im, [H // 2])
    im.save(os.path.join(OUT, fn), quality=90)


def calendar(im, y):
    """Week strip with Monday and Thursday circled ("Takvimde perşembe ve pazartesi geceleri işaretli")."""
    d = ImageDraw.Draw(im)
    names = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
    x0, w = 80, 864 / 7
    for i, n in enumerate(names):
        d.rectangle((x0 + i * w, y, x0 + (i + 1) * w, y + 78), outline=(90, 86, 80), width=2)
        d.text((x0 + (i + 0.5) * w, y + 39), n, font=font("courbd.ttf", 34), fill=(48, 46, 44), anchor="mm")
        if i in (0, 3):
            for k in range(2):
                d.ellipse((x0 + i * w + 8 + k * 3, y + 6 - k * 2, x0 + (i + 1) * w - 8 + k * 2, y + 72 + k * 3), outline=(150, 36, 30), width=4)


schedule("cizelge_1.jpg", {0: ("Mine", "17 Eylül", "Aysel/Nuray"), 1: ("Defne", "29 Ekim (Per)", "Aysel/Nuray"),
                           12: ("Sıla", "14 Aralık", "")}, 13, "1", calendar)
schedule("cizelge_2.jpg", {}, 15, "2")

# ---- note with the poem + the three signs
W, H = 1024, 1454
im = paper(W, H, (236, 226, 196), 0.9)
d = ImageDraw.Draw(im)
for y in range(150, H - 60, 62):
    d.line((30, y, W - 30, y), fill=(168, 178, 184), width=2)
d.line((120, 20, 120, H - 20), fill=(196, 128, 118), width=2)
mk = (30, 28, 30)
cy = 420
lay = Image.new("RGB", im.size, mk)
m = Image.new("L", im.size, 0)
dm = ImageDraw.Draw(m)
for k in range(2):                                          # felt-pen strokes: circle, bar, triangle
    dm.ellipse((175 + k * 3, cy - 105 + k * 2, 385 + k * 2, cy + 105 - k), outline=225, width=17)
dm.line((455, cy + 6, 625, cy - 5), fill=230, width=20)
tri(dm, (805, cy + 12), 118, 228, 18)
im.paste(lay, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
hf = font("segoescb.ttf", 62)
for i, s in enumerate(("Halka bekler,", "çizgi izler,", "üçgen gider.")):
    hand(im, (190, 742 + i * 124), s, hf, (36, 40, 72), 1.0)
im = fold(im, [H // 3, 2 * H // 3], [W // 2])
im.save(os.path.join(OUT, "kagit_sembol.jpg"), quality=90)
print("documents ->", OUT)
