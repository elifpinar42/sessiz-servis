"""Third batch of props (chapters 14-20) as GLB. All geometry/textures are original; reference photos are only looked at.

blender -b --python tools/3d/build_props2.py -- <out_dir> <preview_dir> [names]
Needs <preview_dir>/_docs from make_documents.py (kartpostal_on/arka, onay_sol/sag, foto_arka).

Axes as in build_props.py: front looks to -Y, up is +Z. Pivots: ampoule = middle of its label, safe = floor centre
(door, dial and drawer are own nodes), bed / stretcher / monitor = floor centre (head to +Y => -Z in Godot),
papers / recorder / ledger = underside centre, lying flat with the top edge to +Y.
"""
import sys

_a = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_a[0], _a[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props import *
import random

DOCS = os.path.join(PREV, "_docs")
V = Vector


def doc(f):
    return bpy.data.images.load(os.path.join(DOCS, f))


def xf(o, m):
    o.data.transform(m)
    return o


def at(o, x=0.0, y=0.0, z=0.0):
    return xf(o, Matrix.Translation((x, y, z)))


def rot(o, deg, axis):
    return xf(o, Matrix.Rotation(math.radians(deg), 4, axis))


def glass(name, alpha=0.22, tint=(0.86, 0.94, 0.95)):
    m = pbr(name, tint, rough=0.04)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    m.surface_render_method = "BLENDED"
    return m


def cyl(name, r, z0, z1, x=0, y=0, seg=24, axis="Z"):
    return lathe(name, [(0, z0), (r, z0), (r, z1), (0, z1)], seg, axis, (x, y, 0) if axis == "Z" else (x, 0, y))


def preview(fn, target, cam, lens=60, res=(800, 620)):
    studio()
    shot(os.path.join(PREV, "q_%s.png" % fn), target, cam, lens, res)


# ---------------------------------------------------------------- OBJ_AMPUL_SAFAK (ref S2 + S3): waisted neck, blank upper bulb, matt blue band
def ampoule_parts(tag=""):
    b = -0.026
    out = lathe("Cam" + tag, [(0, b + 0.0008), (0.0055, b), (0.0083, b + 0.0006), (0.0090, b + 0.0022), (0.0090, b + 0.0400), (0.0085, b + 0.0430), (0.0062, b + 0.0462), (0.0040, b + 0.0478),
                              (0.0036, b + 0.0492), (0.0042, b + 0.0506), (0.0054, b + 0.0530), (0.0058, b + 0.0556), (0.0052, b + 0.0590), (0.0036, b + 0.0630), (0.0027, b + 0.0665), (0.0024, b + 0.0690), (0.0014, b + 0.0700), (0, b + 0.0701)], 28, "Z")
    finish(out, glass("ampul_cam", 0.13, (0.80, 0.88, 0.90)))
    liq = finish(lathe("Sivi" + tag, [(0, b + 0.0022), (0.0078, b + 0.0026), (0.0079, b + 0.0300), (0, b + 0.0300)], 24, "Z"), glass("ampul_sivi", 0.10, (0.70, 0.82, 0.86)))
    r = np.random.default_rng(5)
    n = value_noise(256, 90, r, 3)
    col = np.array((0.155, 0.385, 0.545), np.float32) * (0.84 + 0.30 * n)[..., None]
    lab = finish(lathe("Etiket" + tag, [(0.00905, b + 0.0155), (0.00925, b + 0.0156), (0.00925, b + 0.0324), (0.00905, b + 0.0325)], 28, "Z"), pbr("ampul_etiket", rough=0.92, spec=0.2, img=to_image("ampul_etiket", col, TEX)), cube=40)
    ring = finish(lathe("Cizgi" + tag, [(0.0041, b + 0.0477), (0.0044, b + 0.0481), (0.0041, b + 0.0485)], 20, "Z"), pbr("ampul_cizgi", (0.75, 0.80, 0.80), rough=0.4))
    return [out, liq, lab, ring]


def bend_text(s, size, r, z, name, ink):
    """Printed words wrapped around the label."""
    t = text_mesh(name, s, size, (0, 0, 0), extrude=0.00002)
    for v in t.data.vertices:
        a = v.co.x / r
        v.co = V((math.sin(a) * (r + 0.00006), -math.cos(a) * (r + 0.00006), v.co.z + z))
    set_mat(t, ink)
    return t


def build_ampul():
    begin()
    p = ampoule_parts()
    ink = pbr("ampul_yazi", (0.92, 0.94, 0.95), rough=0.9)
    p[2] = join([p[2], bend_text("ŞAFAK", 0.0062, 0.00927, 0.0005, "y1", ink), bend_text("içilir", 0.0036, 0.00927, -0.0055, "y2", ink)], "Etiket")
    export(p, "ampul_safak.glb")
    preview("ampul", (0, 0, 0.008), (0.05, -0.20, 0.05), 85, (520, 760))


# ---------------------------------------------------------------- OBJ_KASA_6HANE (ref S2): plain grey box, recessed door, T handle left, dial right, small drawer with a triangular hole below
def tri_prism(name, r, y0, y1, c):
    bm = bmesh.new()
    P = [(c[0] + math.cos(math.radians(a)) * r, c[1] + math.sin(math.radians(a)) * r) for a in (90, 210, 330)]
    A = [bm.verts.new((x, y0, z)) for x, z in P]
    B = [bm.verts.new((x, y1, z)) for x, z in P]
    bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((A[j], A[i], B[i], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def build_kasa():
    begin()
    S = 0.40
    paint = mat3("kasa_boya", aged_plastic("kasa_boya", (0.335, 0.345, 0.350), 61, 1024))
    steel = mat3("kasa_celik", brushed_metal("kasa_celik", (0.62, 0.61, 0.59), 62, dirt=0.4))
    dark = pbr("kasa_ic", (0.035, 0.036, 0.040), rough=0.8)
    black = pbr("kasa_siyah", (0.018, 0.018, 0.019), rough=0.35)
    white = pbr("kasa_rakam", (0.82, 0.82, 0.80), rough=0.6)
    body = box("Kasa", (S, S, S), (0, 0, S / 2), 0.006, 3)
    boolean(body, box("c1", (0.342, 0.34, 0.232), (0, -0.06, 0.245)))        # main room
    boolean(body, box("c2", (0.342, 0.34, 0.076), (0, -0.06, 0.066)))        # drawer room
    boolean(body, box("c3", (0.356, 0.012, 0.352), (0, -S / 2, 0.204)))      # recess of the front
    finish(body, paint, 30, cube=2.2)
    lin = finish(join([box("i1", (0.340, 0.003, 0.230), (0, 0.108, 0.245)), box("i2", (0.340, 0.290, 0.003), (0, -0.038, 0.131))], "Kasa_Ic"), dark)
    f = -S / 2 + 0.006
    door = box("Kapi", (0.338, 0.030, 0.228), (0, f + 0.015, 0.245), 0.003)
    finish(door, paint, 30, cube=2.2)
    door_in = finish(box("Kapi_Ic", (0.300, 0.014, 0.195), (0, f + 0.036, 0.245), 0.002), dark)
    hx, hz = -0.085, 0.262                                                     # T handle
    h = [cyl("h1", 0.0150, -f, -f + 0.004, hx, hz, 28, "Y"), cyl("h2", 0.0075, -f, -f + 0.030, hx, hz, 20, "Y")]
    h.append(box("h3", (0.050, 0.010, 0.013), (hx, f - 0.030, hz), 0.004, 3))
    h.append(box("h4", (0.017, 0.009, 0.046), (hx, f - 0.030, hz - 0.022), 0.004, 3))
    handle = finish(join(h, "Kol"), steel, cube=12)
    door = join([door, door_in], "Kapi")
    set_origin(door, (0.169, f + 0.015, 0.245))                                # hinge on the right, away from the handle
    dx, dz = 0.068, 0.272                                                      # dial: fixed bezel + turning knob with 0..9 x 6 marks
    bez = finish(lathe("Kadran_Cerceve", [(0, 0), (0.046, 0), (0.046, 0.004), (0.043, 0.008), (0.039, 0.0085), (0.0385, 0.005), (0, 0.005)], 48, "Y"), steel, cube=12)
    set_origin(bez, (0, 0, 0)); bez.location = (dx, f, dz)
    knob = [finish(lathe("k", [(0, 0), (0.0375, 0), (0.0365, 0.010), (0.024, 0.0125), (0.0225, 0.014), (0.0215, 0.032), (0.0195, 0.034), (0, 0.034)], 60, "Y"), black)]
    for k in range(60):
        a = 2 * math.pi * k / 60
        L = 0.0055 if k % 10 == 0 else 0.0032 if k % 5 == 0 else 0.0020
        t = box("t", (0.0006, 0.0004, L), (0, 0, 0))
        knob.append(at(rot(t, math.degrees(a), "Y"), math.sin(a) * (0.0362 - L / 2), -0.0106, math.cos(a) * (0.0362 - L / 2)))
        set_mat(t, white)
    for k in range(10):
        a = 2 * math.pi * k / 10
        t = text_mesh("n", str(k), 0.0056, (math.sin(a) * 0.0278, -0.0122, math.cos(a) * 0.0278), extrude=0.0001)
        set_mat(t, white)
        knob.append(t)
    for k in range(18):
        a = 2 * math.pi * k / 18
        t = box("r", (0.0022, 0.016, 0.0016), (0, -0.024, 0.0218))
        rot(t, math.degrees(a), "Y")
        set_mat(t, black)
        knob.append(t)
    knob = join(knob, "Kadran")
    knob.location = (dx, f - 0.004, dz)
    dr = box("Cekmece", (0.338, 0.024, 0.072), (0, f + 0.012, 0.066), 0.0025)
    boolean(dr, lathe("tk", [(0, -0.1), (0.013, -0.1), (0.013, 0.3), (0, 0.3)], 32, "Y", (0.022, 0, 0.082)))
    boolean(dr, box("tut", (0.066, 0.014, 0.012), (0.0, f, 0.050), 0.002))
    finish(dr, paint, 30, cube=2.2)
    tray = [box("a", (0.300, 0.230, 0.003), (0, f + 0.135, 0.036)), box("b", (0.003, 0.230, 0.045), (-0.150, f + 0.135, 0.058)), box("c", (0.003, 0.230, 0.045), (0.150, f + 0.135, 0.058)), box("d", (0.300, 0.003, 0.045), (0, f + 0.249, 0.058))]
    tray = finish(join(tray, "tepsi"), pbr("kasa_cekmece", (0.16, 0.165, 0.17), rough=0.6, metal=0.4))
    bz = lathe("tb", [(0, -0.004), (0.0155, -0.004), (0.0155, 0.0018), (0.0140, 0.0026), (0, 0.0026)], 32, "Y", (0.022, f, 0.082))
    boolean(bz, tri_prism("tk2", 0.0085, -0.4, 0.1, (0.022, 0.0805)))                # the triangular key hole
    bz = finish(bz, steel, cube=12)
    hol = finish(box("dl", (0.03, 0.002, 0.03), (0.022, f + 0.020, 0.082)), black)
    dr = join([dr, tray, bz, hol], "Cekmece")
    for o, p in ((handle, door), (bez, door), (knob, door)):
        o.parent = p
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.location = o.location - p.location
    parts = [body, lin, door, handle, bez, knob, dr]
    export(parts, "kasa_6hane.glb")
    preview("kasa", (0, 0, 0.19), (-0.55, -1.15, 0.52), 60)
    door.rotation_euler = (0, 0, math.radians(100))
    dr.location.y -= 0.17
    shot(os.path.join(PREV, "q_kasa_acik.png"), (0, -0.1, 0.17), (-0.35, -1.15, 0.72), 55, (800, 620))


# ---------------------------------------------------------------- OBJ_ONAY_DEFTERI (no reference photo): A4 leather ledger, open at the signed page
def build_defter():
    begin()
    r = np.random.default_rng(71)
    big, fine = value_noise(512, 6, r, 5), value_noise(512, 110, r, 3)
    col = np.array((0.150, 0.060, 0.042), np.float32) * (0.75 + 0.45 * big + 0.25 * (fine - 0.5))[..., None]
    lea = pbr("deri", rough=0.62, spec=0.35, img=to_image("deri", col, TEX), nrm=to_image("deri_n", normal_from_height(fine * 0.9 + big, 1.0), TEX, noncolor=True))
    edge = pbr("kagit_kenar", (0.74, 0.68, 0.55), rough=0.95)
    W, H, T = 0.215, 0.304, 0.011
    parts = []
    for s in (-1, 1):
        c = finish(box("k", (W, H, 0.0035), (s * (W / 2 + 0.008), 0, 0.00175), 0.0012), lea, cube=5)
        b = finish(box("b", (W - 0.008, H - 0.010, T), (s * (W / 2 + 0.003), 0, 0.0035 + T / 2), 0.0015), edge)
        pg = sheet("p", W - 0.006, H - 0.010, doc("onay_sol.jpg" if s < 0 else "onay_sag.jpg"), seed=72 + s, curl=0.0)
        for v in pg.data.vertices:                                            # pages dip into the spine
            u = (v.co.x * s + (W - 0.006) / 2) / (W - 0.006)
            v.co.z = 0.0042 + T + 0.0050 * math.sin(math.pi * min(1, u * 1.25)) * (1 - u) - 0.006 * max(0, 1 - u / 0.10) ** 2
        at(pg, s * (W / 2 + 0.002))
        parts += [c, b, pg]
    parts.append(finish(box("sirt", (0.022, H, 0.0035), (0, 0, 0.00175), 0.0012), lea, cube=5))
    parts.append(finish(box("serit", (0.006, 0.24, 0.0006), (0.006, -0.055, 0.0165)), pbr("serit", (0.30, 0.03, 0.03), rough=0.8)))
    export([join(parts, "Defter")], "onay_defteri.glb")
    preview("defter", (0, 0, 0), (0.0, -0.42, 0.62), 55, (900, 700))


# ---------------------------------------------------------------- OBJ_YATAK_K2 (no reference photo): 200 x 90 cm adjustable bed, white linen. Mattress top 0.56 m (patients lie there)
def linen(name, seed, base=(0.86, 0.87, 0.87)):
    r = np.random.default_rng(seed)
    a, b = value_noise(1024, 5, r, 5), value_noise(1024, 300, r, 2)
    st = value_noise(1024, 14, r, 4)
    col = np.array(base, np.float32) * (0.93 + 0.09 * a + 0.03 * (b - 0.5))[..., None]
    return pbr(name, rough=0.93, spec=0.15, img=to_image(name, col, TEX), nrm=to_image(name + "_n", normal_from_height(st * 7.0 + b * 0.35, 1.0), TEX, noncolor=True))


def soft(o, k, freq, seed, zmin=-9.0):
    """Small cloth waves on the upper faces."""
    r = np.random.default_rng(seed)
    p = r.uniform(0, 6.28, 4)
    for v in o.data.vertices:
        if v.co.z > zmin:
            v.co.z += k * (math.sin(v.co.x * freq + p[0]) * math.sin(v.co.y * freq * 0.6 + p[1]) + 0.6 * math.sin(v.co.y * freq * 1.3 + v.co.x * 5 + p[2]))


def grid_box(name, size, loc, nx, ny, bevel):
    o = box(name, size, loc, bevel, 3)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for ax, n, half in ((0, nx, size[0] / 2), (1, ny, size[1] / 2)):
        for i in range(1, n):
            c = [loc[0], loc[1], loc[2]]
            c[ax] += -half + 2 * half * i / n
            no = [0, 0, 0]
            no[ax] = 1
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=c, plane_no=no)
    bm.to_mesh(o.data)
    bm.free()
    return o


def castor(x, y, r, mats, name="t"):
    steel, rub, grey = mats
    w = [rot(cyl("w", r, -0.012, 0.012, 0, 0, 24, "Z"), 90, "Y"), rot(cyl("w2", r * 0.55, -0.014, 0.014, 0, 0, 20, "Z"), 90, "Y")]
    at(w[0], x, y, r); at(w[1], x, y, r)
    finish(w[0], rub); finish(w[1], grey)
    f = [finish(box("f", (0.004, r * 1.1, r * 1.5), (x + s * 0.018, y + 0.006, r * 1.45), 0.0015), steel) for s in (-1, 1)]
    f.append(finish(box("f2", (0.040, r * 1.1, 0.006), (x, y + 0.006, r * 2.2), 0.002), steel))
    f.append(finish(cyl("f3", 0.010, r * 2.2, r * 2.2 + 0.03, x, y + 0.006), steel))
    return w + f


def build_yatak():
    begin()
    r = np.random.default_rng(3)
    white = mat3("yatak_boya", painted_metal("yatak_boya", (0.78, 0.79, 0.79), 0.05, 81, 512))
    steel = mat3("yatak_celik", brushed_metal("yatak_celik", (0.70, 0.71, 0.72), 82, dirt=0.2, size=256))
    plastic = mat3("yatak_plastik", aged_plastic("yatak_plastik", (0.80, 0.81, 0.80), 83))
    blue = pbr("yatak_mavi", (0.16, 0.30, 0.42), rough=0.5)
    rub = pbr("yatak_lastik", (0.06, 0.06, 0.065), rough=0.8)
    sheet_m, pil_m = linen("carsaf", 84), linen("yastik", 85, (0.90, 0.90, 0.89))
    L, W = 2.00, 0.90
    P = []
    for s in (-1, 1):                                                         # under frame, lift arms, side rails of the frame
        P.append(finish(box("a", (0.045, L - 0.10, 0.050), (s * 0.34, 0, 0.345), 0.004), white, cube=2))
        P.append(finish(box("b", (0.045, 1.50, 0.040), (s * 0.30, 0, 0.165), 0.004), white, cube=2))
        for y in (-0.52, 0.42):
            arm = box("c", (0.030, 0.032, 0.26), (0, 0, 0), 0.003)
            at(rot(arm, 32, "X"), s * 0.32, y, 0.255)
            P.append(finish(arm, white, cube=2))
        for y in (-0.74, 0.74):
            P += castor(s * 0.36, y, 0.060, (steel, rub, plastic))
            P.append(finish(cyl("d", 0.017, 0.13, 0.35, s * 0.36, y + 0.006), steel, cube=6))
    for y in (-0.74, 0.0, 0.74):
        P.append(finish(box("e", (0.66, 0.045, 0.036), (0, y, 0.165 if y else 0.345), 0.004), white, cube=2))
    P.append(finish(box("motor", (0.12, 0.34, 0.09), (0.10, 0.15, 0.27), 0.012, 3), plastic, cube=3))
    for y0, y1 in ((-0.98, -0.42), (-0.40, 0.06), (0.08, 0.98)):               # three moving sections show that the bed is adjustable
        P.append(finish(box("dok", (W - 0.02, y1 - y0, 0.022), (0, (y0 + y1) / 2, 0.386), 0.004), white, cube=2))
    for y, z1, z0 in ((1.005, 0.98, 0.36), (-1.005, 0.72, 0.36)):               # head and foot board: plastic panel in a steel tube
        P.append(finish(box("pano", (W - 0.12, 0.022, z1 - z0 - 0.05), (0, y, (z0 + z1) / 2), 0.010, 3), plastic, cube=3))
        P.append(finish(box("serit", (W - 0.20, 0.026, 0.045), (0, y, z1 - 0.12), 0.006), blue))
        x, k = W / 2 - 0.02, 0.07
        pts = [(-x, y, z0)] + [(-x + k - math.cos(a) * k, y, z1 - k + math.sin(a) * k) for a in np.linspace(0, math.pi / 2, 7)] + [(x - k + math.sin(a) * k, y, z1 - k + math.cos(a) * k) for a in np.linspace(0, math.pi / 2, 7)] + [(x, y, z0)]
        P.append(finish(sweep("boru", pts, 0.0145, 12, up=(0, 1, 0)), steel, cube=5))
    for s in (-1, 1):                                                         # side rails, folded down beside the mattress
        x = s * (W / 2 + 0.022)
        for z in (0.335, 0.415, 0.495):
            P.append(finish(sweep("ray", [(x, 0.02, z), (x, 0.74, z)], 0.0085, 10), steel, cube=6))
        for y in (0.02, 0.38, 0.74):
            P.append(finish(box("dik", (0.014, 0.022, 0.20), (x, y, 0.415), 0.004), plastic))
    m = grid_box("silte", (W - 0.01, L - 0.04, 0.150), (0, 0, 0.475), 10, 22, 0.030)
    soft(m, 0.0016, 11, 4, 0.53)
    P.append(finish(m, sheet_m, 60, cube=1.1))
    sk = grid_box("carsaf_ust", (W + 0.012, 1.30, 0.110), (0, -0.33, 0.500), 12, 18, 0.028)          # tucked top sheet
    soft(sk, 0.0020, 15, 6, 0.53)
    P.append(finish(sk, sheet_m, 60, cube=0.9))
    fo = grid_box("kivrim", (W + 0.016, 0.16, 0.030), (0, 0.27, 0.550), 12, 4, 0.012)
    soft(fo, 0.0015, 13, 7)
    P.append(finish(fo, pil_m, 60, cube=1.4))
    pl = grid_box("Yastik", (0.62, 0.38, 0.10), (0, 0.74, 0.600), 16, 12, 0.020)
    for v in pl.data.vertices:
        u, w = v.co.x / 0.31, (v.co.y - 0.74) / 0.19
        k = (1 - min(1, abs(u)) ** 3.2) * (1 - min(1, abs(w)) ** 3.0)
        dent = 0.35 * math.exp(-((u / 0.38) ** 2 + (w / 0.55) ** 2))
        v.co.z = 0.560 + (v.co.z - 0.550) * max(0.10, k * (1 - dent) * 0.95) * (0.9 if v.co.z > 0.6 else 1)
    P.append(finish(pl, pil_m, 60, cube=1.6))
    export([join(P, "Yatak")], "yatak_k2.glb")
    preview("yatak", (0, 0, 0.45), (-2.3, -2.9, 1.7), 50, (900, 640))


# ---------------------------------------------------------------- OBJ_MONITOR_K2 (no reference photo): 30 cm class bedside monitor on a wheeled pole. Wave itself is drawn by the game.
def build_monitor():
    begin()
    shell = mat3("monitor_govde", aged_plastic("monitor_govde", (0.72, 0.735, 0.73), 91))
    dark = pbr("monitor_cerceve", (0.030, 0.034, 0.038), rough=0.45)
    scr = pbr("monitor_ekran", (0.004, 0.010, 0.009), rough=0.10)
    steel = mat3("monitor_celik", brushed_metal("monitor_celik", (0.68, 0.69, 0.70), 92, dirt=0.25, size=256))
    rub = pbr("monitor_lastik", (0.05, 0.05, 0.055), rough=0.8)
    grey = pbr("monitor_tus", (0.42, 0.45, 0.46), rough=0.6)
    grn = pbr("monitor_led", (0.05, 0.55, 0.16), rough=0.4)
    Z = 1.42
    P = [finish(box("g", (0.345, 0.085, 0.265), (0, 0.045, Z - 0.008), 0.016, 4), shell, cube=3), finish(box("g2", (0.25, 0.060, 0.19), (0, 0.110, Z - 0.008), 0.020, 3), shell, cube=3),
         finish(box("c", (0.322, 0.006, 0.212), (0, 0.0030, Z + 0.012), 0.004), dark), finish(box("Ekran", (0.300, 0.003, 0.190), (0, 0.0000, Z + 0.014), 0.001), scr)]
    for i in range(6):
        P.append(finish(box("tus", (0.021, 0.005, 0.009), (-0.125 + i * 0.030, 0.0015, Z - 0.117), 0.002), grey))
    P.append(finish(lathe("dugme", [(0, 0), (0.0125, 0), (0.0115, 0.011), (0, 0.011)], 24, "Y", (0.132, 0.003, Z - 0.116)), grey))
    P.append(finish(cyl("led", 0.0022, -0.004, 0.004, 0.085, Z - 0.117, 12, "Y"), grn))
    P.append(finish(sweep("sap", [(-0.07, 0.05, Z + 0.120), (-0.06, 0.05, Z + 0.152), (0.06, 0.05, Z + 0.152), (0.07, 0.05, Z + 0.120)], 0.0075, 10, up=(0, 1, 0)), shell))
    for i in range(3):                                                         # sockets and leads on the left side
        P.append(finish(rot(at(cyl("s", 0.008, 0, 0.007, 0, 0, 16), 0, 0, 0), -90, "Y"), dark))
        at(P[-1], -0.1725, 0.045, Z + 0.06 - i * 0.045)
    for i, c in enumerate(((0.16, 0.17, 0.18), (0.10, 0.22, 0.16))):
        z = Z + 0.06 - i * 0.045
        pts = [(-0.178, 0.045, z), (-0.215, 0.045, z - 0.03)] + [(-0.222 - 0.02 * math.sin(k * 0.9), 0.05 + 0.02 * i, z - 0.05 - k * 0.075) for k in range(1, 8)] + [(-0.33 - 0.05 * i, -0.02, 0.66)]
        P.append(finish(sweep("kablo", pts, 0.0028, 7), pbr("kablo%d" % i, c, rough=0.5)))
    P.append(finish(cyl("direk", 0.0155, 0.10, Z - 0.13, 0, 0.07), steel, cube=6))
    P.append(finish(cyl("bilezik", 0.024, 0.78, 0.83, 0, 0.07), dark))
    P.append(finish(box("raf", (0.10, 0.10, 0.012), (0, 0.07, Z - 0.140), 0.003), dark))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        x, y = math.cos(a) * 0.235, 0.07 + math.sin(a) * 0.235
        P.append(finish(sweep("ayak", [(0, 0.07, 0.115), (x * 0.5, 0.07 + (y - 0.07) * 0.5, 0.098), (x, y, 0.080)], [0.020, 0.016, 0.012], 10), steel, cube=6))
        P.append(finish(rot(cyl("teker", 0.032, -0.011, 0.011, 0, 0, 20), 90, "Y"), rub))
        at(P[-1], x, y, 0.032)
        P.append(finish(box("cat", (0.030, 0.030, 0.022), (x, y, 0.070), 0.004), dark))
    export([join(P, "Monitor")], "monitor_k2.glb")
    preview("monitor", (0, 0, 0.85), (-1.0, -2.6, 1.55), 55, (560, 860))
    shot(os.path.join(PREV, "q_monitor_y.png"), (0, 0, Z), (-0.25, -0.85, Z + 0.12), 60, (760, 620))


# ---------------------------------------------------------------- stretcher (no folder in the reference set): 190 x 58 cm, pad top 0.56 m, push bar at the foot end
def build_sedye():
    begin()
    steel = mat3("sedye_celik", brushed_metal("sedye_celik", (0.72, 0.73, 0.74), 101, dirt=0.25, size=256))
    rub = pbr("sedye_lastik", (0.05, 0.05, 0.055), rough=0.8)
    grey = mat3("sedye_gri", aged_plastic("sedye_gri", (0.36, 0.38, 0.40), 102, 256))
    r = np.random.default_rng(103)
    n, f = value_noise(512, 7, r, 5), value_noise(512, 120, r, 2)
    vin = pbr("sedye_vinil", rough=0.42, spec=0.45, img=to_image("vinil", np.array((0.66, 0.30, 0.075), np.float32) * (0.82 + 0.28 * n + 0.08 * (f - 0.5))[..., None], TEX), nrm=to_image("vinil_n", normal_from_height(n * 3 + f * 0.5, 0.8), TEX, noncolor=True))
    strap = pbr("sedye_kemer", (0.05, 0.055, 0.07), rough=0.85)
    P = []
    for s in (-1, 1):
        P.append(finish(sweep("kiris", [(s * 0.27, -0.95, 0.435), (s * 0.27, 0.95, 0.435)], 0.0165, 14), steel, cube=5))
        for a, b in (((-0.72, 0.16), (0.44, 0.42)), ((0.72, 0.16), (-0.44, 0.42))):                # X legs
            P.append(finish(sweep("bacak", [(s * (0.245 if a[0] < 0 else 0.215), a[0], a[1]), (s * (0.245 if a[0] < 0 else 0.215), b[0], b[1])], 0.0125, 12), steel, cube=5))
        for y in (-0.78, 0.78):
            P += castor(s * 0.235, y, 0.070, (steel, rub, grey))
        P.append(finish(sweep("alt", [(s * 0.235, -0.78, 0.185), (s * 0.235, 0.78, 0.185)], 0.0110, 12), steel, cube=5))
        pts = [(s * 0.298, -0.60, 0.44)] + [(s * 0.298, -0.60 + 0.05 * (1 - math.cos(a)), 0.655 + 0.05 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)] + [(s * 0.298, 0.55 + 0.05 * math.sin(a), 0.655 + 0.05 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 6)] + [(s * 0.298, 0.60, 0.44)]
        P.append(finish(sweep("korkuluk", pts, 0.0095, 10, up=(1, 0, 0)), steel, cube=6))
        for y in (-0.30, 0.0, 0.30):
            P.append(finish(sweep("dik", [(s * 0.298, y, 0.44), (s * 0.298, y, 0.705)], 0.0060, 8), steel, cube=6))
    for y, z in ((-0.93, 0.435), (0.0, 0.420), (0.93, 0.435), (-0.78, 0.185), (0.78, 0.185)):
        P.append(finish(sweep("ara", [(-0.27 if z > 0.3 else -0.235, y, z), (0.27 if z > 0.3 else 0.235, y, z)], 0.0120, 12), steel, cube=5))
    P.append(finish(box("dok", (0.52, 1.84, 0.012), (0, 0, 0.455), 0.003), grey, cube=2))
    pts = [(-0.24, -0.93, 0.44), (-0.24, -1.05, 0.72), (-0.22, -1.115, 0.795), (-0.19, -1.13, 0.80), (0.19, -1.13, 0.80), (0.22, -1.115, 0.795), (0.24, -1.05, 0.72), (0.24, -0.93, 0.44)]
    P.append(finish(sweep("itme", pts, 0.0125, 12), steel, cube=5))
    P.append(finish(sweep("tutamak", [(-0.16, -1.13, 0.80), (0.16, -1.13, 0.80)], 0.0165, 14), rub))
    for y0, y1 in ((-0.93, -0.16), (-0.15, 0.44), (0.45, 0.93)):
        m = grid_box("silte", (0.56, y1 - y0, 0.090), (0, (y0 + y1) / 2, 0.510), 6, 8, 0.022)
        P.append(finish(m, vin, 60, cube=1.5))
    for y in (-0.55, 0.10):
        P.append(finish(box("kemer", (0.575, 0.045, 0.004), (0, y, 0.5575), 0.001), strap))
        for s in (-1, 1):
            P.append(finish(box("kemer2", (0.004, 0.045, 0.11), (s * 0.2865, y, 0.505), 0.001), strap))
    P.append(finish(grid_box("bas", (0.44, 0.28, 0.055), (0, 0.76, 0.580), 8, 6, 0.022), linen("sedye_yastik", 104), 60, cube=1.6))
    export([join(P, "Sedye")], "sedye.glb")
    preview("sedye", (0, 0, 0.42), (-1.7, -2.5, 1.45), 50, (900, 640))


# ---------------------------------------------------------------- OBJ_KARTPOSTAL (ref S2 for age, border and wear; the words come from C1 / C4)
def build_kartpostal():
    begin()
    for nm, seed in (("a", 1),):
        f = sheet("Kartpostal", 0.15, 0.10, doc("kartpostal_on.jpg"), seed=111, curl=0.0016, nx=18, ny=12, thick=0.0004)
        b = sheet("Arka", 0.15, 0.10, doc("kartpostal_arka.jpg"), seed=111, curl=0.0016, nx=18, ny=12, thick=0.0)
        for uv in b.data.uv_layers.active.data:
            uv.uv[0] = 1 - uv.uv[0]
        b.data.flip_normals()
        for o in (f, b):                                                       # rounded, worn corners
            o.data.materials[0].use_backface_culling = True
            for v in o.data.vertices:
                x, y = abs(v.co.x), abs(v.co.y)
                q = V((x - 0.071, y - 0.046))
                if q.x > 0 and q.y > 0 and q.length > 0.0040:
                    q = q.normalized() * 0.0040
                    v.co.x, v.co.y = math.copysign(0.071 + q.x, v.co.x), math.copysign(0.046 + q.y, v.co.y)
    export([f, b], "kartpostal.glb")
    preview("kart_on", (0, 0, 0), (0, -0.10, 0.34), 60, (900, 620))
    f.rotation_euler = b.rotation_euler = (0, math.pi, 0)
    shot(os.path.join(PREV, "q_kart_arka.png"), (0, 0, 0), (0, -0.10, 0.34), 60, (900, 620))


# ---------------------------------------------------------------- OBJ_KAYIT_CIHAZI (ref S2): slim black recorder, grey LCD, two round microphones, red record key, green LED
def build_kayit():
    begin()
    blk = mat3("kayit_plastik", aged_plastic("kayit_plastik", (0.030, 0.031, 0.034), 121, 256))
    key = pbr("kayit_tus", (0.060, 0.062, 0.066), rough=0.35)
    lcd = pbr("kayit_lcd", (0.30, 0.335, 0.290), rough=0.18)
    ink = pbr("kayit_yazi", (0.045, 0.055, 0.045), rough=0.6)
    prn = pbr("kayit_beyaz", (0.70, 0.70, 0.70), rough=0.6)
    red = pbr("kayit_kirmizi", (0.62, 0.035, 0.030), rough=0.4)
    mic = mat3("kayit_mik", brushed_metal("kayit_mik", (0.50, 0.49, 0.46), 122, size=256))
    led = pbr("kayit_led", (0.05, 0.85, 0.18), rough=0.4)
    bs = led.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (0.05, 1.0, 0.2, 1)
    bs.inputs["Emission Strength"].default_value = 3.0
    W, L, T = 0.040, 0.116, 0.017
    P = [finish(box("g", (W, L, T), (0, -0.002, T / 2), 0.0045, 4), blk, cube=12), finish(box("ust", (W - 0.006, L - 0.012, 0.0012), (0, -0.002, T), 0.0005), key),
         finish(box("lcd", (0.026, 0.026, 0.0008), (0, 0.030, T + 0.0006), 0.0003), lcd)]
    for s in (-1, 1):
        m = rot(lathe("mik", [(0, -0.009), (0.0062, -0.009), (0.0072, -0.007), (0.0072, 0.006), (0.0050, 0.010), (0, 0.010)], 24, "Z"), 90, "X")
        P.append(finish(at(rot(m, s * 14, "Z"), s * 0.0115, 0.0575, T * 0.62), mic, cube=60))
    for i, (x, y, rr, mm) in enumerate(((0.0115, 0.008, 0.0042, red), (-0.0115, 0.008, 0.0042, key), (0, -0.012, 0.0062, key), (0, 0.000, 0.0026, key), (0, -0.024, 0.0026, key), (-0.0115, -0.012, 0.0032, key), (0.0115, -0.012, 0.0032, key), (-0.0105, -0.032, 0.0036, key), (0.0105, -0.032, 0.0036, key))):
        P.append(finish(cyl("t%d" % i, rr, T, T + 0.0018, x, y, 24), mm))
        if mm is key and rr > 0.003:
            P.append(finish(tri_flat(x, y, T + 0.0019, rr * 0.42, 90 if x <= 0 else -90), prn))
    for i in range(4):
        P.append(finish(box("bar", (0.0015 + 0.0035 * ((i * 7) % 4), 0.0016, 0.0002), (-0.007, 0.0385 - i * 0.0048, T + 0.0011)), ink))
    t = text_mesh("rec", "REC", 0.0052, (0.005, 0.0235, T + 0.0011), rot=(0, 0, 0), extrude=0.0001)
    set_mat(t, ink)
    P.append(t)
    P.append(finish(cyl("Led", 0.0013, T, T + 0.0012, -0.0150, 0.0165, 14), led))
    P.append(finish(box("yan", (0.0012, 0.014, 0.005), (W / 2, 0.008, T * 0.5), 0.0005), key))
    export([join(P, "Kayit")], "kayit_cihazi.glb")
    preview("kayit", (0, 0, 0.005), (0.11, -0.22, 0.20), 65)


def tri_flat(x, y, z, r, deg):
    o = tri_prism("ok", r, -0.0001, 0.0001, (0, 0))
    rot(o, 90, "X")
    return at(rot(o, deg, "Z"), x, y, z)


# ---------------------------------------------------------------- OBJ_BONSAI (ref S2): S-curved trunk, flat foliage pads, oval dark green glazed pot on a tray, 40 cm
def build_bonsai():
    begin()
    rr = random.Random(131)
    r = np.random.default_rng(131)
    n, f = value_noise(512, 8, r, 5), value_noise(512, 60, r, 4)
    bark = pbr("kabuk", rough=0.95, spec=0.15, img=to_image("kabuk", np.array((0.215, 0.145, 0.095), np.float32) * (0.45 + 0.75 * f + 0.35 * n)[..., None], TEX), nrm=to_image("kabuk_n", normal_from_height(f * 5, 1.2), TEX, noncolor=True))
    glaze = pbr("sir", rough=0.22, spec=0.6, img=to_image("sir", np.array((0.070, 0.135, 0.125), np.float32) * (0.65 + 0.7 * n + 0.15 * (f - 0.5))[..., None], TEX))
    soil = pbr("toprak", rough=1.0, spec=0.1, img=to_image("toprak", np.array((0.120, 0.085, 0.060), np.float32) * (0.35 + 1.3 * value_noise(512, 90, r, 2))[..., None], TEX))
    moss = pbr("yosun", rough=1.0, spec=0.1, img=to_image("yosun", np.array((0.120, 0.165, 0.045), np.float32) * (0.5 + 1.0 * f)[..., None], TEX))

    def oval(name, prof, mat, kx=1.55):
        o = lathe(name, prof, 48, "Z")
        for v in o.data.vertices:
            v.co.x *= kx
        return finish(o, mat, cube=8)
    P = [oval("altlik", [(0, 0), (0.088, 0), (0.096, 0.008), (0.098, 0.014), (0.093, 0.014), (0.088, 0.007), (0, 0.007)], glaze),
         oval("saksi", [(0, 0.014), (0.074, 0.014), (0.079, 0.020), (0.090, 0.056), (0.096, 0.064), (0.097, 0.072), (0.091, 0.073), (0.087, 0.066), (0, 0.064)], glaze),
         oval("toprak", [(0, 0.082), (0.030, 0.079), (0.060, 0.073), (0.086, 0.067)], soil), ]
    for k in range(4):
        P.append(finish(box("ayak", (0.022, 0.016, 0.010), ((-1) ** k * 0.085, (1 if k < 2 else -1) * 0.045, 0.012), 0.003), glaze))
    for k in range(7):
        a = rr.uniform(0, 6.28)
        d = rr.uniform(0.35, 0.8)
        m = lathe("yosun", [(0, 0.010), (0.013, 0.008), (0.021, 0.003), (0.023, -0.003)], 14, "Z", (math.cos(a) * 0.125 * d, math.sin(a) * 0.08 * d, 0.074))
        P.append(finish(m, moss, cube=20))
    TR = [(0.000, 0.000, 0.060), (0.010, 0.000, 0.085), (0.014, 0.003, 0.108), (0.002, 0.006, 0.135), (-0.018, 0.004, 0.160), (-0.022, 0.000, 0.190), (-0.004, -0.004, 0.222), (0.018, -0.002, 0.252), (0.020, 0.002, 0.285), (0.008, 0.002, 0.318), (0.002, 0.000, 0.345)]
    RD = [0.034, 0.024, 0.020, 0.0185, 0.0170, 0.0150, 0.0130, 0.0110, 0.0085, 0.0060, 0.0030]
    tr = sweep("govde", TR, RD, 14)
    for v in tr.data.vertices:
        v.co += V((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * 0.0011
    P.append(finish(tr, bark, 80, cube=14))
    for k in range(6):                                                        # surface roots
        a = k * 1.05 + 0.3
        P.append(finish(sweep("kok", [(math.cos(a) * 0.014, math.sin(a) * 0.014, 0.092), (math.cos(a) * 0.034, math.sin(a) * 0.030, 0.082), (math.cos(a) * 0.056, math.sin(a) * 0.044, 0.073)], [0.011, 0.007, 0.0025], 8), bark, 80, cube=14))
    PADS = [(0.004, 0.0, 0.372, 0.080, 0.062, 0.026), (-0.075, 0.018, 0.318, 0.066, 0.052, 0.020), (0.092, -0.008, 0.315, 0.070, 0.050, 0.020), (-0.118, -0.006, 0.232, 0.074, 0.054, 0.020), (0.128, 0.014, 0.238, 0.072, 0.052, 0.019),
            (0.030, 0.056, 0.285, 0.056, 0.044, 0.018), (-0.030, -0.054, 0.275, 0.056, 0.044, 0.018)]
    src = [9, 8, 7, 4, 6, 7, 6]
    for p, s in zip(PADS, src):
        a, b = V(TR[s]), V((p[0], p[1], p[2] - 0.008))
        mid = a.lerp(b, 0.5) + V((0, 0, -0.012))
        P.append(finish(sweep("dal", [a, a.lerp(mid, 0.6), mid, b], [RD[s] * 0.62, RD[s] * 0.5, 0.0036, 0.0018], 8), bark, 80, cube=14))
        for k in range(5):
            e = b + V((rr.uniform(-0.8, 0.8) * p[3], rr.uniform(-0.8, 0.8) * p[4], rr.uniform(-0.1, 0.5) * p[5]))
            P.append(finish(sweep("ince", [mid.lerp(b, 0.5), b.lerp(e, 0.5) + V((0, 0, -0.004)), e], [0.0020, 0.0015, 0.0008], 5), bark, 80, cube=14))
    vs, fs, uv = [], [], []
    for p in PADS:                                                            # foliage: many short sprigs, each a folded pair of leaves
        for k in range(int(620 * p[3] / 0.07)):
            a, d = rr.uniform(0, 6.283), math.sqrt(rr.random())
            wob = 1 + 0.16 * math.sin(3 * a + p[0] * 90) + 0.10 * math.sin(5 * a + p[2] * 70)
            x, y = math.cos(a) * d * p[3] * wob, math.sin(a) * d * p[4] * wob
            h = math.sqrt(max(0.0, 1 - d * d))
            z = rr.uniform(-0.25, 1.0) * h * p[5]
            c = V((p[0] + x, p[1] + y, p[2] + z))
            out_ = V((x / p[3], y / p[4], 0.55 + rr.uniform(-0.35, 0.55))).normalized()
            s_ = out_.cross(V((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))).normalized()
            u_ = out_.cross(s_)
            L, w = rr.uniform(0.0085, 0.0150), rr.uniform(0.0022, 0.0036)
            i = len(vs)
            sh = 0.04 + 0.92 * min(1, max(0, (z / p[5] + 0.25) / 1.25)) * rr.uniform(0.75, 1.0)
            vs += [c, c + out_ * L * 0.55 + s_ * w + u_ * w * 0.5, c + out_ * L, c + out_ * L * 0.55 - s_ * w + u_ * w * 0.5]
            fs += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
            uv += [(0.5, sh * 0.72), (0.5, sh), (0.5, min(0.99, sh + 0.05)), (0.5, sh), ]
    me = bpy.data.meshes.new("Yaprak")
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        l.data[lp.index].uv = uv[lp.vertex_index]
    lf = bpy.data.objects.new("Yaprak", me)
    bpy.context.scene.collection.objects.link(lf)
    g = np.linspace(0, 1, 256)[:, None, None]
    ramp = (1 - g) * np.array((0.028, 0.060, 0.020)) + g * np.array((0.215, 0.345, 0.095))
    set_mat(lf, pbr("yaprak", rough=0.75, spec=0.2, img=to_image("yaprak", np.repeat(ramp, 256, 1).astype(np.float32), TEX), double=True))
    export([join(P, "Saksi_Govde"), lf], "bonsai.glb")
    preview("bonsai", (0, 0, 0.20), (0.15, -1.0, 0.36), 62, (860, 760))


# ---------------------------------------------------------------- OBJ_ANAHTARLIK_NURAY (ref S2 + S3): ring, five keys (brass / nickel), brushed triangular plaque with a toothed key blade
def flat_key(name, L, head, mat, seed):
    q = random.Random(seed)
    k = [lathe("b", [(0, -0.0011), (head, -0.0011), (head, 0.0011), (0, 0.0011)], 28 if seed % 2 else 6, "Z", (0, -head * 0.55, 0))]
    boolean(k[0], lathe("d", [(0, -0.01), (0.0030, -0.01), (0.0030, 0.01), (0, 0.01)], 16, "Z", (0, 0.0, 0)))
    k.append(box("g", (0.0085, L, 0.0019), (0, -head * 1.3 - L / 2, 0), 0.0003))
    for i in range(6):
        boolean(k[1], rot_cut(0.0048, -head * 1.3 - L * (0.30 + 0.115 * i), q.uniform(0.0016, 0.0034)))
    boolean(k[1], box("o", (0.0016, L, 0.0012), (-0.0012, -head * 1.3 - L / 2 - 0.001, 0.0011)))
    return finish(join(k, name), mat, cube=30)


def rot_cut(x, y, s):
    o = box("c", (s * 1.6, s * 1.6, 0.01))
    rot(o, 45, "Z")
    return at(o, x, y)


def build_anahtarlik():
    """Only partly metallic: a fully metallic ring mirrors the dim rooms and cannot be told from the floor."""
    begin()
    brass = mat3("anahtar_pirinc", brushed_metal("anahtar_pirinc", (0.62, 0.46, 0.23), 141, dirt=0.35, size=256, metal=0.35))
    nick = mat3("anahtar_nikel", brushed_metal("anahtar_nikel", (0.62, 0.61, 0.58), 142, dirt=0.2, size=256, metal=0.35))
    plaq = mat3("plaket", brushed_metal("plaket", (0.66, 0.66, 0.66), 143, dirt=0.1, size=512, metal=0.35))
    R = 0.015
    P = [finish(sweep("Halka", [(math.cos(a) * R, math.sin(a) * R, 0.0016) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], 0.0010, 10, closed=True), nick, cube=30)]
    for i, (a, L, h, m) in enumerate(((140, 0.030, 0.0115, brass), (45, 0.029, 0.0110, nick), (10, 0.031, 0.0112, brass), (200, 0.032, 0.0115, brass), (240, 0.030, 0.0108, nick))):
        k = flat_key("Anahtar%d" % i, L, h, m, i + 1)
        rot(k, a + 90, "Z")
        rot(k, (-1) ** i * 2.5, "X")
        P.append(at(k, math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R, 0.0016 + 0.0005 * (i % 3)))
    bm = bmesh.new()
    s = 0.030
    tri = [V((0, 0.0045, 0)), V((-s / 2, 0.0045 - s * 0.866, 0)), V((s / 2, 0.0045 - s * 0.866, 0))]
    A = [bm.verts.new(p + V((0, 0, -0.001))) for p in tri]
    B = [bm.verts.new(p + V((0, 0, 0.001))) for p in tri]
    bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(3):
        bm.faces.new((A[i], A[(i + 1) % 3], B[(i + 1) % 3], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.001], offset=0.0022, segments=4, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new("Plaket")
    bm.to_mesh(me)
    pl = bpy.data.objects.new("Plaket", me)
    bpy.context.scene.collection.objects.link(pl)
    boolean(pl, lathe("d", [(0, -0.01), (0.0022, -0.01), (0.0022, 0.01), (0, 0.01)], 18, "Z", (0, -0.0030, 0)))
    bl = box("dil", (0.0075, 0.015, 0.0018), (0.0045, 0.0045 - s * 0.866 - 0.0070, 0), 0.0003)          # the toothed blade that turns the drawer lock
    for i in range(4):
        boolean(bl, rot_cut(0.0086, 0.0045 - s * 0.866 - 0.0035 - 0.0030 * i, 0.0018 + 0.0005 * (i % 2)))
    pl = finish(join([pl, bl], "Plaket"), plaq, cube=22)
    rot(pl, -50 + 90, "Z")
    P.append(at(pl, math.cos(math.radians(-50)) * R, math.sin(math.radians(-50)) * R, 0.0022))
    export(P, "anahtarlik_nuray.glb")
    preview("anahtarlik", (0, -0.004, 0), (0.0, -0.14, 0.21), 70)


# ---------------------------------------------------------------- small things without their own model so far
def build_foto():
    """The photograph lies face down: the story only tells what is written on its back ("İlk grup."). Who stands on it stays undrawn."""
    begin()
    f = sheet("Foto", 0.15, 0.10, doc("foto_arka.jpg"), seed=151, curl=0.0030, nx=14, ny=10)
    export([f], "foto_ilk_grup.glb")
    preview("foto", (0, 0, 0), (0, -0.10, 0.32), 60)


def build_fincan():
    """White porcelain cup as in OBJ_FINCAN_IKI, filled with tea."""
    begin()
    por = mat3("porselen", aged_plastic("porselen", (0.86, 0.855, 0.83), 161, 256))
    tea = pbr("cay", (0.19, 0.045, 0.012), rough=0.06)
    c = finish(lathe("f", [(0, 0.003), (0.020, 0.003), (0.0215, 0), (0.0235, 0), (0.0245, 0.005), (0.034, 0.018), (0.0395, 0.036), (0.0415, 0.056), (0.0405, 0.0572), (0.0390, 0.056), (0.0370, 0.037), (0.031, 0.019), (0.018, 0.008), (0, 0.0075)], 48, "Z"), por, 50, cube=8)
    h = finish(sweep("kulp", [(0.0385, 0, 0.047)] + [(0.0455 + math.sin(a) * 0.0150, 0, 0.0330 + math.cos(a) * 0.0145) for a in np.linspace(0.05, math.pi - 0.05, 14)] + [(0.034, 0, 0.0185)], 0.0036, 10, up=(0, 1, 0), flat=1.3), por, cube=8)
    t = finish(cyl("cay", 0.0386, 0.0440, 0.0450, seg=40), tea)
    export([join([c, h, t], "Fincan")], "fincan.glb")
    preview("fincan", (0, 0, 0.025), (0.10, -0.25, 0.17), 65)


def build_palto():
    """Aysel's coat over an arm: folded wool, lining, one hanging sleeve, buttons. Colour and cut are a production choice (no reference)."""
    begin()
    r = np.random.default_rng(171)
    n, f = value_noise(1024, 6, r, 5), value_noise(1024, 260, r, 2)
    wool = pbr("yun", rough=0.97, spec=0.1, double=True, img=to_image("yun", np.array((0.175, 0.150, 0.140), np.float32) * (0.72 + 0.35 * n + 0.40 * (f - 0.5))[..., None], TEX), nrm=to_image("yun_n", normal_from_height(f * 1.6 + value_noise(1024, 16, r, 3) * 6, 1.0), TEX, noncolor=True))
    lin = pbr("astar", (0.30, 0.10, 0.095), rough=0.45, double=True)
    but = pbr("dugme", (0.045, 0.035, 0.030), rough=0.35)

    def drape(name, w, front, back, off, seed, mat):
        """Cloth hanging over the x axis (the fore-arm): length 'front' to -y side, 'back' behind."""
        q = np.random.default_rng(seed)
        ph = q.uniform(0, 6.28, 6)
        NX, NY = 30, 44
        vs, fs = [], []
        R = 0.050 + off
        for j in range(NY + 1):
            s = -front + (front + back + math.pi * R) * j / NY
            for i in range(NX + 1):
                u = i / NX - 0.5
                if s < 0:
                    y, z, dn = -R, s, -s / front
                elif s < math.pi * R:
                    a = s / R
                    y, z, dn = -math.cos(a) * R, math.sin(a) * R, 0.0
                else:
                    y, z, dn = R, math.pi * R - s, (s - math.pi * R) / back
                wv = (0.020 * math.sin(u * 15 + ph[0]) + 0.011 * math.sin(u * 31 + ph[1] + dn * 2)) * min(1, 0.18 + dn * 1.2)
                vs.append((u * w * (1 - 0.14 * dn) + 0.008 * math.sin(dn * 5 + ph[2]), y + (wv if y <= 0 else -wv), z - 0.010 * math.sin(u * 9 + ph[3]) * dn))
        for j in range(NY):
            for i in range(NX):
                k = j * (NX + 1) + i
                fs.append((k, k + 1, k + NX + 2, k + NX + 1))
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        m = o.modifiers.new("s", "SOLIDIFY")
        m.thickness = 0.006
        return finish(o, mat, 70, cube=2.2)
    P = [drape("dis", 0.40, 0.50, 0.44, 0.012, 1, wool), drape("ic", 0.37, 0.36, 0.36, 0.003, 1, lin), drape("yaka", 0.30, 0.15, 0.10, 0.022, 1, wool)]
    sl = sweep("kol", [(0.15, -0.085, 0.02), (0.165, -0.098, -0.10), (0.155, -0.092, -0.24), (0.165, -0.085, -0.40), (0.160, -0.080, -0.56)], [0.050, 0.056, 0.053, 0.049, 0.046], 18, flat=0.45)
    P.append(finish(sl, wool, 70, cube=2.2))
    for k in range(3):
        P.append(finish(lathe("dg", [(0, 0), (0.0125, 0), (0.0120, 0.004), (0.008, 0.005), (0, 0.004)], 20, "Y", (-0.13, -0.088, -0.16 - k * 0.11)), but))
    export([join(P, "Palto")], "palto.glb")
    preview("palto", (0, 0, -0.2), (-0.5, -1.5, 0.15), 60, (620, 760))


ALL = {"ampul": build_ampul, "kasa": build_kasa, "defter": build_defter, "yatak": build_yatak, "monitor": build_monitor, "sedye": build_sedye, "kartpostal": build_kartpostal,
       "kayit": build_kayit, "bonsai": build_bonsai, "anahtarlik": build_anahtarlik, "foto": build_foto, "fincan": build_fincan, "palto": build_palto}
for n in (_a[2].split(",") if len(_a) > 2 else ALL):
    if n in ALL:                       # build_props3.py imports the helpers with "-"
        ALL[n]()
