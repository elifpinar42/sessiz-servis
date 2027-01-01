"""Fifth batch of props (chapters 3, 11, 13, 16) as GLB. All geometry and textures are original; none of these objects has a
reference photo (object.md text only, or no entry at all), so the look is a production choice.

blender -b --python tools/3d/render_foto.py -- <preview_dir>/_docs/foto_genc.png     (picture inside foto_genc)
blender -b --python tools/3d/build_props4.py -- <out_dir> <preview_dir> [names]
Needs <preview_dir>/_docs from make_documents3.ps1. Axes and pivots as in build_props3.py.
"""
import sys

_c = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_c[0], _c[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props3 import *


def build_klasor_duz():
    """Ece's folder (C1 3.6): plain card cover, a few sheets, no label: the story does not say what is on it."""
    begin()
    k = kraft("klasor_duz", 611, (0.56, 0.47, 0.33))
    P = []
    folder(P, k, 0.230, 0.310)
    pap = pbr("kagit", (0.87, 0.85, 0.79), rough=0.95)
    for i in range(3):
        P.append(finish(at(rot(box("kagit", (0.210, 0.297, 0.0006)), 0.7 * (i - 1), "Z"), 0.008 + 0.002 * i, 0.001 * i, 0.0024 + 0.0008 * i), pap))
    export([join(P, "Klasor")], "klasor_duz.glb")
    preview("klasor_duz", (0, 0, 0), (0.10, -0.33, 0.42), 55)


def build_dolap():
    """Janitor cabinet (object.md: painted metal, mop and bucket). Wider and deeper than its 180x60x40 proposal: a person stands inside."""
    begin()
    g = mat3("td_boya", painted_metal("td_boya", (0.42, 0.45, 0.44), 0.07, 621, 1024))
    dark = pbr("td_ic", (0.20, 0.21, 0.21), rough=0.8)
    st = pbr("td_kol", (0.50, 0.50, 0.50), rough=0.35, metal=1.0)
    W, D, H = 1.00, 0.85, 2.10
    P = [finish(box("arka", (W, 0.02, H), (0, D / 2 - 0.01, H / 2)), g, cube=1.3), finish(box("taban", (W, D, 0.03), (0, 0, 0.015)), g, cube=1.3), finish(box("tavan", (W, D, 0.03), (0, 0, H - 0.015)), g, cube=1.3)]
    for s in (-1, 1):
        P.append(finish(box("yan", (0.02, D, H), (s * (W / 2 - 0.01), 0, H / 2)), g, cube=1.3))
        P.append(finish(box("dikme", (0.06, 0.03, H), (s * (W / 2 - 0.03), -D / 2 + 0.015, H / 2), 0.003), g, cube=1.3))
    P.append(finish(box("raf", (W - 0.04, 0.24, 0.016), (0, D / 2 - 0.13, 1.84)), dark))
    for x, r, h, c in ((-0.34, 0.040, 0.20, (0.80, 0.80, 0.76)), (-0.24, 0.036, 0.17, (0.16, 0.30, 0.46)), (0.28, 0.045, 0.15, (0.62, 0.58, 0.44))):
        P.append(finish(lathe("sise", [(0, 0), (r, 0.002), (r, h * 0.70), (r * 0.35, h * 0.84), (r * 0.35, h), (0, h)], 20, "Z", (x, D / 2 - 0.13, 1.848)), pbr("sise%d" % int(x * 100), c, rough=0.4)))
    wd = pbr("sap", (0.52, 0.38, 0.22), rough=0.7)                              # mop and bucket in the back corner
    P.append(finish(sweep("sap", [(0.36, 0.20, 0.30), (0.42, 0.36, 1.62)], 0.011, 10), wd))
    st2 = pbr("ip", (0.62, 0.60, 0.53), rough=1.0)
    r = np.random.default_rng(622)
    for i in range(26):
        a, q = r.uniform(0, 6.28), r.uniform(0.03, 0.085)
        P.append(finish(sweep("ip", [(0.36, 0.20, 0.31), (0.36 + math.cos(a) * q * 0.6, 0.20 + math.sin(a) * q * 0.6, 0.29), (0.36 + math.cos(a) * q, 0.20 + math.sin(a) * q, r.uniform(0.16, 0.20))], 0.0045, 5), st2))
    P.append(finish(lathe("kova", [(0, 0.032), (0.105, 0.032), (0.140, 0.270), (0.148, 0.274), (0.146, 0.282), (0.134, 0.276), (0.100, 0.044), (0, 0.044)], 32, "Z", (0.34, 0.22, 0)), pbr("kova", (0.17, 0.24, 0.30), rough=0.5)))
    f = -D / 2
    d = []                                                                     # door: hinge at the left front edge, real gaps between the slats
    dw, z0, z1, a0, a1 = W - 0.13, 0.05, H - 0.05, 1.38, 1.80
    for (w, h, x, z) in ((dw, a0 - z0, dw / 2, (a0 + z0) / 2), (dw, z1 - a1, dw / 2, (a1 + z1) / 2), (0.10, a1 - a0, 0.05, (a0 + a1) / 2), (0.10, a1 - a0, dw - 0.05, (a0 + a1) / 2)):
        d.append(finish(box("k", (w, 0.018, h), (x, 0, z), 0.002), g, cube=1.3))
    for i in range(7):
        d.append(finish(at(rot(box("lata", (dw - 0.19, 0.046, 0.004), (0, 0, 0)), -38, "X"), dw / 2, 0, a0 + 0.030 + i * 0.060), g, cube=1.3))
    d.append(finish(box("plaka", (0.032, 0.006, 0.12), (dw - 0.050, -0.011, 1.02), 0.002), st))
    d.append(finish(sweep("kol", [(dw - 0.050, -0.012, 1.05), (dw - 0.050, -0.042, 1.05), (dw - 0.050, -0.044, 0.97)], 0.0075, 10), st))
    d = join(d, "Kapi")
    d.location = (-dw / 2, f + 0.012, 0)
    export([join(P, "Govde"), d], "temizlik_dolabi.glb")
    d.rotation_euler = (0, 0, math.radians(-70))
    preview("temizlik", (0, 0, 1.0), (-0.9, -3.4, 1.7), 42, (560, 760))


def blade(x0, y0, z0, a, L, w, lift, droop, mat, seed):
    """One leaf: a curved, folded strip from a stem base."""
    vs, fs, n = [], [], 9
    for i in range(n + 1):
        t = i / n
        d = L * t
        z = z0 + lift * math.sin(t * math.pi * 0.55) - droop * t * t
        b = w * math.sin(math.pi * min(1.0, 0.10 + t * 0.90)) ** 0.8
        cx, cy = x0 + math.cos(a) * d, y0 + math.sin(a) * d
        for s, h in ((-1, 0.10 * w), (0, 0), (1, 0.10 * w)):
            vs.append((cx - math.sin(a) * b * s, cy + math.cos(a) * b * s, z + h * 3))
    for i in range(n):
        for s in (0, 1):
            k = i * 3 + s
            fs.append((k, k + 1, k + 4, k + 3))
    me = bpy.data.meshes.new("yaprak")
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("yaprak", me)
    bpy.context.scene.collection.objects.link(o)
    return finish(o, mat, 60)


def terracotta(name, seed):
    r = np.random.default_rng(seed)
    a, f = value_noise(512, 6, r, 5), value_noise(512, 140, r, 2)
    col = np.array((0.52, 0.25, 0.145), np.float32) * (0.72 + 0.42 * a + 0.16 * (f - 0.5))[..., None] + np.clip(a - 0.62, 0, 1)[..., None] * 0.5
    return pbr(name, rough=0.9, spec=0.2, img=to_image(name, col.astype(np.float32), TEX), nrm=to_image(name + "_n", normal_from_height(f, 0.6), TEX, noncolor=True))


def soil(name, seed, base):
    r = np.random.default_rng(seed)
    a, f = value_noise(512, 30, r, 4), value_noise(512, 110, r, 3)
    col = np.array(base, np.float32) * (0.45 + 0.7 * a + 0.5 * (f - 0.3))[..., None]
    return pbr(name, rough=1.0, spec=0.05, img=to_image(name, np.clip(col, 0, 1).astype(np.float32), TEX), nrm=to_image(name + "_n", normal_from_height(a * 0.6 + f, 2.2), TEX, noncolor=True))


def pot(r0, r1, h, seed):
    return finish(lathe("saksi", [(0, 0), (r0, 0), (r1 * 0.94, h * 0.76), (r1 * 1.05, h * 0.78), (r1 * 1.07, h), (r1 * 0.97, h), (r1 * 0.93, h * 0.84), (0, h * 0.80)], 48, "Z"), terracotta("saksi%d" % seed, seed), 30, cube=5)


def earth(r, z, seed, mat, hump):
    c = lathe("toprak", [(0, z)] + [(r * k / 7, z) for k in range(1, 8)], 36, "Z")
    g = np.random.default_rng(seed)
    for v in c.data.vertices:
        q = math.hypot(v.co.x, v.co.y) / r
        v.co.z += hump * (1 - q * q) + g.uniform(-0.0022, 0.0022)
    return finish(c, mat, 70, cube=7)


def build_saksi():
    """18 cm terracotta pot of room 212. 'Taze' = freshly turned soil and crumbs (C3 13.1), 'Hap' = the pill left at the rim."""
    begin()
    P = [pot(0.058, 0.082, 0.155, 631), earth(0.078, 0.126, 632, soil("toprak", 632, (0.16, 0.115, 0.08)), 0.006)]
    lf, lf2, stm = pbr("yaprak", (0.13, 0.21, 0.075), rough=0.55, double=True), pbr("yaprak_sari", (0.34, 0.29, 0.10), rough=0.7, double=True), pbr("sap2", (0.16, 0.22, 0.09), rough=0.7)
    r = np.random.default_rng(633)
    for i, (x, y, tx, ty, h) in enumerate(((0, 0, 0.02, 0.01, 0.235), (0.016, 0.010, 0.085, 0.045, 0.165), (-0.014, 0.008, -0.080, 0.030, 0.150), (0.0, -0.014, -0.01, -0.070, 0.125))):
        pts = [(x + tx * (t ** 1.6), y + ty * (t ** 1.6), 0.128 + h * math.sin(t * 1.5)) for t in np.linspace(0, 1, 6)]
        P.append(finish(sweep("sap", pts, 0.0022, 6), stm))
        for k in range(6):
            q = pts[min(5, 1 + k * 5 // 6)]
            an = k * 2.4 + i * 0.9 + r.uniform(-0.3, 0.3)
            if q[2] < 0.33 and min(math.hypot(q[0] + math.cos(an) * d + 0.046, q[1] + math.sin(an) * d - 0.035 - e) for d in (0, 0.03, 0.06, 0.09) for e in (0.03, 0.0, -0.03, -0.06)) < 0.040:                # nothing hangs over the pill
                continue
            P.append(blade(*q, an, r.uniform(0.060, 0.092), r.uniform(0.013, 0.019), r.uniform(0.004, 0.018), r.uniform(0.030, 0.075), lf2 if (k + i) % 5 == 0 else lf, k))
    pet = pbr("tac", (0.46, 0.22, 0.20), rough=0.9, double=True)                 # wilting flower (C2 7.1)
    P.append(finish(sweep("boyun", [(0.02, 0.01, 0.362), (0.030, 0.000, 0.385), (0.048, -0.014, 0.380), (0.056, -0.020, 0.358)], 0.0019, 6), stm))
    for k in range(7):
        P.append(blade(0.056, -0.020, 0.358, k * 0.9, 0.026, 0.008, 0.0, 0.026, pet, k))
    fr = soil("taze", 634, (0.15, 0.10, 0.065))
    T = [earth(0.060, 0.1285, 635, fr, 0.011)]
    T[0].location.x = 0.008
    for i in range(34):
        a, q = r.uniform(0, 6.28), r.uniform(0.050, 0.135)
        z = 0.155 if 0.078 < q < 0.088 else (0.130 if q < 0.078 else 0.002)
        if 0.088 <= q < 0.098:
            continue
        c = box("kirinti", tuple(r.uniform(0.002, 0.005, 3)), (math.cos(a) * q, math.sin(a) * q, z), 0.001)
        T.append(finish(c, fr))
    pill = lathe("Hap", [(0, 0), (0.0040, 0.0002), (0.0046, 0.0009), (0.0046, 0.0024), (0.0040, 0.0031), (0, 0.0033)], 24, "Z")
    pill = finish(rot(pill, 62, "X"), pbr("hap", (0.93, 0.92, 0.89), rough=0.5))
    pill.location = (-0.046, 0.046, 0.1330)
    export([join(P, "Saksi"), join(T, "Taze"), pill], "saksi_ilac.glb")
    preview("saksi", (0, 0, 0.17), (0.15, -0.62, 0.42), 50, (620, 640))
    shot(os.path.join(PREV, "q_saksi_y.png"), (-0.03, 0.02, 0.132), (-0.03, -0.16, 0.36), 60, (640, 560))
    begin()
    export([finish(lathe("Hap", [(0, 0), (0.0040, 0.0002), (0.0046, 0.0009), (0.0046, 0.0024), (0.0040, 0.0031), (0, 0.0033)], 32, "Z"), pbr("hap", (0.93, 0.92, 0.89), rough=0.5))], "hap.glb")


def build_not():
    begin()
    export([sheet("Not", 0.148, 0.105, doc("not_nd.jpg"), seed=641, curl=0.0030)], "not_ndemirtas.glb")
    preview("not", (0, 0, 0), (0.03, -0.13, 0.20), 60, (680, 520))


def build_kaktus():
    begin()
    P = [pot(0.046, 0.066, 0.110, 651), earth(0.062, 0.090, 652, soil("kum", 652, (0.34, 0.28, 0.20)), 0.002)]
    g = pbr("kaktus", (0.085, 0.165, 0.075), rough=0.75, spec=0.25)
    sp = pbr("diken", (0.72, 0.64, 0.46), rough=0.7)
    def body(x, y, z, r, h, ribs, tilt, ttl):
        c = lathe("govde", [(0, 0)] + [(r * math.sin(math.pi * min(1, 0.16 + 0.84 * t) ** 0.72) ** 0.55 if t < 1 else 0, h * t) for t in np.linspace(0, 1, 18)], ribs * 6, "Z")
        for v in c.data.vertices:
            k = 1 - 0.13 * (0.5 - 0.5 * math.cos(ribs * math.atan2(v.co.y, v.co.x)))
            v.co.x *= k; v.co.y *= k
        L = [finish(c, g, 50)]
        for i in range(ribs):
            a = 2 * math.pi * i / ribs
            for t in np.linspace(0.10, 0.96, max(5, int(h / 0.018))):
                q = r * math.sin(math.pi * min(1, 0.16 + 0.84 * t) ** 0.72) ** 0.55
                for da, dz in ((-0.5, 0.004), (0.5, 0.004), (0.0, -0.005), (0.0, 0.010)):
                    L.append(finish(sweep("d", [(math.cos(a) * q * 0.99, math.sin(a) * q * 0.99, h * t), (math.cos(a + da * 0.25) * (q + 0.009), math.sin(a + da * 0.25) * (q + 0.009), h * t + dz)], 0.00035, 3), sp))
        o = join(L, "k")
        return at(rot(o, tilt, "Y"), x, y, z)
    P += [body(0, 0, 0.088, 0.036, 0.205, 11, 2, 1), body(0.034, 0.012, 0.088, 0.019, 0.085, 9, 14, 2)]
    export([join(P, "Kaktus")], "kaktus.glb")
    preview("kaktus", (0, 0, 0.15), (0.12, -0.52, 0.30), 50, (520, 640))


def build_foto():
    """Framed picture in Nuray's room (C4 16.4: young Nuray smiling with two patients). The picture is a render of the game's own models."""
    begin()
    w = wood("foto_ahsap", (0.20, 0.115, 0.060), 661, 512, 30)
    W, H, b = 0.36, 0.28, 0.022
    P = [finish(box("arka", (W - 0.01, 0.006, H - 0.01), (0, -0.003, 0)), pbr("karton", (0.25, 0.2, 0.15), rough=1.0)), finish(box("pas", (W - 0.03, 0.002, H - 0.03), (0, -0.008, 0)), pbr("paspartu", (0.82, 0.79, 0.70), rough=0.95))]
    for s in (-1, 1):
        P.append(finish(box("c", (W, 0.020, b), (0, -0.010, s * (H - b) / 2), 0.004), w, cube=4))
        P.append(finish(box("c", (b, 0.020, H - 2 * b), (s * (W - b) / 2, -0.010, 0), 0.004), w, cube=4))
    P.append(at(rot(sheet("Foto", 0.270, 0.190, doc("foto_genc.png"), seed=662, curl=0.0, nx=1, ny=1), 90, "X"), 0, -0.0095, 0))
    gl = finish(box("Cam", (W - 2 * b, 0.0012, H - 2 * b), (0, -0.014, 0)), glass("foto_cam", 0.05, (0.9, 0.95, 0.95)))
    export([join(P, "Cerceve"), gl], "foto_genc_nuray.glb")
    preview("foto", (0, 0, 0), (-0.12, -0.62, 0.05), 55, (760, 600))


def build_kasik():
    begin()
    m = pbr("kasik", (0.62, 0.62, 0.61), rough=0.32, spec=0.8, metal=0.25)
    vs, fs, n, k = [], [], 24, 6
    for i in range(k + 1):
        q = i / k
        for j in range(n):
            a = 2 * math.pi * j / n
            vs.append((math.cos(a) * 0.0185 * q, 0.072 + math.sin(a) * 0.027 * q, 0.0085 * q * q - 0.0010))
    for i in range(k):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    me = bpy.data.meshes.new("cukur")
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("cukur", me)
    bpy.context.scene.collection.objects.link(o)
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.0011
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="s")
    P = [finish(o, m, 50, cube=20), finish(sweep("sap", [(0, 0.046, 0.0070), (0, 0.030, 0.0105), (0, -0.030, 0.0085), (0, -0.090, 0.0060)], 0.0034, 10, flat=0.40), m, 50, cube=20)]
    yem = lathe("Corba", [(0, 0.0046), (0.008, 0.0044), (0.0145, 0.0038)], 24, "Z")
    yem.location = (0, 0.072, 0.0012); yem.scale = (1, 1.45, 1)
    export([join(P, "Kasik"), finish(yem, pbr("corba", (0.50, 0.27, 0.10), rough=0.25, double=True))], "kasik.glb")
    preview("kasik", (0, 0, 0), (0.06, -0.16, 0.16), 50, (560, 460))


ALL4 = {"klasor_duz": build_klasor_duz, "temizlik": build_dolap, "saksi": build_saksi, "not": build_not, "kaktus": build_kaktus, "foto": build_foto, "kasik": build_kasik}
for n in (_c[2].split(",") if len(_c) > 2 else ALL4):
    if n in ALL4:
        ALL4[n]()