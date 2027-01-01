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


# ---------------------------------------------------------------- second batch (chapter 9B / 9C)
def fire_board():
    """Body text of the Year 1 board. WRITTEN FOR THE GAME, not from the story documents (C2 9B only names the board): general fire instructions, no phone number, no plan."""
    W, H = 1024, 1536
    im = paper(W, H, (244, 242, 236), 0.30)
    d = ImageDraw.Draw(im)
    red, ink = (168, 24, 20), (34, 32, 32)
    y = 60
    for head, rows in (
        ("YANGINI GÖRÜRSENİZ", ("Sakin olun, çevrenizdekileri uyarın.", "En yakın yangın ihbar düğmesine basın.", "Nöbetçi hemşireye ve itfaiyeye haber verin.")),
        ("MÜDAHALE", ("Kendinizi tehlikeye atmadan söndürme", "cihazını kullanın.", "Elektriği kesin, oksijen vanasını kapatın.")),
        ("BOŞALTMA", ("Önce hastaları güvenli alana taşıyın.", "Asansörü kullanmayın, merdivenden inin.", "Kapıları kapatın, kilitlemeyin.", "Toplanma yerinde sayım yapın."))):
        d.rectangle((50, y, W - 50, y + 86), fill=red)
        d.text((80, y + 43), head, font=font("arialbd.ttf", 50), fill=(250, 248, 242), anchor="lm")
        y += 130
        for r in rows:
            if r != "cihazını kullanın.":
                d.ellipse((74, y + 14, 96, y + 36), fill=red)
            d.text((122, y + 25), r, font=font("arial.ttf", 43), fill=ink, anchor="lm")
            y += 78
        y += 44
    d.text((W / 2, H - 62), "BU TALİMATI GÖRÜNÜR YERDE BULUNDURUN", font=font("arialbd.ttf", 34), fill=red, anchor="mm")
    im.save(os.path.join(OUT, "yangin_talimati.jpg"), quality=92)


def index_card(fn, number=None, lines=()):
    """Ruled A6 card. The number is on the front; the archive text (card_0417 in main.gd) is typed on the back."""
    W, H = 1184, 840
    im = paper(W, H, (233, 222, 190), 0.40)
    d = ImageDraw.Draw(im)
    d.line((0, 170, W, 170), fill=(196, 104, 98), width=4)
    for y in range(248, H - 30, 78):
        d.line((0, y, W, y), fill=(150, 172, 184), width=2)
    if number:
        d.text((W - 60, 100), number, font=font("courbd.ttf", 150), fill=(36, 34, 34), anchor="rm")
    for i, t in enumerate(lines):
        x = 60
        for ch in t:                                       # typewriter: tiny vertical jitter and uneven ink
            v = rnd.randint(24, 58)
            d.text((x, 248 + i * 156 - 34 + rnd.uniform(-1.5, 1.5)), ch, font=font("courbd.ttf", 66), fill=(v, v, v), anchor="lm")
            x += 39.6
    im.save(os.path.join(OUT, fn), quality=92)


LETTER = ["Bunu okuyan kişi kimse, beni tanımıyor", "olabilirsin. Ama ben seni tanımıyorum diye", "bunu yazmaktan vazgeçmedim.", "",
          "Burada kayıtlar değişiyor. İnsanlar", "kayboluyor. Kimse sormuyor.", "Ben sormaya başladım. Eğer sorularım", "yarım kalırsa… sen devam et.", "",
          "Alp'a söyle, 'kırmızı çay' dedi. O anlar.", "", "                                        — Sıla"]


def letter():
    W, H = 1240, 1754
    im = paper(W, H, (240, 236, 224), 0.45)
    hf = font("segoepr.ttf", 50)
    for i, t in enumerate(LETTER):
        if t:
            hand(im, (120 + rnd.uniform(-8, 8), 230 + i * 104), t, hf, (30, 44, 116), 0.3)
    fold(im, [H // 3, 2 * H // 3]).save(os.path.join(OUT, "mektup.jpg"), quality=92)


def photocopy(fn, seed):
    """Copy of Sila's file cover: only the number and name known from the game are readable, the rest is toner noise."""
    W, H = 1024, 1448
    im = paper(W, H, (226, 226, 224), 0.25)
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    ink = (58, 58, 60)
    d.rectangle((0, 0, 26, H), fill=(70, 70, 72))
    d.text((110, 150), "DOSYA NO: V-2144/K", font=font("courbd.ttf", 54), fill=ink, anchor="lm")
    d.text((110, 240), "AD: SILA", font=font("courbd.ttf", 54), fill=ink, anchor="lm")
    d.line((90, 300, W - 80, 300), fill=ink, width=4)
    l = Image.new("L", im.size, 0)
    dl = ImageDraw.Draw(l)
    for k in range(17):
        x, y = 110, 370 + k * 58
        while x < W - 170 - (k % 4) * 90:
            w = r.randint(40, 130)
            dl.rectangle((x, y, x + w, y + 17), fill=r.randint(70, 150))
            x += w + 18
    im.paste(Image.new("RGB", im.size, ink), (0, 0), l.filter(ImageFilter.GaussianBlur(5)))
    fold(im, [H // 3, 2 * H // 3]).save(os.path.join(OUT, fn), quality=88)


fire_board()
index_card("kart_0417_on.jpg", "SS-0417")
index_card("kart_0417_arka.jpg", None, ("V-2144/K — KAPATILDI", "SS-0417'ye devredildi", "Bodrum, K2"))
index_card("kart_0471_on.jpg", "SS-0471")
index_card("kart_0471_arka.jpg")
letter()
photocopy("fotokopi_1.jpg", 1)
print("documents ->", OUT)
