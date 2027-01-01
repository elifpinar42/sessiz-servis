"""Seventh batch of props as GLB: the objects that were still only text in chapters 1-8 and 12.
Photos exist for DOSYA, HARITA, KART_ZK3, KOLI_MAVI, BAKIMDA, GUN_SALONU_SAATI and ANKESORLU_TELEFON_BAHCE and were only looked at;
the other shapes are production choices from the written description. All geometry and textures are original.

python tools/3d/make_documents6.py <preview_dir>/_docs
blender -b --python tools/3d/build_props6.py -- <out_dir> <preview_dir> [names]
Papers lie flat (top edge +Y); wall things have their back on the plane y = 0 and look to -Y; furniture stands on z = 0.
"""
import sys

_d = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_d[0], _d[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props5 import *

BLUE = lambda: pbr("mavi_etiket", (0.10, 0.27, 0.58), rough=0.7)
WHITE = lambda: pbr("beyaz_yazi", (0.86, 0.87, 0.88), rough=0.7)
STEEL = lambda n, seed: mat3(n, brushed_metal(n, (0.58, 0.59, 0.60), seed, dirt=0.16, metal=0.6))


def paper_glb(fn, img, w, h, seed, curl=0.004, wall=False, cam=0.55):
    begin()
    s = sheet("Kagit", w, h, doc(img), seed=seed, curl=curl)
    if wall:
        at(rot(s, 90, "X"), 0, -0.001, 0)
    export([s], fn + ".glb")
    preview(fn, (0, 0, 0), (0, -cam, 0.02) if wall else (0, -cam * 0.45, cam), 55, (620, 560))


def build_ss0417():
    begin()
    k = kraft("dosya", 801, (0.64, 0.53, 0.37))
    P = []
    folder(P, k, angle=168)
    for i in range(3):                                            # five sheets in the source; the lower ones only show their edges
        P.append(at(rot(finish(box("alt", (0.205, 0.290, 0.0005), (0, 0, 0)), pbr("kagit", (0.80, 0.77, 0.69), rough=0.9)), (-1.2, 1.0, -0.5)[i], "Z"), 0.004, 0, 0.0032 + i * 0.0007))
    P.append(at(sheet("s1", 0.205, 0.290, doc("ss0417.jpg"), seed=802, curl=0.002), 0.004, 0, 0.0054))
    export([join(P, "Dosya")], "ss0417.glb")
    preview("ss0417", (-0.08, 0, 0), (-0.05, -0.38, 0.62), 50)


def build_closed(no, seed):
    """Closed record folder with its number on a blue label."""
    begin()
    k = kraft("dosya", seed, (0.64, 0.53, 0.37))
    P = []
    folder(P, k)
    P.append(finish(box("et", (0.120, 0.034, 0.0034), (-0.014, 0.112, 0.0084)), BLUE()))
    P.append(label(no, 0.024, (-0.014, 0.112, 0.0103), WHITE(), ttf="courbd.ttf"))
    fn = no.lower().replace("-", "")
    export([join(P, "Dosya")], fn + ".glb")
    preview(fn, (0, 0, 0), (0.06, -0.30, 0.42), 55)


def build_dosya():
    begin()
    k = kraft("dosya", 811, (0.66, 0.60, 0.44))
    P = []
    folder(P, k, angle=170)
    for i in range(4):
        P.append(at(rot(finish(box("alt", (0.207, 0.292, 0.0012), (0, 0, 0)), pbr("kagit", (0.80, 0.78, 0.71), rough=0.9)), (-1.4, 0.9, -0.6, 0.4)[i], "Z"), 0.004, 0, 0.0034 + i * 0.0014))
    P.append(at(sheet("s1", 0.207, 0.292, doc("dosya_sila.jpg"), seed=812, curl=0.002), 0.004, 0, 0.0086))
    m = pbr("fastener", (0.66, 0.66, 0.68), rough=0.3, metal=0.9)   # metal file fastener at the top, as in the photo
    P.append(finish(box("f", (0.082, 0.008, 0.0010), (0.004, 0.136, 0.0125), 0.0004), m))
    for s in (-1, 1):
        P.append(finish(cyl("fd", 0.005, 0.0125, 0.0142, 0.004 + s * 0.036, 0.136, 14), m))
    export([join(P, "Dosya")], "dosya_sila.glb")
    preview("dosya_sila", (-0.08, 0, 0), (-0.05, -0.38, 0.62), 50)


def build_ruhsat():
    begin()
    P = []
    folder(P, kraft("ruhsat", 821, (0.50, 0.44, 0.34)))
    P.append(finish(box("et", (0.150, 0.060, 0.0034), (-0.014, 0.060, 0.0084)), pbr("etiket", (0.84, 0.82, 0.74), rough=0.9)))
    P.append(label("RUHSAT", 0.030, (-0.014, 0.060, 0.0103), INK(), ttf="courbd.ttf"))
    st = pbr("damga", (0.30, 0.10, 0.22), rough=0.8)                 # stamp without text
    for r0, r1 in ((0.024, 0.0255), (0.017, 0.0178)):
        n = 40
        vs = [(0.045 + math.cos(2 * math.pi * k / n) * r, -0.060 + math.sin(2 * math.pi * k / n) * r, 0.0086) for r in (r0, r1) for k in range(n)]
        P.append(mesh("damga", vs, [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], st))
    export([join(P, "Dosya")], "ruhsat.glb")
    preview("ruhsat", (0, 0, 0), (0.06, -0.30, 0.42), 55)


def build_levha():
    begin()
    W, H = 0.30, 0.12
    b = finish(box("l", (W, 0.004, H), (0, -0.002, 0), 0.0015), mat3("levha", aged_plastic("levha", (0.66, 0.66, 0.58), 831)), cube=4)
    fd = pbr("solgun", (0.045, 0.06, 0.085), rough=0.85)
    P = [b, label("FİZİK TEDAVİ", 0.032, (0, -0.0045, 0.022), fd, WALL), label("KAPALI", 0.032, (0, -0.0045, -0.026), fd, WALL)]
    sc = pbr("vida", (0.34, 0.27, 0.20), rough=0.6, metal=0.6)
    for x in (-1, 1):
        for z in (-1, 1):
            P.append(finish(lathe("v", [(0.0035, 0.0), (0.0035, 0.0052), (0, 0.0056)], 12, "Y", (x * (W / 2 - 0.010), 0, z * (H / 2 - 0.010))), sc))
    export([join(P, "Levha")], "levha_fizik_tedavi.glb")
    preview("levha", (0, 0, 0), (0.12, -0.42, 0.05), 55, (620, 420))


def card_body(P, m, W=0.0856, H=0.054):
    P.append(loft("k", [(W, H, 0.0032, 0.0), (W, H, 0.0032, 0.0009)], m))


def build_zk3():
    begin()
    P = []
    card_body(P, pbr("pvc", (0.82, 0.83, 0.84), rough=0.32))
    bk = pbr("siyah", (0.02, 0.02, 0.022), rough=0.4)
    P.append(finish(box("serit", (0.0852, 0.0085, 0.0002), (0, 0.0165, 0.00095)), bk))
    P.append(label("ZK-3", 0.017, (0.010, -0.002, 0.0011), bk))
    P.append(finish(box("foto", (0.016, 0.020, 0.0002), (-0.026, -0.008, 0.00095)), pbr("gri", (0.45, 0.46, 0.48), rough=0.6)))
    P.append(finish(box("delik", (0.0028, 0.011, 0.0002), (-0.0395, -0.008, 0.00095)), bk))
    export([join(P, "Kart")], "kart_zk3.glb")
    preview("kart_zk3", (0, 0, 0), (0.02, -0.07, 0.14), 60, (620, 480))


def build_tkart():
    begin()
    P = []
    card_body(P, pbr("pvc", (0.16, 0.34, 0.52), rough=0.3))
    wh = WHITE()
    P.append(finish(box("bant", (0.0852, 0.010, 0.0002), (0, -0.014, 0.00095)), wh))
    P.append(label("TELEFON KARTI", 0.0078, (0, 0.010, 0.0011), wh))
    export([join(P, "Kart")], "telefon_karti.glb")
    preview("telefon_karti", (0, 0, 0), (0.02, -0.07, 0.14), 60, (620, 480))


def koli(x, y, z, seed, q):
    """Archive box 40 x 30 x 30 with lid, hand hole and blue sticker on both long sides."""
    k = kraft("koli", 841)
    b = finish(box("g", (0.288, 0.388, 0.262), (0, 0, 0.131), 0.003), k, cube=2.4)
    l = finish(box("kapak", (0.300, 0.400, 0.050), (0, 0, 0.273), 0.003), k, cube=2.4)
    dk = pbr("bosluk", (0.03, 0.022, 0.015), rough=0.95)
    P = [b, l]
    for s in (-1, 1):
        h = loft("el", [(0.080, 0.024, 0.0115, 0.0), (0.080, 0.024, 0.0115, 0.0006)], dk)
        P.append(at(rot(h, 90 * s, "X"), 0, -s * 0.1940 if s > 0 else 0.1940, 0.19))
        P.append(finish(box("et", (0.0008, 0.110, 0.080), (s * 0.1445, 0.02, 0.145)), BLUE()))
        for i in range(3):
            P.append(finish(box("ya", (0.0003, 0.080 - 0.018 * i, 0.005), (s * 0.1450, 0.02, 0.165 - i * 0.016)), WHITE()))
    return [at(rot(o, q, "Z"), x, y, z) for o in P]


def build_koli():
    begin()
    export([join(koli(0, 0, 0, 1, 0), "Koli")], "koli_mavi.glb")
    preview("koli_mavi", (0, 0, 0.15), (0.75, -0.75, 0.55), 55)


def trolley(P, W, L, decks, top, r=0.0125, wheel=0.055):
    """Steel trolley, long side along Y."""
    st = STEEL("celik", 851)
    mats = (st, pbr("lastik", (0.05, 0.05, 0.052), rough=0.85), pbr("gobek", (0.35, 0.36, 0.37), rough=0.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.02), sy * (L / 2 - 0.02)
            P.append(finish(cyl("d", r, wheel * 2.2, top, x, y, 14), st, cube=5))
            P.extend(castor(x, y, wheel, mats))
    for z in decks:
        P.append(finish(box("raf", (W, L, 0.018), (0, 0, z), 0.004), st, cube=3))
        for sx in (-1, 1):
            P.append(finish(box("dudak", (0.004, L, 0.034), (sx * W / 2, 0, z + 0.010), 0.001), st, cube=3))
    for sy in (-1, 1):                                            # push bars
        y = sy * (L / 2 - 0.02)
        x = W / 2 - 0.02
        P.append(finish(sweep("kol", [(-x, y, top), (-x, y + sy * 0.03, top + 0.04), (-x + 0.03, y + sy * 0.05, top + 0.06), (x - 0.03, y + sy * 0.05, top + 0.06), (x, y + sy * 0.03, top + 0.04), (x, y, top)], r, 12), st, 50, cube=5))
    return st


def build_koli_arabasi():
    begin()
    P = []
    trolley(P, 0.62, 0.86, (0.24, 0.80), 0.88)
    for i, (x, y, z) in enumerate(((-0.152, -0.205, 0), (0.152, -0.203, 0), (-0.151, 0.206, 0), (0.153, 0.204, 0), (-0.150, -0.204, 1), (0.152, -0.206, 1), (-0.153, 0.205, 1), (0.151, 0.204, 1))):
        P += koli(x, y, 0.810 + z * 0.299, i, (0.4, -0.5, 0.3, -0.3, 1.0, -0.8, -1.1, 0.7)[i])
    export([join(P, "Araba")], "koli_arabasi.glb")
    preview("koli_arabasi", (0, 0, 0.7), (1.7, -2.0, 1.4), 50, (620, 760))


def build_yemek():
    """100 x 50 x 90 cm meal trolley with trays on three levels."""
    begin()
    P = []
    trolley(P, 0.50, 1.00, (0.24, 0.50, 0.76), 0.84)
    tr, wh, li = pbr("tepsi", (0.34, 0.37, 0.38), rough=0.5), pbr("porselen", (0.80, 0.80, 0.77), rough=0.25), pbr("kapak", (0.50, 0.51, 0.53), rough=0.3, metal=0.7)
    for z in (0.250, 0.510, 0.770):
        for y in (-0.235, 0.235):
            P.append(loft("t", [(0.36, 0.40, 0.03, z), (0.40, 0.44, 0.035, z + 0.016), (0.39, 0.43, 0.033, z + 0.016), (0.35, 0.39, 0.03, z + 0.004)], tr))
            P.append(finish(lathe("k", [(0.095, z + 0.006), (0.100, z + 0.012), (0.090, z + 0.045), (0.050, z + 0.066), (0.014, z + 0.070), (0.014, z + 0.082), (0, z + 0.083)], 28, "Z", (-0.05, y - 0.04, 0)), li, 50))
            P.append(finish(lathe("b", [(0.030, z + 0.006), (0.040, z + 0.080), (0.037, z + 0.080), (0.028, z + 0.012), (0, z + 0.012)], 20, "Z", (0.10, y + 0.11, 0)), wh, 50))
    export([join(P, "Araba")], "yemek_arabasi.glb")
    preview("yemek_arabasi", (0, 0, 0.45), (1.4, -1.5, 1.2), 50, (700, 700))


def build_saat():
    """35 cm wall clock; hands at 12:00, the game turns them."""
    begin()
    R = 0.175
    rim_m = mat3("saat_cerceve", aged_plastic("saat_cerceve", (0.62, 0.61, 0.58), 861))
    face, ink = pbr("kadran", (0.88, 0.87, 0.82), rough=0.5), pbr("siyah", (0.022, 0.022, 0.024), rough=0.5)
    P = [finish(lathe("r", [(R - 0.004, 0), (R, 0.004), (R, 0.030), (R - 0.006, 0.041), (R - 0.014, 0.044), (R - 0.020, 0.040), (R - 0.022, 0.026)], 64, "Y"), rim_m, 30, cube=4),
         finish(lathe("k", [(R - 0.018, 0.026), (0, 0.026)], 64, "Y"), face)]
    for m in range(60):
        big = m % 5 == 0
        ln = 0.011 if big else 0.007
        t = box("t", (0.0042 if big else 0.0014, 0.0004, ln), (0, 0, 0))
        t.data.transform(Matrix.Translation(ring_pt(0.146 - ln / 2, m * 6, -0.0263)) @ Matrix.Rotation(math.radians(m * 6), 4, "Y"))
        P.append(finish(t, ink))
    for h in range(1, 13):
        P.append(label(str(h), 0.034, ring_pt(0.112, h * 30, -0.0264), ink, WALL, "arial.ttf"))
    P.append(finish(lathe("g", [(0.007, 0.026), (0.007, 0.034), (0, 0.035)], 20, "Y"), ink))
    H = [join(P, "Saat")]
    for nm, ln, w, y in (("Akrep", 0.078, 0.0075, 0.029), ("Yelkovan", 0.122, 0.0052, 0.0315)):
        o = finish(box(nm, (w, 0.0012, ln + 0.02), (0, -y, ln / 2 - 0.010), 0.0004, 1), ink)
        o.name = nm
        H.append(o)
    export(H, "gun_salonu_saati.glb")
    preview("saat", (0, 0, 0), (0.25, -0.85, 0.1), 60, (600, 600))


def build_ankesor():
    """Garden payphone on a post: dark blue shell, steel face, handset on the left. 'Bant' = tape over the speaker, Year 1 only (C2 7.1)."""
    begin()
    blue = mat3("govde", painted_metal("govde", (0.055, 0.085, 0.145), 0.45, 871, 512))
    st = STEEL("yuz", 872)
    bk, dk = pbr("bakalit", (0.02, 0.02, 0.022), rough=0.35), pbr("bosluk", (0.008, 0.008, 0.009), rough=0.9)
    P = [finish(box("direk", (0.13, 0.11, 0.95), (0, 0.03, 0.475), 0.006), blue, cube=2), finish(box("taban", (0.28, 0.24, 0.012), (0, 0.03, 0.006), 0.003), blue, cube=2)]
    P.append(finish(box("g", (0.32, 0.20, 0.72), (0, 0.01, 1.31), 0.022, 4), blue, 40, cube=2))
    yf = -0.090
    P.append(finish(box("sac", (0.33, 0.24, 0.014), (0, -0.005, 1.676), 0.006, 3), st, cube=3))                       # hood
    P.append(finish(box("yuz", (0.185, 0.010, 0.64), (0.055, yf - 0.003, 1.31), 0.004, 2), st, cube=3))
    y = yf - 0.0085
    for i, s in enumerate("123456789*0#"):
        x, z = 0.055 + (i % 3 - 1) * 0.031, 1.365 - (i // 3) * 0.029
        P.append(finish(box("t", (0.022, 0.007, 0.020), (x, y - 0.002, z), 0.0025, 2), st, cube=8))
        P.append(label(s, 0.014, (x, y - 0.0057, z - (0.003 if s == "*" else 0)), bk, WALL))
    P.append(finish(box("kart", (0.060, 0.012, 0.030), (0.085, y - 0.004, 1.555), 0.004, 2), st, cube=5))                # card and coin slots
    P.append(finish(box("kart2", (0.046, 0.002, 0.003), (0.085, y - 0.0102, 1.555)), dk))
    P.append(finish(box("para", (0.024, 0.008, 0.040), (0.012, y - 0.002, 1.555), 0.003, 2), st, cube=5))
    P.append(finish(box("para2", (0.003, 0.002, 0.028), (0.012, y - 0.0062, 1.555)), dk))
    P.append(finish(box("yonerge", (0.150, 0.002, 0.060), (0.055, y, 1.455), 0.0005), pbr("yonerge", (0.62, 0.60, 0.50), rough=0.6)))
    for k in range(4):
        P.append(finish(box("sat", (0.120 - 0.014 * (k % 3), 0.0006, 0.005), (0.048, y - 0.0013, 1.474 - k * 0.012)), bk))
    P.append(finish(box("kasa", (0.150, 0.010, 0.155), (0.055, y - 0.002, 1.130), 0.005, 2), st, cube=4))               # coin box
    P.append(finish(lathe("kilit", [(0.010, 0), (0.010, 0.004), (0, 0.004)], 18, "Y", (0.100, y - 0.007, 1.17)), bk))
    P.append(finish(box("iade", (0.055, 0.003, 0.036), (0.030, y - 0.0075, 1.095), 0.002), dk))
    P.append(finish(box("raf", (0.30, 0.100, 0.008), (0, yf - 0.045, 0.926), 0.003), st, cube=4))                        # shelf, top z = 0.930
    hx = -0.095
    for z in (1.505, 1.345):
        P.append(finish(box("besik", (0.058, 0.026, 0.030), (hx, yf - 0.010, z), 0.006, 3), st, cube=5))
    for i in range(9):                                             # speaker holes beside the cradle
        P.append(finish(lathe("sp", [(0.0026, 0), (0.0026, 0.0012), (0, 0.0012)], 8, "Y", (hx + (i % 3 - 1) * 0.011, yf, 1.245 - (i // 3) * 0.011)), dk))
    for o in handset():
        o.data.transform(Matrix.Translation((hx, yf - 0.048, 1.425)) @ Matrix.Rotation(0, 4, "Z"))
        P.append(finish(o, bk, 40))
    pts = [(hx, yf - 0.045, 1.320), (hx - 0.004, yf - 0.052, 1.20), (hx + 0.010, yf - 0.060, 1.06), (hx + 0.060, yf - 0.064, 0.995), (0.005, yf - 0.050, 1.02), (0.020, yf - 0.014, 1.045)]
    Q = []
    for i in range(len(pts) - 1):                                  # smooth armoured cord
        p0, p1, p2, p3 = (V(pts[max(0, min(len(pts) - 1, i + j))]) for j in (-1, 0, 1, 2))
        for k in range(8):
            t = k / 8
            Q.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    P.append(finish(sweep("kordon", Q, 0.0052, 10), st, 50, cube=12))
    body = join(P, "Ankesor")
    tp = pbr("bant", (0.60, 0.53, 0.36), rough=0.6)
    T = [finish(at(rot(box("b", (0.092, 0.0008, 0.030), (0, 0, 0)), q, "Y"), hx, yf - 0.0022 - 0.0006 * i, 1.234 + dz), tp) for i, (q, dz) in enumerate(((4, 0.013), (-5, -0.011)))]
    export([body, join(T, "Bant")], "ankesorlu_telefon.glb")
    preview("ankesor", (0, 0, 1.25), (0.55, -1.35, 1.45), 50, (600, 800))


def build_bakimda():
    begin()
    s = at(rot(sheet("Kagit", 0.297, 0.210, doc("bakimda.jpg"), seed=881, curl=0.003), 90, "X"), 0, -0.001, 0)
    tp = pbr("bant", (0.74, 0.68, 0.48), rough=0.5)
    P = [s]
    for x, z, q in ((-0.142, 0.100, 45), (0.142, 0.100, -45), (-0.142, -0.100, -45), (0.142, -0.100, 45), (0.0, 0.106, 0)):
        P.append(finish(at(rot(box("b", (0.055, 0.0006, 0.018), (0, 0, 0)), q, "Y"), x, -0.0062, z), tp))
    export([join(P, "Kagit")], "bakimda_kagit.glb")
    preview("bakimda", (0, 0, 0), (0.1, -0.48, 0.03), 55, (620, 480))


def build_postit_yarim():
    """Lower right corner torn off."""
    begin()
    s = sheet("Not", 0.076, 0.076, doc("postit_yarim.jpg"), seed=891, curl=0.003, nx=40, ny=40)
    for v in s.data.vertices:                                      # rows below the tear are pulled up to it
        x = v.co.x
        v.co.y = max(v.co.y, -0.020 + 0.0022 * math.sin(x * 260) + 0.0010 * math.sin(x * 910) - 0.20 * x)
    for lp in s.data.loops:
        c = s.data.vertices[lp.vertex_index].co
        s.data.uv_layers[0].data[lp.index].uv = (c.x / 0.076 + 0.5, c.y / 0.076 + 0.5)
    export([s], "postit_yarim.glb")
    preview("postit_yarim", (0, 0, 0), (0.02, -0.08, 0.16), 65, (600, 560))


def build_resim():
    begin()
    a = sheet("Bos", 0.297, 0.210, doc("resim_kopru.jpg"), seed=901, curl=0.003)
    b = sheet("Ev", 0.297, 0.210, doc("resim_kopru_ev.jpg"), seed=901, curl=0.003)
    export([a, b], "resim_kopru.glb")
    a.hide_render = True
    preview("resim_kopru", (0, 0, 0), (0, -0.2, 0.42), 55, (620, 480))


def build_karo():
    begin()
    s = sheet("Karo", 0.60, 0.60, doc("karo.jpg"), curl=0.0, nx=1, ny=1)
    for v in s.data.vertices:
        v.co.z = 0.004
    export([s], "zemin_karo.glb")
    preview("karo", (0, 0, 0), (0, -0.5, 0.9), 50, (560, 480))


ALL6 = {"ss0417": build_ss0417, "ss0231": lambda: build_closed("SS-0231", 803), "ss0303": lambda: build_closed("SS-0303", 804), "dosya": build_dosya, "ruhsat": build_ruhsat,
        "levha": build_levha, "zk3": build_zk3, "tkart": build_tkart, "koli": build_koli, "koli_arabasi": build_koli_arabasi, "yemek": build_yemek, "saat": build_saat,
        "ankesor": build_ankesor, "bakimda": build_bakimda, "postit": build_postit_yarim, "resim": build_resim, "karo": build_karo,
        "mezarlik": lambda: paper_glb("mezarlik_kayit", "mezarlik.jpg", 0.210, 0.297, 911),
        "harita": lambda: paper_glb("harita_alp", "harita.jpg", 0.62, 0.438, 912, 0.005, cam=0.9),
        "kroki": lambda: paper_glb("kroki_sahil", "kroki.jpg", 0.297, 0.210, 913, wall=True),
        "ekim": lambda: paper_glb("takvim_oda214", "takvim_ekim.jpg", 0.210, 0.297, 914, 0.002, True),
        "kasim": lambda: paper_glb("takvim_kasim", "takvim_kasim.jpg", 0.210, 0.297, 914, 0.002, True),
        "aralik": lambda: paper_glb("takvim_aralik", "takvim_aralik.jpg", 0.210, 0.297, 914, 0.002, True),
        "plan": lambda: paper_glb("plan_hastane", "plan_hastane.jpg", 0.70, 0.495, 915, 0.005, cam=1.0),
        "fark": lambda: paper_glb("plan_farki", "plan_farki.jpg", 0.210, 0.297, 916)}
for n in (_d[2].split(",") if len(_d) > 2 else ALL6):
    ALL6[n]()
