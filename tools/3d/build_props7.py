"""Eighth batch of props as GLB: the computer with the job ads (C1 2.6), the newspaper clipping (C2 5.4) and the furniture of the rooms.
No reference photo exists for any of them: shapes are production choices that follow the room descriptions and GORSEL_YON.md. All geometry and textures are original.

python tools/3d/make_documents7.py <preview_dir>/_docs
blender -b --python tools/3d/build_props7.py -- <out_dir> <preview_dir> [names]
Furniture stands on z = 0, front to -Y; wall things have their back on y = 0; papers lie flat, top edge +Y.
"""
import sys

_d7 = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_d7[0], _d7[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props5 import *

enamel = lambda n, c, seed, wear=0.12: mat3(n, painted_metal(n, c, wear, seed, 512))
steel = lambda n, seed, c=(0.58, 0.59, 0.60): mat3(n, brushed_metal(n, c, seed, dirt=0.16, metal=0.6, size=256))
plast = lambda n, c, seed: mat3(n, aged_plastic(n, c, seed, 256))
oak = lambda n, seed, c=(0.33, 0.20, 0.12), fr=22: wood(n, c, seed, size=512, fr=fr, k=0.11)


def out(P, fn, name="Govde", extra=()):
    export([join(P, name)] + list(extra), fn + ".glb")


def build_bilgisayar():
    begin()
    bk, gr = plast("pc_siyah", (0.055, 0.056, 0.060), 1001), plast("pc_tus", (0.085, 0.086, 0.090), 1002)
    P = [finish(box("govde", (0.540, 0.030, 0.325), (0, 0.012, 0.285), 0.008, 3), bk), finish(box("sirt", (0.30, 0.040, 0.20), (0, 0.040, 0.28), 0.014, 3), bk),
         finish(box("ayak", (0.060, 0.020, 0.16), (0, 0.055, 0.10), 0.006), bk), finish(box("taban", (0.26, 0.19, 0.014), (0, 0.035, 0.007), 0.006, 3), bk)]
    P.append(finish(box("klavye", (0.440, 0.140, 0.016), (-0.02, -0.235, 0.010), 0.005), bk))
    for r_ in range(5):
        n = 15 if r_ else 3
        for k in range(n):
            w = 0.0235 if r_ else (0.19 if k == 1 else 0.070)
            x = -0.222 + k * 0.0272 + 0.0135 if r_ else (-0.165, -0.020, 0.125)[k]
            P.append(finish(box("tus", (w, 0.0205, 0.007), (x + (0 if r_ else 0), -0.288 + r_ * 0.0255, 0.0205), 0.002, 1), gr))
    m = lathe("fare", [(0, 0.0), (0.032, 0.0), (0.034, 0.010), (0.028, 0.026), (0.012, 0.033), (0, 0.034)], 24, "Z")
    for v in m.data.vertices:
        v.co.y *= 1.6
    P.append(finish(at(m, 0.285, -0.225, 0.001), bk, 60))
    P.append(finish(sweep("kablo", [(0.285, -0.17, 0.008), (0.30, -0.08, 0.003), (0.26, 0.02, 0.003), (0.12, 0.10, 0.003)], 0.0018, 8), bk))
    e = mesh("Ekran", [(-0.256, -0.0036, 0.141), (0.256, -0.0036, 0.141), (0.256, -0.0036, 0.429), (-0.256, -0.0036, 0.429)], [(0, 1, 2, 3)], pbr("pc_ekran", rough=0.35, img=doc("ilan_ekran.jpg")))
    uv = e.data.uv_layers[0] if e.data.uv_layers else e.data.uv_layers.new(name="UVMap")
    for lp in e.data.loops:
        c = e.data.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((c.x + 0.256) / 0.512, (c.z - 0.141) / 0.288)
    out(P, "bilgisayar", extra=[e])


def build_kupur():
    begin()
    export([sheet("Kagit", 0.200, 0.260, doc("haber_kupuru.jpg"), seed=1011, curl=0.004)], "haber_kupuru.glb")


def build_hali():
    begin()
    s = sheet("Hali", 2.4, 1.6, doc("hali.jpg"), seed=1012, curl=0.0, nx=2, ny=2)
    for v in s.data.vertices:
        v.co.z = 0.006
    export([s], "hali.glb")


def build_hasta_yatagi():
    """Painted iron ward bed, 0.95 x 2.05 m, mattress top 0.56 m (same as the old boxes). 'Ortu' = blanket, tinted by the game."""
    begin()
    w_ = enamel("hy_boya", (0.72, 0.74, 0.71), 1021, 0.3)
    sh, pl = linen("hy_carsaf", 1022), linen("hy_yastik", 1023, (0.90, 0.90, 0.88))
    bl = linen("hy_ortu", 1024, (0.80, 0.80, 0.80))
    P = []
    for y, h in ((1.0, 0.98), (-1.0, 0.76)):
        x, k = 0.445, 0.10
        arc_ = [(-x + k - math.cos(a) * k, y, h - k + math.sin(a) * k) for a in np.linspace(0, math.pi / 2, 7)]
        P.append(finish(sweep("boru", [(-x, y, 0.02)] + arc_ + [(-p[0], p[1], p[2]) for p in arc_[::-1]] + [(x, y, 0.02)], 0.0175, 12, up=(0, 1, 0)), w_, 50, cube=3))
        P.append(finish(sweep("alt", [(-x, y, 0.42), (x, y, 0.42)], 0.012, 10), w_, 50, cube=3))
        for i in range(5):
            P.append(finish(cyl("cubuk", 0.0075, 0.42, h, -0.28 + i * 0.14, y, 10), w_, 50, cube=3))
        for sx in (-x, x):
            P.append(finish(cyl("lastik", 0.022, 0.0, 0.035, sx, y, 14), pbr("hy_lastik", (0.05, 0.05, 0.05), rough=0.9)))
    for sx in (-0.43, 0.43):
        P.append(finish(box("ray", (0.022, 1.98, 0.055), (sx, 0, 0.385), 0.003), w_, cube=2))
    for i in range(9):
        P.append(finish(box("lata", (0.86, 0.05, 0.010), (0, -0.88 + i * 0.22, 0.404), 0.002), w_, cube=2))
    m = grid_box("silte", (0.90, 1.94, 0.145), (0, 0, 0.482), 10, 20, 0.032)
    soft(m, 0.0016, 11, 4, 0.53)
    P.append(finish(m, sh, 60, cube=1.1))
    fo = grid_box("kivrim", (0.935, 0.20, 0.026), (0, 0.36, 0.5605), 12, 4, 0.011)
    soft(fo, 0.0015, 13, 7)
    P.append(finish(fo, sh, 60, cube=1.3))
    pi = grid_box("Yastik", (0.60, 0.38, 0.10), (0, 0.72, 0.600), 16, 12, 0.020)
    for v in pi.data.vertices:
        u, q = v.co.x / 0.30, (v.co.y - 0.72) / 0.19
        k = (1 - min(1, abs(u)) ** 3.2) * (1 - min(1, abs(q)) ** 3.0)
        v.co.z = 0.557 + (v.co.z - 0.550) * max(0.10, k * (1 - 0.3 * math.exp(-((u / 0.38) ** 2 + (q / 0.55) ** 2)))) * 0.95
    P.append(finish(pi, pl, 60, cube=1.6))
    o = grid_box("Ortu", (0.930, 1.36, 0.215), (0, -0.31, 0.462), 14, 20, 0.030)
    soft(o, 0.0022, 14, 6, 0.55)
    for v in o.data.vertices:                                     # hanging edge is not ruler-straight
        if v.co.z < 0.40:
            v.co.z += 0.010 * math.sin(v.co.y * 9) + 0.006 * math.sin(v.co.y * 23)
            v.co.x *= 1 + 0.012 * math.sin(v.co.y * 31)
    finish(o, bl, 60, cube=1.0)
    out(P, "hasta_yatagi", "Yatak", [o])


def build_komodin():
    begin()
    w_, kn = oak("km_ahsap", 1031), steel("km_kulp", 1032)
    P = [finish(box("ust", (1.0, 0.50, 0.030), (0, 0, 0.685), 0.006, 2), w_, cube=1.2), finish(box("govde", (0.96, 0.46, 0.60), (0, 0.01, 0.370), 0.003), w_, cube=1.2), finish(box("baza", (0.90, 0.40, 0.07), (0, 0.02, 0.035)), w_, cube=1.2)]
    for s in (-1, 1):
        P.append(finish(box("kapak", (0.462, 0.016, 0.40), (s * 0.237, -0.226, 0.285), 0.003), w_, cube=1.2))
        P.append(finish(box("ic", (0.34, 0.010, 0.28), (s * 0.237, -0.236, 0.285), 0.006), w_, cube=1.25))
        P.append(finish(box("cek", (0.462, 0.016, 0.150), (s * 0.237, -0.226, 0.575), 0.003), w_, cube=1.3))
        P.append(finish(lathe("kulp", [(0, 0), (0.007, 0), (0.007, 0.012), (0.015, 0.020), (0.012, 0.028), (0, 0.030)], 16, "Y", (s * 0.237, -0.234, 0.575)), kn))
        P.append(finish(lathe("kulp", [(0, 0), (0.007, 0), (0.007, 0.012), (0.015, 0.020), (0.012, 0.028), (0, 0.030)], 16, "Y", (s * 0.045, -0.234, 0.33)), kn))
    for o in P:
        if o.name.startswith("kulp"):
            for v in o.data.vertices:                             # lathe grows along +Y; knobs point to -Y
                v.co.y = -0.468 - v.co.y if v.co.y > -0.234 else v.co.y
            o.data.flip_normals()
    out(P, "komodin")


def table(fn, L, D, H, top, leg, r=0.03):
    P = [finish(box("tabla", (L, D, 0.030), (0, 0, H - 0.015), 0.008, 3), top, cube=1.1)]
    for s in (-1, 1):
        P.append(finish(box("kayit", (L - 0.18, 0.022, 0.075), (0, s * (D / 2 - 0.08), H - 0.068), 0.003), leg, cube=1.4))
        P.append(finish(box("kayit", (0.022, D - 0.18, 0.075), (s * (L / 2 - 0.08), 0, H - 0.068), 0.003), leg, cube=1.4))
        for q in (-1, 1):
            P.append(finish(loft("bacak", [(r * 1.3, r * 1.3, 0.004, 0.0), (r * 2, r * 2, 0.006, H - 0.03)], leg), leg, cube=1.4))
            at(P[-1], s * (L / 2 - 0.08), q * (D / 2 - 0.08), 0)
    return P


def build_masa_salon():
    begin()
    w_ = oak("ms_ahsap", 1041, (0.36, 0.21, 0.12))
    out(table("m", 1.40, 0.90, 0.75, w_, w_), "masa_salon")


def build_masa_yemekhane():
    begin()
    lam, st = plast("my_laminat", (0.74, 0.71, 0.62), 1051), steel("my_boru", 1052, (0.42, 0.43, 0.44))
    P = [finish(box("tabla", (2.60, 0.90, 0.026), (0, 0, 0.757), 0.008, 3), lam, cube=1.5), finish(box("kenar", (2.608, 0.908, 0.014), (0, 0, 0.757), 0.006, 2), pbr("my_kenar", (0.16, 0.12, 0.09), rough=0.6))]
    for s in (-1, 1):
        x = s * 1.08
        P.append(finish(sweep("bacak", [(x, -0.36, 0.012), (x, -0.36, 0.70), (x, -0.32, 0.738), (x, 0.32, 0.738), (x, 0.36, 0.70), (x, 0.36, 0.012)], 0.0165, 12), st, 50, cube=4))
        P.append(finish(sweep("alt", [(x, -0.36, 0.20), (x, 0.36, 0.20)], 0.010, 10), st, 50, cube=4))
    P.append(finish(sweep("bag", [(-1.08, 0, 0.20), (1.08, 0, 0.20)], 0.010, 10), st, 50, cube=4))
    out(P, "masa_yemekhane")


def build_koltuk():
    """Worn two-seat sofa, 2.0 m."""
    begin()
    r = np.random.default_rng(1061)
    a, f = value_noise(512, 6, r, 5), value_noise(512, 220, r, 2)
    col = np.array((0.27, 0.235, 0.20), np.float32) * (0.75 + 0.4 * a + 0.25 * (f - 0.5))[..., None]
    fb = pbr("kl_kumas", rough=0.95, spec=0.1, img=to_image("kl_kumas", col.astype(np.float32), TEX), nrm=to_image("kl_kumas_n", normal_from_height(a * 3 + f, 0.8), TEX, noncolor=True))
    w_ = oak("kl_ahsap", 1062)
    P = [finish(box("govde", (1.96, 0.72, 0.16), (0, 0.0, 0.205), 0.02, 3), fb, 60, cube=2)]
    for s in (-1, 1):
        for q in (-0.28, 0.28):
            P.append(finish(cyl("ayak", 0.022, 0.0, 0.13, s * 0.90, q, 14), w_))
        c = grid_box("minder", (0.82, 0.60, 0.16), (s * 0.412, -0.05, 0.365), 10, 8, 0.045)
        for v in c.data.vertices:
            if v.co.z > 0.40:
                v.co.z += 0.022 * math.cos((v.co.x - s * 0.412) * 3.4) * math.cos((v.co.y + 0.05) * 4.6) - 0.018
        P.append(finish(c, fb, 60, cube=2))
        b = grid_box("sirt", (0.82, 0.17, 0.44), (0, 0, 0), 10, 2, 0.055)
        P.append(finish(at(rot(b, -9, "X"), s * 0.412, 0.265, 0.62), fb, 60, cube=2))
        P.append(finish(box("kol", (0.15, 0.74, 0.34), (s * 0.915, 0.0, 0.43), 0.045, 4), fb, 60, cube=2))
    P.append(finish(at(rot(box("arka", (1.96, 0.10, 0.58), (0, 0, 0), 0.03, 3), -7, "X"), 0, 0.345, 0.55), fb, 60, cube=2))
    out(P, "koltuk")


def build_radyator():
    begin()
    w_ = enamel("rd_boya", (0.74, 0.73, 0.68), 1071, 0.25)
    P = []
    n = 18
    for i in range(n):
        x = (i - (n - 1) / 2) * 0.062
        for y in (-0.055, -0.115):
            P.append(finish(loft("dilim", [(0.030, 0.036, 0.012, 0.13), (0.046, 0.046, 0.016, 0.16), (0.040, 0.040, 0.016, 0.20), (0.040, 0.040, 0.016, 0.58), (0.046, 0.046, 0.016, 0.62), (0.030, 0.036, 0.012, 0.655)], w_), w_, 50, cube=2))
            at(P[-1], x, y, 0)
        P.append(finish(box("bag", (0.060, 0.060, 0.030), (x, -0.085, 0.185), 0.008), w_, cube=2))
        P.append(finish(box("bag", (0.060, 0.060, 0.030), (x, -0.085, 0.600), 0.008), w_, cube=2))
    for s in (-1, 1):
        P.append(finish(box("ayak", (0.03, 0.10, 0.15), (s * 0.46, -0.085, 0.075), 0.005), w_, cube=2))
    P.append(finish(sweep("boru", [(0.54, -0.085, 0.185), (0.63, -0.085, 0.185), (0.63, -0.085, 0.0)], 0.011, 10), w_, 50, cube=3))
    P.append(finish(cyl("vana", 0.020, 0.16, 0.235, 0.60, -0.085, 16), pbr("rd_vana", (0.10, 0.10, 0.10), rough=0.5)))
    out(P, "radyator")


def door(fn, c, seed, kick, frame):
    begin()
    m, fr, st = (enamel(fn + "_b", c, seed, 0.12) if kick else oak(fn + "_b", seed, c)), enamel(fn + "_k", frame, seed + 1, 0.1), steel(fn + "_kol", seed + 2)
    P = [finish(box("kanat", (0.90, 0.030, 2.06), (0, -0.015, 1.035), 0.003), m, cube=0.8)]
    for s in (-1, 1):
        P.append(finish(box("sove", (0.075, 0.050, 2.16), (s * 0.4905, -0.025, 1.08), 0.005), fr, cube=1))
    P.append(finish(box("sove", (1.056, 0.050, 0.075), (0, -0.025, 2.1225), 0.005), fr, cube=1))
    if kick:
        P.append(finish(box("tekme", (0.84, 0.003, 0.26), (0, -0.032, 0.17), 0.001), st, cube=2))
    else:
        for z, h in ((0.55, 0.72), (1.50, 0.86)):
            P.append(finish(box("pano", (0.64, 0.012, h), (0, -0.032, z), 0.010, 2), m, cube=0.85))
    P.append(finish(box("ayna", (0.042, 0.006, 0.20), (-0.385, -0.033, 1.02), 0.002), st, cube=5))
    P.append(finish(sweep("kol", [(-0.385, -0.033, 1.05), (-0.385, -0.082, 1.05), (-0.372, -0.090, 1.05), (-0.275, -0.090, 1.048)], 0.0085, 12), st, 60, cube=5))
    for z in (0.25, 1.05, 1.85):
        P.append(finish(cyl("mentese", 0.009, z - 0.05, z + 0.05, 0.452, -0.036, 12), st))
    out(P, fn, "Kapi")


def build_kapi_oda(): door("kapi_oda", (0.34, 0.235, 0.155), 1081, False, (0.56, 0.55, 0.48))
def build_kapi_metal(): door("kapi_metal", (0.37, 0.42, 0.38), 1085, True, (0.30, 0.32, 0.30))


def counter(fn, L, H, D, c, seed, top, panels):
    begin()
    b = plast(fn + "_g", c, seed) if top != "ahsap" else oak(fn + "_g", seed, c)
    t = steel(fn + "_u", seed + 1, (0.62, 0.63, 0.64)) if top == "celik" else plast(fn + "_u", (0.50, 0.47, 0.40), seed + 1) if top == "laminat" else oak(fn + "_u", seed + 1, (0.26, 0.15, 0.09))
    P = [finish(box("govde", (L - 0.06, D - 0.06, H - 0.12), (0, 0.01, 0.08 + (H - 0.12) / 2), 0.003), b, cube=1), finish(box("baza", (L - 0.14, D - 0.14, 0.08), (0, 0.03, 0.04)), pbr(fn + "_baza", (0.05, 0.05, 0.05), rough=0.8)),
         finish(box("ust", (L, D, 0.040), (0, 0, H - 0.020), 0.006, 3), t, cube=1)]
    w = (L - 0.10) / panels
    st = steel(fn + "_k", seed + 2)
    for k in range(panels):
        x = -L / 2 + 0.05 + w * (k + 0.5)
        P.append(finish(box("panel", (w - 0.016, 0.014, H - 0.20), (x, -D / 2 + 0.036, 0.10 + (H - 0.20) / 2), 0.004), b, cube=1))
        if top == "celik":
            P.append(finish(box("kulp", (0.012, 0.022, 0.14), (x + (w / 2 - 0.05) * (1 if k % 2 == 0 else -1), -D / 2 + 0.018, H - 0.26), 0.004), st))
        else:
            P.append(finish(box("ic", (w - 0.14, 0.010, H - 0.36), (x, -D / 2 + 0.026, 0.10 + (H - 0.20) / 2), 0.005), b, cube=1.05))
    out(P, fn)


def build_banko_istasyon(): counter("banko_istasyon", 3.2, 1.05, 0.60, (0.52, 0.57, 0.50), 1101, "laminat", 4)
def build_banko_giris(): counter("banko_giris", 4.0, 1.00, 0.80, (0.36, 0.235, 0.145), 1105, "ahsap", 5)
def build_tezgah_mutfak(): counter("tezgah_mutfak", 2.4, 0.90, 0.80, (0.70, 0.73, 0.73), 1109, "celik", 4)
def build_tezgah_servis(): counter("tezgah_servis", 5.0, 1.00, 0.60, (0.70, 0.73, 0.73), 1113, "celik", 7)
def build_tezgah_istasyon(): counter("tezgah_istasyon", 1.4, 1.00, 0.50, (0.66, 0.69, 0.68), 1117, "celik", 2)
def build_tezgah_daire(): counter("tezgah_daire", 1.6, 0.90, 0.55, (0.42, 0.28, 0.18), 1121, "laminat", 3)


def build_ocak():
    """Kitchen range with a pot: the cook's own stove (C3 13.3)."""
    begin()
    w_, bk, st = enamel("oc_emaye", (0.78, 0.78, 0.75), 1131, 0.15), pbr("oc_dokum", (0.03, 0.03, 0.032), rough=0.7), steel("oc_celik", 1132)
    P = [finish(box("govde", (0.80, 0.66, 0.84), (0, 0, 0.45), 0.006), w_, cube=1.5), finish(box("ust", (0.80, 0.68, 0.014), (0, 0, 0.877), 0.004), st, cube=2), finish(box("firin", (0.62, 0.014, 0.42), (0, -0.335, 0.40), 0.008), w_, cube=1.6),
         finish(box("cam", (0.42, 0.006, 0.22), (0, -0.343, 0.40), 0.004), pbr("oc_cam", (0.02, 0.02, 0.022), rough=0.12)), finish(sweep("kol", [(-0.27, -0.345, 0.655), (-0.27, -0.375, 0.655), (0.27, -0.375, 0.655), (0.27, -0.345, 0.655)], 0.009, 10), st, 60)]
    for x in (-0.20, 0.20):
        for y in (-0.16, 0.16):
            P.append(finish(cyl("goz", 0.055, 0.884, 0.896, x, y, 20), bk))
            for a in range(4):
                P.append(finish(at(rot(box("izgara", (0.26, 0.010, 0.014), (0, 0, 0), 0.002), a * 45, "Z"), x, y, 0.905), bk))
    for k in range(5):
        P.append(finish(lathe("dugme", [(0, 0), (0.020, 0), (0.018, -0.022), (0, -0.024)][::-1], 16, "Y", (-0.28 + k * 0.14, -0.330, 0.79)), bk))
    P.append(finish(lathe("tencere", [(0, 0.912), (0.125, 0.912), (0.130, 0.920), (0.130, 1.085), (0.134, 1.090), (0.128, 1.092), (0.118, 1.100), (0.03, 1.118), (0.012, 1.120), (0.012, 1.135), (0.020, 1.145), (0, 1.150)], 32, "Z", (-0.20, 0.16, 0)), st, 50, cube=3))
    out(P, "ocak")


def bench(fn, L, D, back, seed):
    begin()
    w_, ir = oak(fn + "_a", seed, (0.33, 0.20, 0.12)), enamel(fn + "_d", (0.10, 0.11, 0.11), seed + 1, 0.3)
    P = []
    n = 5
    for k in range(n):
        P.append(finish(box("lata", (L, D / n - 0.012, 0.028), (0, -D / 2 + D / n * (k + 0.5), 0.446), 0.005), w_, cube=1.2))
    if back:
        for z in (0.62, 0.72, 0.82):
            P.append(finish(at(rot(box("sirt", (L, 0.022, 0.078), (0, 0, 0), 0.005), -10, "X"), 0, D / 2 + 0.012 + (z - 0.45) * 0.17, z), w_, cube=1.2))
    for s in (-1, 1):
        x = s * (L / 2 - 0.18)
        P.append(finish(sweep("ayak", [(x, -D / 2 + 0.02, 0.0), (x, -D / 2 + 0.05, 0.42), (x, D / 2 - 0.04, 0.42), (x, D / 2, 0.0)], 0.017, 10), ir, 50, cube=3))
        if back:
            P.append(finish(sweep("dik", [(x, D / 2 - 0.05, 0.42), (x, D / 2 + 0.035, 0.50), (x, D / 2 + 0.100, 0.87)], 0.014, 10), ir, 50, cube=3))
    out(P, fn)


def build_bank_bahce(): bench("bank_bahce", 2.0, 0.46, False, 1141)
def build_bank_koridor(): bench("bank_koridor", 1.9, 0.36, True, 1145)


def build_agac():
    """Garden tree, about 5.6 m: branching trunk and single leaves as geometry (no alpha)."""
    begin()
    r = np.random.default_rng(1151)
    a = value_noise(512, 7, r, 5)
    y = np.linspace(0, 1, 512)[None, :]
    g = 0.5 + 0.5 * np.sin((y * 26 + a * 3.0) * 2 * math.pi)
    col = np.array((0.20, 0.155, 0.115), np.float32) * (0.55 + 0.55 * g + 0.25 * a)[..., None]
    bark = pbr("ag_kabuk", rough=0.95, spec=0.1, img=to_image("ag_kabuk", col.astype(np.float32), TEX), nrm=to_image("ag_kabuk_n", normal_from_height(g * 2.5 + a, 1.0), TEX, noncolor=True))
    V, F, tips = [], [], []

    def limb(p, d, L, r0, depth):
        n, seg = 8 if depth < 2 else 5, 7 if depth == 0 else 5
        p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d)
        rows = []
        for i in range(seg + 1):
            t = i / seg
            rr = r0 * (1 - 0.45 * t) * (1.35 - 0.35 * min(1, t * 6) if depth == 0 else 1)
            u = np.cross(d, (0.3, 1, 0.1)); u /= np.linalg.norm(u)
            w = np.cross(d, u)
            rows.append(len(V))
            for k in range(n):
                q = 2 * math.pi * k / n
                V.append(tuple(p + (u * math.cos(q) + w * math.sin(q)) * rr * (1 + 0.08 * math.sin(q * 3 + depth))))
            if i == seg:
                break
            if depth >= 2 and i >= 1:
                tips.append(p.copy())
            p = p + d * L / seg
            d = d + r.normal(0, 0.10 + 0.04 * depth, 3) + np.array((0, 0, 0.05))
            d /= np.linalg.norm(d)
        for a_, b_ in zip(rows, rows[1:]):
            F.extend((a_ + k, a_ + (k + 1) % n, b_ + (k + 1) % n, b_ + k) for k in range(n))
        tips.append(p.copy())
        if depth < 3:
            m = (5, 4, 4)[depth]
            off = r.uniform(0, 6.28)
            for k in range(m):
                q = off + 2 * math.pi * k / m + r.normal(0, 0.25)
                nd = d * (0.55 if depth == 0 else 0.7) + np.array((math.cos(q), math.sin(q), r.uniform(-0.05, 0.45))) * 0.85
                limb(p - d * L * (0.10 * k if depth == 0 else 0.15 * (k % 3)), nd, L * r.uniform(0.52, 0.68) * (0.86 if depth == 0 else 1), r0 * 0.50, depth + 1)
    limb((0, 0, -0.05), (0.03, 0.02, 1), 2.5, 0.19, 0)
    t = mesh("Govde", V, F, bark, 60, cube=1.1)
    T = np.array([p for p in tips if p[2] > 2.3])
    LV, LF = ([], [], []), ([], [], [])
    for i in range(6200):
        c = T[r.integers(len(T))] + r.normal(0, 0.17, 3)
        d = r.normal(0, 1, 3) + np.array((0, 0, -0.35)); d /= np.linalg.norm(d)
        u = np.cross(d, r.normal(0, 1, 3)); u /= np.linalg.norm(u)
        L, W = r.uniform(0.085, 0.145), r.uniform(0.028, 0.045)
        nrm = np.cross(d, u) * 0.018
        k = i % 3
        b = len(LV[k])
        LV[k].extend([tuple(c), tuple(c + d * L * 0.5 + u * W + nrm), tuple(c + d * L), tuple(c + d * L * 0.5 - u * W + nrm)])
        LF[k].extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
    O = [t] + [mesh("Yaprak%d" % k, LV[k], LF[k], pbr("ag_yaprak%d" % k, ((0.13, 0.19, 0.065), (0.19, 0.24, 0.085), (0.27, 0.25, 0.085))[k], rough=0.75, spec=0.2, double=True), 180) for k in range(3)]
    export(O, "agac.glb")


def build_su_deposu():
    begin()
    ir, tk = enamel("sd_demir", (0.30, 0.32, 0.33), 1161, 0.5), enamel("sd_kazan", (0.44, 0.47, 0.49), 1162, 0.6)
    P = []
    c = [(-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)]
    for x, y in c:
        P.append(finish(sweep("ayak", [(x * 1.25, y * 1.25, 0), (x * 0.9, y * 0.9, 3.5)], 0.055, 8), ir, 50, cube=1))
    for z in (1.1, 2.3, 3.45):
        k = 1.25 - 0.35 * z / 3.5
        for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
            P.append(finish(sweep("kusak", [(x0 * k, y0 * k, z), (x1 * k, y1 * k, z)], 0.030, 6), ir, 50, cube=1))
            if z < 3.4:
                k2 = 1.25 - 0.35 * (z + 1.15) / 3.5
                P.append(finish(sweep("capraz", [(x0 * k, y0 * k, z), (x1 * k2, y1 * k2, z + 1.15)], 0.016, 6), ir, 50, cube=1))
    P.append(finish(lathe("kazan", [(0, 3.42), (0.55, 3.45), (0.95, 3.60), (1.02, 3.72), (1.02, 4.95), (1.07, 4.98), (1.07, 5.02), (0.55, 5.28), (0.10, 5.40), (0.10, 5.50), (0, 5.52)], 40, "Z"), tk, 40, cube=0.8))
    for z in (4.05, 4.60):
        P.append(finish(lathe("cember", [(1.02, z - 0.02), (1.035, z - 0.02), (1.035, z + 0.02), (1.02, z + 0.02)], 40, "Z"), ir, 40, cube=1))
    for s in (-1, 1):
        P.append(finish(sweep("merdiven", [(s * 0.18, -1.07, 0), (s * 0.18, -1.07, 5.0)], 0.018, 6), ir, 50))
    for k in range(16):
        P.append(finish(sweep("basamak", [(-0.18, -1.07, 0.3 + k * 0.3), (0.18, -1.07, 0.3 + k * 0.3)], 0.011, 6), ir, 50))
    out(P, "su_deposu")


def build_cesme():
    """Stone garden fountain with one tap, 0.8 x 0.8 m."""
    begin()
    r = np.random.default_rng(1171)
    a, f = value_noise(512, 5, r, 5), value_noise(512, 100, r, 3)
    col = np.array((0.47, 0.46, 0.42), np.float32) * (0.60 + 0.45 * a + 0.30 * (f - 0.5))[..., None]
    tas = pbr("cs_tas", rough=0.92, spec=0.15, img=to_image("cs_tas", col.astype(np.float32), TEX), nrm=to_image("cs_tas_n", normal_from_height(a * 2 + f * 1.6, 1.0), TEX, noncolor=True))
    br = pbr("cs_pirinc", (0.45, 0.33, 0.14), rough=0.4, metal=0.8)
    P = [finish(box("govde", (0.80, 0.30, 1.12), (0, 0.25, 0.56), 0.018, 2), tas, cube=1.2), finish(box("baslik", (0.90, 0.38, 0.08), (0, 0.24, 1.16), 0.016, 2), tas, cube=1.2), finish(box("nis", (0.50, 0.020, 0.56), (0, 0.098, 0.74), 0.008), tas, cube=1.6)]
    for s in (-1, 1):
        P.append(finish(box("yalak", (0.08, 0.50, 0.36), (s * 0.36, -0.15, 0.18), 0.014), tas, cube=1.2))
    P.append(finish(box("yalak", (0.80, 0.08, 0.36), (0, -0.36, 0.18), 0.014), tas, cube=1.2))
    P.append(finish(box("dip", (0.70, 0.46, 0.06), (0, -0.13, 0.05)), tas, cube=1.2))
    P.append(finish(box("su", (0.64, 0.44, 0.004), (0, -0.12, 0.235)), pbr("cs_su", (0.05, 0.065, 0.06), rough=0.06, spec=0.6)))
    P.append(finish(sweep("musluk", [(0, 0.09, 0.76), (0, -0.03, 0.76), (0, -0.065, 0.745), (0, -0.070, 0.70)], 0.015, 12), br, 60))
    P.append(finish(sweep("kol", [(-0.045, -0.01, 0.80), (0.045, -0.01, 0.80)], 0.008, 10), br, 60))
    P.append(finish(cyl("mil", 0.008, 0.76, 0.80, 0, -0.01, 10), br))
    out(P, "cesme")


def build_perde():
    """Pair of curtains on a rail for the 1.8 m windows; centre = window centre, back on y = 0."""
    begin()
    cl = linen("pr_kumas", 1181, (0.66, 0.62, 0.50))
    cl.use_backface_culling = False
    P = [finish(rot(cyl("ray", 0.011, -1.16, 1.16, 0, 0, 12), 90, "Y"), steel("pr_ray", 1182))]
    at(P[0], 0, -0.16, 0.80)
    for s in (-1, 1):
        vs, fs = [], []
        nx, nz = 44, 10
        for j in range(nz + 1):
            t = j / nz
            for i in range(nx + 1):
                u = i / nx
                x = s * (1.14 - u * (0.34 + 0.05 * math.sin(t * 3)))
                vs.append((x, -0.16 + (0.016 + 0.018 * t) * math.sin(u * 2 * math.pi * 5.5 + 0.6 * t), 0.80 - 1.66 * t))
        for j in range(nz):
            for i in range(nx):
                q = j * (nx + 1) + i
                fs.append((q, q + 1, q + nx + 2, q + nx + 1))
        P.append(mesh("perde", vs, fs, pbr("pr_k", (0.62, 0.58, 0.46), rough=0.95, spec=0.1, double=True), 60, cube=1))
        P.append(finish(box("ayak", (0.016, 0.16, 0.016), (s * 1.12, -0.08, 0.80)), steel("pr_ray2", 1183)))
    out(P, "perde")


def build_dosya_dolabi():
    begin()
    g, st = enamel("dd_boya", (0.40, 0.43, 0.41), 1191, 0.25), steel("dd_kulp", 1192)
    P = [finish(box("govde", (0.46, 0.60, 1.32), (0, 0.01, 0.66), 0.006), g, cube=1)]
    for k in range(4):
        z = 0.18 + k * 0.320
        P.append(finish(box("cekmece", (0.425, 0.016, 0.300), (0, -0.297, z), 0.004), g, cube=1.1))
        P.append(finish(box("etiket", (0.085, 0.004, 0.040), (0, -0.307, z + 0.075), 0.001), st))
        P.append(finish(box("kart", (0.072, 0.002, 0.028), (0, -0.3095, z + 0.075)), pbr("dd_kart", (0.78, 0.76, 0.68), rough=0.9)))
        P.append(finish(sweep("kulp", [(-0.06, -0.304, z), (-0.055, -0.330, z), (0.055, -0.330, z), (0.06, -0.304, z)], 0.006, 10), st, 60))
    out(P, "dosya_dolabi")


def build_pano_mantar():
    begin()
    r = np.random.default_rng(1201)
    a, f = value_noise(512, 40, r, 3), value_noise(512, 200, r, 2)
    col = np.array((0.50, 0.34, 0.19), np.float32) * (0.62 + 0.45 * a + 0.35 * (f - 0.5))[..., None]
    P = [finish(box("mantar", (1.14, 0.010, 0.74), (0, -0.008, 0)), pbr("pm_mantar", rough=0.95, img=to_image("pm_mantar", col.astype(np.float32), TEX)), cube=2)]
    w_ = oak("pm_cerceve", 1202)
    for s in (-1, 1):
        P.append(finish(box("c", (0.030, 0.024, 0.80), (s * 0.585, -0.012, 0), 0.004), w_, cube=1.5))
        P.append(finish(box("c", (1.20, 0.024, 0.030), (0, -0.012, s * 0.385), 0.004), w_, cube=1.5))
    pap = doc("ilan_kagit.jpg")
    for k, (x, z, d_, h) in enumerate(((-0.40, 0.10, 2, 0.297), (-0.15, 0.14, -3, 0.26), (0.10, 0.06, 1, 0.297), (0.40, 0.12, -2, 0.24), (-0.28, -0.22, 4, 0.20), (0.34, -0.19, 3, 0.22))):
        s_ = sheet("k%d" % k, h * 0.707, h, pap, seed=1203 + k, curl=0.002, nx=6, ny=8)
        rot(s_, d_, "Z"); rot(s_, 90, "X"); at(s_, x, -0.016, z)
        P.append(s_)
        P.append(finish(rot(cyl("igne", 0.006, 0, 0.010, 0, 0, 12), 90, "X"), pbr("pm_igne%d" % (k % 2), ((0.45, 0.07, 0.06), (0.08, 0.17, 0.40))[k % 2], rough=0.4)))
        at(P[-1], x, -0.018, z + h * 0.44)
    out(P, "pano_mantar")


def build_korkuluk():
    """Hand rail for the 8 steps of the stair (17 cm rise, 30 cm run); first step at y = 0."""
    begin()
    ir, w_ = enamel("kr_demir", (0.16, 0.18, 0.18), 1211, 0.4), oak("kr_ahsap", 1212)
    P = []
    for k in range(8):
        P.append(finish(cyl("dikme", 0.009, 0.17 * (k + 1), 0.17 * (k + 1) + 0.86, 0, 0.30 * k, 10), ir, 50, cube=3))
    e = [(0, -0.12, 0.17 + 0.80), (0, 0.0, 0.17 + 0.87), (0, 2.1, 1.36 + 0.87), (0, 2.22, 1.36 + 0.90)]
    P.append(finish(sweep("kupeste", e, 0.024, 14), w_, 60, cube=2))
    P.append(finish(sweep("alt", [(0, -0.02, 0.17 + 0.12), (0, 2.12, 1.36 + 0.14)], 0.009, 10), ir, 50))
    out(P, "korkuluk")


def build_menfez():
    begin()
    m = enamel("mf_boya", (0.62, 0.62, 0.57), 1221, 0.3)
    P = [finish(box("arka", (0.46, 0.004, 0.26), (0, -0.002, 0)), pbr("mf_ic", (0.015, 0.015, 0.016), rough=0.9))]
    for s in (-1, 1):
        P.append(finish(box("c", (0.030, 0.016, 0.30), (s * 0.235, -0.008, 0), 0.003), m, cube=2))
        P.append(finish(box("c", (0.50, 0.016, 0.030), (0, -0.008, s * 0.135), 0.003), m, cube=2))
    for k in range(9):
        P.append(finish(at(rot(box("k", (0.44, 0.018, 0.003), (0, 0, 0)), 35, "X"), 0, -0.009, -0.104 + k * 0.026), m, cube=2))
    out(P, "menfez")


def build_anahtar():
    begin()
    m = plast("ea_plastik", (0.76, 0.74, 0.66), 1231)
    out([finish(box("g", (0.080, 0.010, 0.080), (0, -0.005, 0), 0.003, 2), m), finish(at(rot(box("t", (0.034, 0.008, 0.050), (0, 0, 0), 0.002), 5, "X"), 0, -0.011, 0), m)], "elektrik_anahtari")


ALL7 = {k[6:]: v for k, v in list(globals().items()) if k.startswith("build_") and v.__module__ == __name__}
for n in (_d7[2].split(",") if len(_d7) > 2 else ALL7):
    ALL7[n]()