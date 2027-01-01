"""Screen and printed surfaces for build_props7.py. Words come from C1 2.6 and C2 5.4 only; whatever the source leaves open is an unreadable line.
The photo in the clipping = the game's own window view (manzara.jpg: tree + water tower) behind the gate bars, as C2 5.4 describes.

python tools/3d/make_documents7.py <out_dir>
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_documents6.py"), encoding="utf-8").read().split("\n# ---------------------------------------------------------------- files")[0])
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def ekran():                                                    # C1 2.6: the night shift job ads; the phrase "sessiz gece servisi" is not there
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (236, 238, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 84), fill=(58, 78, 104))
    d.rounded_rectangle((40, 18, 1180, 66), 10, fill=(250, 250, 250))
    txt(im, (64, 42), "gece vardiyası iş ilanları", AR, 34, (40, 44, 50))
    for k in range(3):
        d.ellipse((1440 + k * 44, 30, 1464 + k * 44, 54), fill=(150, 164, 184))
    txt(im, (60, 150), "Hastane — gece vardiyası iş ilanları", AB, 54, (30, 40, 56))
    for k in range(4):
        y = 215 + k * 165
        d.rounded_rectangle((60, y, 1540, y + 145), 10, fill=(252, 252, 252), outline=(200, 205, 212), width=3)
        d.rounded_rectangle((84, y + 24, 180, y + 120), 8, fill=(206, 216, 226))
        d.rectangle((118, y + 44, 146, y + 100), fill=(120, 146, 176))
        d.rectangle((104, y + 58, 160, y + 86), fill=(120, 146, 176))
        txt(im, (210, y + 42), "Gece vardiyası", AB, 38, (40, 70, 120))
        greek(im, 210, 1240, y + 76, 2, 34, 13, (168, 174, 182))
        d.rounded_rectangle((1330, y + 48, 1510, y + 98), 8, fill=(88, 116, 150))
        d.rectangle((1362, y + 68, 1478, y + 78), fill=(206, 216, 228))
    save(im, "ilan_ekran.jpg", 92)


def kupur():                                                    # C2 5.4
    W, H = 1200, 1560
    im = paper(W, H, (222, 214, 194), 0.6)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(("Özel bir psikiyatri", "hastanesinde genç hasta", "ölümü: Soruşturmaya", "gerek görülmedi.")):
        txt(im, (60, 92 + k * 92), s, "timesbd.ttf", 92, (30, 29, 28))
    d.line((60, 434, W - 60, 434), fill=(60, 58, 54), width=4)
    ph = Image.open(os.path.join(ROOT, "Oyun_Projesi", "assets", "textures", "manzara", "manzara.jpg")).convert("L")
    w, h = ph.size
    ph = ph.resize((1080, 620))
    p = ImageDraw.Draw(ph)
    for x in range(20, 1080, 62):                                # the exit gate
        p.rectangle((x, 130, x + 13, 620), fill=34)
    for y in (160, 560):
        p.rectangle((0, y, 1080, y + 18), fill=30)
    for x in (0, 1040):
        p.rectangle((x, 60, x + 40, 620), fill=92)
    a = np.asarray(ph, np.float32)
    yy, xx = np.mgrid[0:620, 0:1080]
    dots = (np.sin((xx + yy) * 0.9) * np.sin((xx - yy) * 0.9)) * 22  # print raster
    a = np.clip(38 + a * 0.68 + dots, 0, 255)[..., None] / 255 * np.array([226, 218, 200], np.float32)
    im.paste(Image.fromarray(a.astype(np.uint8)), (60, 462))
    greek(im, 60, 560, 1124, 9, 42, 13, (128, 122, 112))
    txt(im, (620, 1140), "Hastane müdürlüğünün", "timesbd.ttf", 48, (34, 33, 32))
    txt(im, (620, 1194), "açıklaması", "timesbd.ttf", 48, (34, 33, 32))
    greek(im, 620, W - 60, 1240, 4, 42, 13, (128, 122, 112))
    txt(im, (W - 60, 1456), "Cemal Bey", "timesbi.ttf", 62, (34, 33, 32), "rm")
    save(fold(im, [H // 2]), "haber_kupuru.jpg", 92)


def hali():
    W, H = 1024, 680
    a = np.zeros((H, W, 3), np.float32)
    a[:] = (112, 44, 38)
    yy, xx = np.mgrid[0:H, 0:W]
    e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    for lo, hi, c in ((0, 16, (52, 40, 44)), (16, 26, (176, 150, 108)), (26, 76, (46, 54, 74)), (76, 86, (176, 150, 108))):
        a[(e >= lo) & (e < hi)] = c
    band = (e >= 26) & (e < 76)
    a[band & (((xx // 10 + yy // 10) % 6) < 2)] = (150, 120, 86)
    inn = e >= 86
    for cx in (W * 0.27, W * 0.5, W * 0.73):
        q = (np.abs(xx - cx) / 112 + np.abs(yy - H / 2) / 190) // 0.125
        a[inn & (q < 8) & (q % 3 == 0)] = (46, 54, 74)
        a[inn & (q < 8) & (q % 3 == 1)] = (164, 134, 94)
    r = np.random.default_rng(9)
    a *= (0.88 + 0.16 * r.random((H, W)))[..., None] * (1 + 0.05 * np.sin(yy * 1.6))[..., None]
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "hali.jpg")


def ilan_kagit():                                               # sheets on the notice boards: no words, the source gives none
    im = paper(512, 724, (236, 234, 226), 0.3)
    ImageDraw.Draw(im).rectangle((60, 60, 452, 92), fill=(112, 112, 112))
    greek(im, 60, 452, 140, 11, 46, 12)
    save(im, "ilan_kagit.jpg", 85)


ekran(); kupur(); hali(); ilan_kagit()
print("documents7 ->", OUT)