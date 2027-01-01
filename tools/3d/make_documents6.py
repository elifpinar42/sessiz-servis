"""Printed and drawn surfaces for build_props6.py. Text = the game's / the story's own words; whatever the source leaves open is an unreadable line.
Nothing is copied from the reference photographs. Needs Pillow + numpy.

python tools/3d/make_documents6.py <out_dir>
"""
import math, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_documents.py"), encoding="utf-8").read().split("\ndef schedule(")[0])     # paper, fold, hand, font, OUT

INKC, PEN, LEAD, GREY = (44, 43, 42), (38, 48, 92), (92, 92, 96), (150, 146, 138)
CB, CO, AB, AR, HW = "courbd.ttf", "cour.ttf", "arialbd.ttf", "arial.ttf", "segoepr.ttf"


def save(im, fn, q=90):
    im.save(os.path.join(OUT, fn), quality=q)


def txt(im, xy, s, f, size, ink=INKC, anchor="lm"):
    ImageDraw.Draw(im).text(xy, s, font=font(f, size), fill=ink, anchor=anchor)


def greek(im, x0, x1, y, n, step=44, h=12, c=GREY):
    """Unreadable lines: the source gives no text here."""
    d = ImageDraw.Draw(im)
    for k in range(n):
        x, end = x0, x1 - rnd.randint(0, (x1 - x0) // 3)
        while x < end:
            w = rnd.randint(30, 110)
            d.rectangle((x, y + k * step, min(x + w, end), y + k * step + h), fill=c)
            x += w + 16


def wob(d, pts, ink, w, j=2.0, rep=2):
    """Hand-drawn polyline."""
    for _ in range(rep):
        q = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 24))
            q += [(x0 + (x1 - x0) * k / n + rnd.gauss(0, j), y0 + (y1 - y0) * k / n + rnd.gauss(0, j)) for k in range(n)]
        d.line(q + [pts[-1]], fill=ink, width=w, joint="curve")


def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * k / n)) * rx, cy + math.sin(math.radians(a0 + (a1 - a0) * k / n)) * ry) for k in range(n + 1)]


# ---------------------------------------------------------------- files
def ss0417():                                                   # C3 12.1, sheet 1
    im = paper(1024, 1448, (234, 229, 214), 0.5)
    d = ImageDraw.Draw(im)
    txt(im, (80, 110), "SS-0417", CB, 64)
    txt(im, (80, 205), "SEÇİM FORMU", CB, 46)
    d.line((80, 250, 944, 250), fill=INKC, width=4)
    txt(im, (80, 320), "Seçim kriterleri:", CB, 38)
    for k, s in enumerate(("ailesi yok", "ziyaretçi yok", "3 ay üzeri yatış", "arayan yok.")):
        txt(im, (120, 400 + k * 72), "• " + s, CO, 42)
    d.line((80, 720, 944, 720), fill=GREY, width=2)
    for k, s in enumerate(("Yakın: —(silindi).", "Not: arayan 'K.' — ankesörlü,", "saat 17.00 — arayan biri var;", "dikkat.")):
        hand(im, (100, 800 + k * 84), s, font(HW, 46), LEAD, 0.8)
    txt(im, (944, 1370), "H.E.", CB, 40, anchor="rm")
    save(fold(im, [724]), "ss0417.jpg")


def dosya():                                                    # C1 2.7
    im = paper(1024, 1448, (238, 234, 222), 0.4)
    d = ImageDraw.Draw(im)
    txt(im, (80, 110), "HASTA DOSYASI", CB, 54)
    txt(im, (944, 110), "V-2144/K", CB, 54, anchor="rm")
    d.line((80, 160, 944, 160), fill=INKC, width=4)
    txt(im, (80, 240), "Ad:", CB, 40)
    txt(im, (200, 240), "Sıla", CO, 44)
    greek(im, 80, 944, 320, 3, 62)
    txt(im, (80, 570), "Acil durumda aranacak kişi:", CB, 40)
    d.rectangle((80, 610, 944, 700), outline=GREY, width=3)
    blot = Image.new("L", im.size, 0)                            # correction fluid over the erased name
    b = ImageDraw.Draw(blot)
    for _ in range(26):
        x, y = rnd.randint(130, 560), rnd.randint(640, 668)
        b.ellipse((x - 48, y - 20, x + 48, y + 20), fill=255)
    im.paste(Image.new("RGB", im.size, (252, 252, 250)), (0, 0), blot.filter(ImageFilter.GaussianBlur(2)))
    hand(im, (310, 654), "—", font(HW, 76), PEN)
    txt(im, (80, 790), "Ziyaretçi:", CB, 40)
    hand(im, (350, 788), "yok", font(HW, 52), PEN)
    greek(im, 80, 944, 880, 8, 58)
    save(im, "dosya_sila.jpg")


def mezarlik():                                                 # C3 12.2 + object.md: K-16 Defne, K-17 Sila
    im = paper(1024, 1448, (226, 219, 198), 0.8)
    d = ImageDraw.Draw(im)
    txt(im, (512, 100), "MEZARLIK KAYIT NUMARALARI", CB, 46, anchor="mm")
    txt(im, (512, 170), "Kimsesizler Mezarlığı", CO, 40, anchor="mm")
    for k in range(6):
        d.line((80, 250 + k * 120, 944, 250 + k * 120), fill=(90, 86, 80), width=3)
    for x in (80, 330, 944):
        d.line((x, 250, x, 850), fill=(90, 86, 80), width=3)
    txt(im, (205, 310), "K-sıra", CB, 40, anchor="mm")
    for k, (n, who) in enumerate((("K-14", None), ("K-15", None), ("K-16", "Defne"), ("K-17", "Sıla"))):
        y = 430 + k * 120
        txt(im, (205, y), n, CB, 46, anchor="mm")
        if who:
            txt(im, (380, y), who, CO, 46)
        else:
            greek(im, 380, 760, y - 6, 1)
    save(im, "mezarlik.jpg")


def bakimda():
    im = paper(1448, 1024, (240, 240, 238), 0.25)
    txt(im, (724, 512), "BAKIMDA", AB, 230, (28, 28, 30), "mm")
    save(fold(im, [512], [724]), "bakimda.jpg")


def postit():                                                   # C2 7.4: two digits under ink, lower part torn
    im = paper(640, 640, (240, 214, 96), 0.35)
    hand(im, (60, 250), "V-2144/K", font(HW, 104), PEN, 1.0)
    hand(im, (90, 420), "— kapalı.", font(HW, 84), PEN, 1.0)
    l = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(l)
    f = font(HW, 104)
    for i in (3, 5):                                             # V-2[1]4[4]/K
        x = 60 + f.getlength("V-2144/K"[:i]) + f.getlength("1") / 2
        for _ in range(12):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 14)
            d.ellipse((x + math.cos(a) * r - 27, 255 + math.sin(a) * r * 1.6 - 40, x + math.cos(a) * r + 27, 255 + math.sin(a) * r * 1.6 + 40), fill=252)
    im.paste(Image.new("RGB", im.size, (24, 28, 52)), (0, 0), l.filter(ImageFilter.GaussianBlur(2)))
    save(im, "postit_yarim.jpg")


# ---------------------------------------------------------------- calendars: 17 September and 29 October (Year 0) are Thursdays, so October starts on a Thursday
def takvim(fn, ay, first, days, marked=()):
    im = paper(1024, 1448, (240, 238, 230), 0.3)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1024, 250), fill=(70, 92, 112))
    txt(im, (512, 130), ay, AB, 120, (244, 242, 234), "mm")
    w, h, y0 = 130, 165, 330
    for i, n in enumerate(("Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz")):
        txt(im, (57 + w * (i + 0.5), 300), n, AB, 40, (150, 40, 34) if i == 6 else INKC, "mm")
    for g in range(1, days + 1):
        k = first + g - 1
        cx, cy = 57 + w * (k % 7 + 0.5), y0 + h * (k // 7 + 0.5)
        d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), outline=(190, 186, 176), width=2)
        txt(im, (cx, cy), str(g), AR, 62, (150, 40, 34) if k % 7 == 6 else INKC, "mm")
        if g in marked:
            wob(d, arc(cx, cy, 54, 56, 20, 400), (40, 52, 110), 5, 1.6)
    save(im, fn)


# ---------------------------------------------------------------- drawings
def kroki():                                                    # C1 0.1: a seaside town, pen
    im = paper(1448, 1024, (240, 237, 226), 0.5)
    d = ImageDraw.Draw(im)
    ink = (40, 46, 84)
    wob(d, [(60, 640), (330, 600), (560, 660), (800, 620), (1000, 690), (1390, 640)], ink, 4)                  # shore
    wob(d, [(40, 420), (260, 300), (470, 380), (700, 260), (960, 370), (1180, 290), (1410, 400)], ink, 3)      # hills
    for x, y, w, h in ((180, 480, 120, 100), (330, 440, 100, 140), (470, 500, 130, 110), (650, 450, 110, 150), (800, 500, 140, 100), (980, 470, 110, 170)):
        wob(d, [(x, y + h), (x, y), (x + w / 2, y - 55), (x + w, y), (x + w, y + h), (x, y + h)], ink, 4)
        wob(d, [(x + w * .4, y + h), (x + w * .4, y + h * .55), (x + w * .62, y + h * .55), (x + w * .62, y + h)], ink, 3)
    for k in range(5):
        y = 740 + k * 52
        x0 = 120 + 90 * (k % 3)
        wob(d, [(x0 + i * 60, y + (12 if i % 2 else -6)) for i in range(18 - 2 * (k % 3))], ink, 3, 1.2, 1)
    wob(d, [(1040, 830), (1090, 880), (1260, 880), (1310, 830), (1040, 830)], ink, 4)                          # boat
    wob(d, [(1170, 830), (1170, 700), (1260, 810), (1170, 810)], ink, 4)
    save(im, "kroki.jpg")


def resim(ev):                                                  # C1 1.3: a bridge from the tea to the tree; the house is added by the player
    global rnd
    rnd = random.Random(77)
    im = paper(1448, 1024, (244, 242, 234), 0.25)
    d = ImageDraw.Draw(im)
    red, brown, green, lead = (176, 52, 40), (112, 74, 44), (62, 122, 66), (86, 86, 92)
    wob(d, [(120, 560), (150, 760), (330, 760), (360, 560), (120, 560)], lead, 8, 2.5, 3)                      # cup
    wob(d, arc(370, 640, 56, 60, -80, 90), lead, 8, 2, 3)
    wob(d, arc(240, 560, 120, 26, 0, 360), lead, 6, 2, 2)
    for k in range(9):
        wob(d, [(150 + k * 20, 556), (172 + k * 20, 574)], red, 10, 2, 2)
    top, low = arc(700, 640, 330, 230, 180, 360), arc(700, 690, 330, 200, 180, 360)
    wob(d, top, brown, 11, 2.5, 3)
    wob(d, low, brown, 11, 2.5, 3)
    for a, b in list(zip(top, low))[1:-1:2]:
        wob(d, [a, b], brown, 7, 2, 2)
    wob(d, [(1180, 790), (1190, 430)], brown, 26, 3, 4)                                                        # tree
    for _ in range(46):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(20, 150)
        x, y = 1190 + math.cos(a) * r, 380 + math.sin(a) * r * .85
        wob(d, [(x - 30, y + 16), (x + 30, y - 16)], green, 12, 3, 2)
    wob(d, [(60, 800), (1390, 800)], green, 9, 3, 3)
    if ev:
        b = (44, 62, 130)
        wob(d, [(1290, 790), (1290, 690), (1345, 640), (1400, 690), (1400, 790)], b, 7, 1.5, 2)
        wob(d, [(1290, 690), (1400, 690)], b, 7, 1.5, 2)
        wob(d, [(1332, 790), (1332, 740), (1360, 740), (1360, 790)], b, 5, 1.2, 2)
    save(im, "resim_kopru_ev.jpg" if ev else "resim_kopru.jpg")


# ---------------------------------------------------------------- plan, sum, map, floor tile
def plan():
    """C1 2.6 / 3.3: the corridor is 24 m by the scale line (not written out: the player measures it); under it only the boiler room and the depot."""
    im = paper(2048, 1448, (226, 230, 232), 0.35)
    d = ImageDraw.Draw(im)
    ink, M = (36, 48, 84), 60                                    # 60 px = 1 m
    def room(x, y, w, h, s, size=34):
        d.rectangle((x, y, x + w, y + h), outline=ink, width=6)
        for k, t in enumerate(s.split("\n")):
            txt(im, (x + w / 2, y + h / 2 + (k - s.count("\n") / 2) * size * 1.3), t, AR, size, ink, "mm")
    d.rectangle((30, 30, 2018, 1418), outline=ink, width=4)
    txt(im, (1024, 90), "RESMÎ İNŞAAT PLANI", AB, 54, ink, "mm")
    txt(im, (300, 170), "ZEMİN KAT", AB, 40, ink)
    x0, x1 = 300, 300 + 24 * M
    room(x0, 410, 24 * M, 150, "KORİDOR", 38)
    room(x0 + 9 * M, 220, 6 * M, 190, "ARŞİV")
    room(x0 + 15 * M, 220, 6 * M, 190, "DEPO")
    room(60, 410, x0 - 60, 150, "YEMEKHANE", 30)
    room(x1, 410, 230, 150, "BAHÇE\nKAPISI", 30)
    for x in (x0, x1):
        d.rectangle((x - 9, 450, x + 9, 520), fill=(226, 230, 232), outline=ink, width=3)
    sx, sy = 300, 660                                            # scale line, 0-5-10 m
    for k in range(10):
        d.rectangle((sx + k * M, sy, sx + (k + 1) * M, sy + 20), outline=ink, width=3, fill=ink if k % 2 == 0 else None)
    for k in (0, 5, 10):
        txt(im, (sx + k * M, sy + 48), "%d%s" % (k, " m" if k == 10 else ""), AR, 32, ink, "mm")
    txt(im, (300, 850), "BODRUM KAT", AB, 40, ink)
    room(300, 900, 620, 380, "KAZAN DAİRESİ", 42)
    room(920, 900, 460, 380, "DEPO", 42)
    room(1480, 900, 420, 380, "3-B\nFİZİK TEDAVİ", 42)
    save(fold(im, [724], [683, 1365]), "plan_hastane.jpg", 92)


def fark():                                                     # C1 3.3
    im = paper(1024, 1448, (240, 238, 228), 0.3)
    d = ImageDraw.Draw(im)
    for y in range(130, 1400, 62):
        d.line((40, y, 984, y), fill=(186, 198, 210), width=2)
    for y, s in ((280, "56 × 60 cm = 33,6 m"), (410, "plan: 24 m"), (600, "fark: 9,6 m"), (730, "≈ 10 m")):
        hand(im, (110, y), s, font(HW, 78), PEN, 0.8)
    wob(d, [(100, 505), (760, 498)], PEN, 5)
    wob(d, arc(260, 735, 210, 76, 10, 385), (160, 40, 34), 6)
    save(im, "plan_farki.jpg")


def harita():
    """A made-up coast: no real map and no reference map was used. The four town names are the candidates the game already lists."""
    W, H = 1448, 1024
    r = np.random.default_rng(61)
    n = np.zeros((H, W), np.float32)
    for c, a in ((3, .55), (7, .25), (16, .13), (40, .07)):
        t = Image.fromarray((r.random((c * H // W + 2, c + 1)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        n += np.asarray(t, np.float32) / 255 * a
    y, x = np.mgrid[0:H, 0:W]
    g = n + 0.62 * (1 - y / H) + 0.10 * np.sin(x / 190.0) - 0.80
    sea, land = np.array((186, 212, 224), np.float32), np.array((222, 224, 196), np.float32)
    col = np.where((g > 0)[..., None], land - np.clip(g, 0, .5)[..., None] * np.array((70, 46, 80)), sea - np.clip(-g, 0, .5)[..., None] * np.array((60, 44, 30)))
    for lv in (-.24, -.16, -.08, .1, .2, .3, .4):
        col[np.abs(g - lv) < 0.0022] *= 0.86
    col[np.abs(g) < 0.0035] = (74, 92, 104)
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    pts = []
    for fx, nm in ((.16, "Kumtepe"), (.38, "İncekoy"), (.62, "Taşlıkoy"), (.85, "Çamlıkoy")):
        px = int(W * fx)
        py = next(q for q in range(H - 60, 0, -1) if g[q, px] > 0.012)
        pts.append((px, py, nm))
    d.line([(px, py - 26) for px, py, _ in pts], fill=(184, 84, 62), width=5, joint="curve")
    for px, py, nm in pts:
        d.ellipse((px - 9, py - 35, px + 9, py - 17), fill=(250, 248, 240), outline=(60, 50, 46), width=4)
        txt(im, (px + 18, py - 52), nm, AB, 32, (40, 40, 44))
    d.rectangle((14, 14, W - 15, H - 15), outline=(250, 250, 246), width=26)
    d.rectangle((28, 28, W - 29, H - 29), outline=(90, 96, 104), width=3)
    save(fold(im, [H // 3, 2 * H // 3], [W // 4, W // 2, 3 * W // 4]), "harita.jpg")


def karo():
    a = np.asarray(paper(512, 512, (148, 142, 128), 0.0), np.float32).copy()
    r = np.random.default_rng(5)
    sp = np.asarray(Image.fromarray((r.random((128, 128)) * 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC), np.float32) / 255
    a *= (0.90 + 0.20 * sp)[..., None]
    for _ in range(14):                                          # faint wear
        x, y = r.integers(20, 470, 2)
        a[y:y + 2, x:x + int(r.integers(20, 90))] *= 0.93
    for q in (slice(0, 8), slice(-8, None)):                     # seam: the tiles have to stay countable
        a[q] *= 0.42
        a[:, q] *= 0.42
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "karo.jpg", 88)


ss0417(); dosya(); mezarlik(); bakimda(); postit()
takvim("takvim_ekim.jpg", "EKİM", 3, 31, [g for g in range(1, 32) if (g + 2) % 7 in (0, 3)])      # Mondays and Thursdays, as on the service calendar of C2 9.1
takvim("takvim_kasim.jpg", "KASIM", 0, 30)
takvim("takvim_aralik.jpg", "ARALIK", 2, 31)
kroki(); resim(False); resim(True); plan(); fark(); harita(); karo()
print("documents ->", OUT)
