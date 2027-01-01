"""Sixth batch of props as GLB, built after the photos in Objeler (OBJ_BILEKLIK, OBJ_ARABA_SESSIZ_SERVIS, OBJ_COP_SEPETI_BOS).
All geometry and textures are original; the photos were only looked at.

blender -b --python tools/3d/build_props5.py -- <out_dir> <preview_dir> [names]
Axes and pivots as in build_props3.py (front = -Y, floor = 0).
"""
import sys

_c = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_c[0], _c[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props3 import *


def mesh(name, vs, fs, mat, ang=40, cube=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return finish(o, mat, ang, cube=cube) if cube else finish(o, mat, ang)


def rrect(w, d, r, n=6):
    """Rounded rectangle outline, counter-clockwise."""
    P = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            P.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return P


def loft(name, rows, mat, cap=True, **kw):
    """rows: [(w, d, r, z)]"""
    vs, fs = [], []
    for w, d, r, z in rows:
        vs += [(x, y, z) for x, y in rrect(w, d, r)]
    m = len(vs) // len(rows)
    for i in range(len(rows) - 1):
        for k in range(m):
            j = (k + 1) % m
            fs.append((i * m + k, i * m + j, (i + 1) * m + j, (i + 1) * m + k))
    if cap:
        fs.append(tuple((len(rows) - 1) * m + k for k in range(m)))
    return mesh(name, vs, fs, mat, **kw)


def symbol(kind, size, z, mat, c=(0, 0)):
    """Group mark as a thin printed shape: ring, line or triangle."""
    if kind == "cizgi":
        return finish(box("isaret", (size, size * 0.14, 0.0002), (c[0], c[1], z)), mat)
    if kind == "halka":
        out = [(math.cos(2 * math.pi * k / 40), math.sin(2 * math.pi * k / 40)) for k in range(40)]
        ri, ro = size * 0.36, size * 0.50
    else:
        out = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (90, 210, 330)]
        ri, ro = size * 0.36, size * 0.62
    n = len(out)
    vs = [(c[0] + x * r, c[1] + y * r, z) for r in (ri, ro) for x, y in out]
    return mesh("isaret", vs, [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], mat)


def build_bileklik(kind):
    """Plastic wristband turned over: the small group sticker on the inside of the band faces up."""
    begin()
    pl = pbr("bant", (0.42, 0.43, 0.43), rough=0.38, spec=0.5, double=True)
    L, R, n = 0.150, 0.046, 40
    up = lambda x: R - math.sqrt(max(R * R - min(abs(x), R * 0.93) ** 2, 0)) if abs(x) < R * 0.93 else R
    vs, fs = [], []
    for i in range(n + 1):                                     # closed shape of a worn band, lying open like a shallow C
        t = i / n
        a = math.radians(-118 + 236 * t)
        w = 0.0115 if t < 0.66 else 0.0115 - 0.0045 * min(1, (t - 0.66) / 0.06)
        x, z = math.sin(a) * R * 1.05, R * 0.80 * (1 - math.cos(a))
        for s in (-1, 1):
            vs.append((x, s * w, z))
    for i in range(n):
        k = i * 2
        fs.append((k, k + 2, k + 3, k + 1))
    b = mesh("Bant", vs, fs, pl, 60)
    so = b.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.0006
    bpy.context.view_layer.objects.active = b
    bpy.ops.object.modifier_apply(modifier="s")
    P = [b]
    hol = pbr("delik", (0.10, 0.10, 0.11), rough=0.9, double=True)
    for i, t in enumerate((0.72, 0.78, 0.84, 0.90, 0.96)):     # row of holes in the narrow end
        a = math.radians(-118 + 236 * t)
        x, z = math.sin(a) * R * 1.05, R * 0.80 * (1 - math.cos(a))
        o = lathe("d", [(0, 0.0009), (0.0017, 0.0009)], 14, "Z")
        o.rotation_euler = (0, -a, 0)
        o.location = (x, 0, z)
        P.append(finish(o, hol))
    a = math.radians(-112)
    sn = lathe("citcit", [(0, 0.0032), (0.0030, 0.0032), (0.0034, 0.0022), (0.0052, 0.0020), (0.0056, 0.0006), (0.0056, 0)], 24, "Z")
    sn.rotation_euler = (0, -a, 0)
    sn.location = (math.sin(a) * R * 1.05, 0, R * 0.80 * (1 - math.cos(a)))
    P.append(finish(sn, pbr("citcit", (0.80, 0.81, 0.80), rough=0.35)))
    st = finish(box("yapiskan", (0.0185, 0.0165, 0.0003), (0, 0, 0.0013), 0.0001), pbr("yapiskan", (0.74, 0.70, 0.52), rough=0.8))
    P += [st, symbol(kind, 0.0105, 0.0017, pbr("murekkep", (0.02, 0.02, 0.025), rough=0.9, double=True))]
    export([join(P, "Bileklik")], "bileklik_%s.glb" % kind)
    preview("bileklik_" + kind, (0, 0, 0.012), (0.02, -0.11, 0.15), 55, (640, 480))


def build_araba():
    """High-backed wheeled chair (C1 3.4, photo): steel tube frame, blue upholstery, four castors, foot plates."""
    begin()
    st = mat3("ar_boru", brushed_metal("ar_boru", (0.55, 0.56, 0.57), 701, dirt=0.18, size=512))
    le = pbr("ar_deri", (0.075, 0.135, 0.205), rough=0.42, spec=0.45)
    bk = pbr("ar_siyah", (0.022, 0.022, 0.024), rough=0.6)
    ru = pbr("ar_lastik", (0.05, 0.05, 0.052), rough=0.85)
    P = []
    P.append(loft("minder", [(0.44, 0.42, 0.05, 0.385), (0.49, 0.47, 0.06, 0.395), (0.50, 0.48, 0.06, 0.440), (0.485, 0.465, 0.06, 0.462), (0.44, 0.42, 0.06, 0.470)], le, ang=60))
    P.append(finish(box("alt", (0.46, 0.44, 0.012), (0, 0, 0.384)), bk))
    def back(z0, z1, th, w):                                   # cushions of the back, leaning 11 degrees
        o = loft("sirt", [(w - 0.06, z1 - z0 - 0.06, 0.05, 0.0), (w, z1 - z0, 0.06, 0.012), (w, z1 - z0, 0.06, th - 0.022), (w - 0.02, z1 - z0 - 0.02, 0.06, th - 0.006), (w - 0.08, z1 - z0 - 0.08, 0.06, th)], le, ang=60)
        o.rotation_euler = (math.radians(90 - 11), 0, 0)
        zc = (z0 + z1) / 2
        o.location = (0, 0.285 + (zc - 0.47) * math.tan(math.radians(11)), zc)
        return o
    P += [back(0.45, 0.93, 0.085, 0.49), back(0.94, 1.22, 0.100, 0.46)]
    lean = lambda z: 0.300 + (z - 0.47) * math.tan(math.radians(11))
    for s in (-1, 1):
        x = s * 0.265
        P.append(finish(sweep("arka", [(x, 0.27, 0.13), (x, 0.285, 0.40), (x, lean(0.8), 0.8), (x, lean(1.06), 1.06), (x, lean(1.06) + 0.09, 1.09)], 0.0125, 12), st, 50, cube=6))
        P.append(finish(sweep("on", [(x, -0.25, 0.13), (x, -0.25, 0.60), (x, -0.235, 0.645), (x, -0.18, 0.66), (x, lean(0.66), 0.66)], 0.0125, 12), st, 50, cube=6))
        P.append(finish(sweep("yan", [(x, -0.25, 0.20), (x, 0.275, 0.20)], 0.0110, 12), st, 50, cube=6))
        P.append(finish(sweep("yan2", [(x, -0.25, 0.375), (x, 0.285, 0.375)], 0.0110, 12), st, 50, cube=6))
        P.append(finish(box("kolcak", (0.055, 0.34, 0.030), (x, -0.02, 0.688), 0.012, 3), bk, 60))
        P.append(finish(sweep("tutamak", [(x, lean(1.06) + 0.04, 1.073), (x, lean(1.06) + 0.13, 1.103)], 0.0175, 12), bk, 60))
        for y in (-0.25, 0.27):                                # castors
            P.append(finish(box("catal", (0.050, 0.030, 0.012), (x, y, 0.135), 0.003), st))
            for k in (-1, 1):
                P.append(finish(box("catal", (0.005, 0.030, 0.085), (x + k * 0.021, y + 0.012, 0.095), 0.002), st))
            w = lathe("teker", [(0, -0.013), (0.040, -0.013), (0.056, -0.014), (0.060, -0.008), (0.060, 0.008), (0.056, 0.014), (0.040, 0.013), (0, 0.013)], 28, "Z")
            w.rotation_euler = (0, math.radians(90), 0)
            w.location = (x, y + 0.016, 0.060)
            P.append(finish(w, ru, 50))
            g = lathe("gobek", [(0, -0.0145), (0.026, -0.0145), (0.026, 0.0145), (0, 0.0145)], 20, "Z")
            g.rotation_euler = (0, math.radians(90), 0)
            g.location = (x, y + 0.016, 0.060)
            P.append(finish(g, st))
        P.append(finish(sweep("ayak", [(s * 0.17, -0.235, 0.375), (s * 0.17, -0.30, 0.36), (s * 0.17, -0.385, 0.16), (s * 0.17, -0.42, 0.115)], 0.0110, 12), st, 50, cube=6))
        P.append(finish(at(rot(box("basamak", (0.165, 0.130, 0.010), (0, 0, 0), 0.004), 8, "X"), s * 0.115, -0.46, 0.112), st, cube=6))
    for y, z in ((-0.25, 0.375), (0.285, 0.375), (0.27, 0.20)):
        P.append(finish(sweep("capraz", [(-0.265, y, z), (0.265, y, z)], 0.0110, 12), st, 50, cube=6))
    P.append(finish(sweep("itme", [(-0.265, lean(0.98), 0.98), (0.265, lean(0.98), 0.98)], 0.0110, 12), st, 50, cube=6))
    export([join(P, "Araba")], "araba_servis.glb")
    preview("araba", (0, 0, 0.60), (1.35, -2.5, 1.25), 50, (620, 760))


def build_sepet():
    """Grey plastic waste bin with a thin liner (photo). 'Etiket' = the old sticker at the bottom (C1 2.3)."""
    begin()
    gr = mat3("cs_plastik", aged_plastic("cs_plastik", (0.40, 0.41, 0.41), 711))
    w, d, h = 0.29, 0.38, 0.40
    P = [loft("dis", [(w * 0.74, d * 0.78, 0.045, 0.0), (w * 0.76, d * 0.80, 0.05, 0.004), (w * 0.97, d * 0.97, 0.06, h - 0.012), (w + 0.012, d + 0.012, 0.066, h - 0.010), (w + 0.014, d + 0.014, 0.067, h - 0.002), (w, d, 0.06, h), (w - 0.006, d - 0.006, 0.058, h - 0.004), (w * 0.74, d * 0.78, 0.045, 0.008)], gr, ang=50)]
    li = pbr("cs_poset", (0.80, 0.82, 0.83), rough=0.25, spec=0.5, double=True)
    li.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    li.surface_render_method = "BLENDED"
    r = np.random.default_rng(712)
    vs, fs, rows = [], [], []
    for z, k in ((h - 0.085, 1.055), (h - 0.030, 1.060), (h + 0.004, 1.045), (h + 0.002, 0.965), (h * 0.66, 0.90), (h * 0.33, 0.82), (0.016, 0.72)):
        o = rrect(w * k, d * k, 0.055)
        m = len(o)
        vs += [(x * (1 + r.normal(0, 0.010)), y * (1 + r.normal(0, 0.010)), z + (r.normal(0, 0.004) if z < h - 0.05 else 0)) for x, y in o]
        rows.append(z)
    for i in range(len(rows) - 1):
        for k in range(m):
            j = (k + 1) % m
            fs.append((i * m + k, i * m + j, (i + 1) * m + j, (i + 1) * m + k))
    po = mesh("Poset", vs, fs, li, 60)
    e = join([finish(at(rot(box("et", (0.050, 0.046, 0.0006)), 14, "Z"), 0.02, -0.03, 0.0205), pbr("cs_et", (0.85, 0.80, 0.52), rough=0.85)),
              at(rot(symbol("ucgen", 0.026, 0.0012, pbr("cs_mur", (0.03, 0.03, 0.03), rough=0.9, double=True)), 14, "Z"), 0.02, -0.03, 0.0205)], "Etiket")
    export([join(P, "Sepet"), po, e], "cop_sepeti.glb")
    preview("sepet", (0, 0, 0.16), (0.16, -0.50, 0.86), 42, (560, 640))


def build_battaniye():
    """Blanket over the sleeping patient in the chair (C1 3.4); same axes and origin as araba_servis."""
    begin()
    prof = [(-0.045, 0.990), (-0.062, 0.93), (-0.085, 0.84), (-0.120, 0.755), (-0.190, 0.712), (-0.280, 0.700), (-0.345, 0.670), (-0.378, 0.590), (-0.390, 0.460), (-0.398, 0.330), (-0.410, 0.215)]
    r = np.random.default_rng(721)
    ph = r.uniform(0, 6.28, 6)
    nx, sub = 44, 4
    P = []
    for (a, b) in zip(prof, prof[1:]):
        P += [(a[0] + (b[0] - a[0]) * k / sub, a[1] + (b[1] - a[1]) * k / sub) for k in range(sub)]
    P.append(prof[-1])
    for _ in range(3):
        P = [P[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
    vs, fs = [], []
    for i, (y, z) in enumerate(P):
        t = i / (len(P) - 1)
        for j in range(nx + 1):
            u = -1 + 2 * j / nx
            s = 1 if u > 0 else -1
            x = u * 0.34
            hw = 0.222
            over = max(0.0, abs(x) - hw)
            dz = dy = 0.0
            if over > 0:                                       # sides fall next to the body, inside the arm rests
                x = s * (hw + 0.018 * (1 - math.exp(-over * 30)))
                if t < 0.36:
                    dy, dz = over * 0.9, -over * 0.25
                elif t < 0.66:
                    dz = -over * 0.95
                else:
                    dy = over * 0.9
            f = 0.006 * math.sin(u * 11 + ph[0] + t * 5) + 0.004 * math.sin(u * 23 + ph[1] - t * 9) + 0.004 * math.sin(t * 38 + ph[2] + u * 3)
            n = (-0.85, 0.5) if t < 0.36 else ((0, 1) if t < 0.62 else (-1, 0.1))
            vs.append((x, y + dy + n[0] * f, z + dz + n[1] * f))
    m = nx + 1
    for i in range(len(P) - 1):
        for j in range(nx):
            fs.append((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j))
    o = mesh("Battaniye", vs, fs, pbr("battaniye", (0.47, 0.58, 0.66), rough=0.95, double=True), 180)
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.007
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="s")
    export([o], "battaniye.glb")
    preview("battaniye", (0, -0.2, 0.65), (1.1, -2.0, 1.25), 50, (560, 640))


def build_telefon():
    """Alp's phone in a dark soft case (photo), lying screen up; 'Ekran' is its own node so the game can light it."""
    begin()
    ks = pbr("kilif", (0.022, 0.027, 0.034), rough=0.62, spec=0.35)
    W, H, T = 0.078, 0.158, 0.0115
    P = [loft("kilif", [(W - 0.006, H - 0.006, 0.010, 0.0), (W - 0.001, H - 0.001, 0.0125, 0.0018), (W, H, 0.013, 0.0045), (W, H, 0.013, T - 0.002), (W - 0.0012, H - 0.0012, 0.0125, T), (W - 0.0045, H - 0.0045, 0.011, T), (W - 0.005, H - 0.005, 0.011, T - 0.0008)], ks, ang=50),
         loft("alt", [(W - 0.006, H - 0.006, 0.010, 0.0), (W - 0.0061, H - 0.0061, 0.010, 0.0001)], ks)]
    lens, rim = pbr("mercek", (0.004, 0.005, 0.008), rough=0.06, spec=0.9), pbr("halka", (0.06, 0.065, 0.07), rough=0.3, metal=0.8)
    P.append(loft("kamera", [(0.034, 0.036, 0.009, 0.0002), (0.034, 0.036, 0.009, -0.0016), (0.031, 0.033, 0.008, -0.0020)], ks, ang=50))
    P[-1].location = (0.0165, 0.054, 0)
    for x, y in ((0.0095, 0.0615), (0.0095, 0.0465), (0.0235, 0.0540)):
        for a, b, m in ((0.0062, -0.0030, rim), (0.0050, -0.0032, lens)):
            o = lathe("m", [(0, b), (a, b), (a, 0)], 24, "Z")
            o.location = (x, y, 0)
            P.append(finish(o, m))
    for y, h in ((0.028, 0.010), (0.010, 0.010)):
        P.append(finish(box("tus", (0.0012, h, 0.003), (-W / 2 - 0.0002, y, T * 0.5), 0.0004), ks))
    P.append(finish(box("usb", (0.0085, 0.0008, 0.0028), (0, -H / 2 + 0.0001, T * 0.45), 0.0003), pbr("usb", (0.002, 0.002, 0.002), rough=0.9)))
    sc = loft("Ekran", [(W - 0.0055, H - 0.0055, 0.0105, T - 0.0009), (W - 0.0056, H - 0.0056, 0.0105, T - 0.0006)], pbr("ekran", (0.006, 0.007, 0.010), rough=0.07, spec=0.7))
    export([join(P, "Telefon"), sc], "alp_telefon.glb")
    preview("telefon", (0, 0, 0.005), (0.09, -0.17, 0.17), 55, (560, 480))


ALL5 = {"telefon": build_telefon, "battaniye": build_battaniye, "halka": lambda: build_bileklik("halka"), "cizgi": lambda: build_bileklik("cizgi"), "araba": build_araba, "sepet": build_sepet}
for n in (_c[2].split(",") if len(_c) > 2 else ALL5):
    if n in ALL5:
        ALL5[n]()