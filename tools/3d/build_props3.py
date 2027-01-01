"""Fourth batch of props (chapters 10-18) as GLB. All geometry/textures are original; reference photos are only looked at.

blender -b --python tools/3d/build_props3.py -- <out_dir> <preview_dir> [names]
Needs <preview_dir>/_docs from make_documents3.ps1.

Axes as in build_props.py: front looks to -Y, up is +Z. Pivots: papers / books / tray / key = underside centre (top edge to +Y),
frame / legend / bridge / keypad / latch / panel door = wall plane, furniture = floor centre. Moving parts are own nodes.
"""
import sys

_b = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [_b[0], _b[1], "-"]
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_props2 import *


def wood(name, base, seed, size=1024, fr=46, k=0.26):
    r = np.random.default_rng(seed)
    a, f = value_noise(size, 5, r, 4), value_noise(size, 200, r, 2)
    y = np.linspace(0, 1, size)[:, None]
    g = 0.5 + 0.5 * np.sin((y * fr + a * 5.5) * 2 * math.pi)
    col = np.array(base, np.float32) * (1 - k + k * g + 0.20 * (a - 0.5) + 0.16 * (f - 0.5))[..., None]
    return pbr(name, rough=0.55, spec=0.3, img=to_image(name, col.astype(np.float32), TEX), nrm=to_image(name + "_n", normal_from_height(g * 0.5 + f * 0.4, 0.5), TEX, noncolor=True))


def kraft(name, seed, base=(0.60, 0.45, 0.28)):
    r = np.random.default_rng(seed)
    a, f = value_noise(512, 5, r, 5), value_noise(512, 180, r, 2)
    col = np.array(base, np.float32) * (0.80 + 0.30 * a + 0.16 * (f - 0.5))[..., None]
    return pbr(name, rough=0.9, spec=0.15, img=to_image(name, col.astype(np.float32), TEX), nrm=to_image(name + "_n", normal_from_height(a * 2 + f * 0.6, 0.7), TEX, noncolor=True))


def label(txt, size, loc, mat, rot_=(0, 0, 0), ttf="arialbd.ttf", align="CENTER"):
    t = text_mesh("yazi", txt, size, loc, rot=rot_, extrude=0.00008, ttf=ttf, align=align)
    set_mat(t, mat)
    return t


WALL = (math.radians(90), 0, 0)
INK = lambda: pbr("murekkep", (0.05, 0.05, 0.055), rough=0.8)


# ---------------------------------------------------------------- open books (refs: HOCAM_DEFTERI, DEFTER_VEYRA, BARIS_GUNLUK; MUTFAK_DEFTER has a written description only)
def book(fn, pages, W, H, T, cover, seed, ribbon=None, spiral=False):
    begin()
    r = np.random.default_rng(seed)
    f = value_noise(512, 150, r, 2)
    cov = pbr(fn + "_kapak", rough=0.8, spec=0.25, img=to_image(fn + "_kapak", (np.array(cover, np.float32) * (0.75 + 0.25 * value_noise(512, 7, r, 4) + 0.25 * (f - 0.5))[..., None]).astype(np.float32), TEX), nrm=to_image(fn + "_kapak_n", normal_from_height(f, 0.8), TEX, noncolor=True))
    edge = pbr("kagit_kenar", (0.76, 0.71, 0.59), rough=0.95)
    gap = 0.006 if spiral else 0.0
    P = []
    for s in (-1, 1):
        P.append(finish(box("k", (W + 0.006, H + 0.008, 0.0026), (s * (W / 2 + 0.004 + gap), 0, 0.0013), 0.001), cov, cube=5))
        P.append(finish(box("b", (W - 0.004, H - 0.002, T), (s * (W / 2 + 0.002 + gap), 0, 0.0026 + T / 2), 0.0012), edge))
        pg = sheet("p%d" % s, W - 0.002, H, doc(pages + ("_sol.jpg" if s < 0 else "_sag.jpg")), seed=seed + 2 + s, curl=0.0)
        for v in pg.data.vertices:
            u = (v.co.x * s + (W - 0.002) / 2) / (W - 0.002)
            v.co.z = 0.0034 + T + (0.0010 if spiral else 0.0042 * math.sin(math.pi * min(1, u * 1.25)) * (1 - u) - 0.005 * max(0, 1 - u / 0.10) ** 2)
        P.append(at(pg, s * (W / 2 + 0.001 + gap)))
    if spiral:
        wire = pbr("tel", (0.10, 0.10, 0.11), rough=0.35, metal=0.8)
        for i in range(24):
            y = -H / 2 + 0.010 + i * (H - 0.020) / 23
            P.append(finish(sweep("h", [(math.cos(a) * 0.0105, y, 0.0070 + math.sin(a) * 0.0078) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 0.0007, 5, closed=True, up=(0, 1, 0)), wire))
    else:
        P.append(finish(box("sirt", (0.014, H + 0.008, 0.0026), (0, 0, 0.0013), 0.001), cov, cube=5))
    if ribbon:
        P.append(finish(sweep("serit", [(0.002, H * 0.2, T + 0.004), (0.004, H / 2 - 0.004, T + 0.0045), (-0.010, H / 2 + 0.020, 0.004), (-0.026, H / 2 + 0.030, 0.001)], 0.0022, 6, flat=0.2), pbr("serit", ribbon, rough=0.7)))
    export([join(P, "Defter")], fn + ".glb")
    preview(fn, (0, 0, 0), (0.0, -W * 1.9, W * 2.9), 55, (760, 580))


def build_hocam(): book("hocam_defteri", "hocam", 0.148, 0.210, 0.008, (0.14, 0.085, 0.055), 301)
def build_mutfak(): book("mutfak_defter", "mutfak", 0.210, 0.297, 0.010, (0.16, 0.20, 0.24), 302)
def build_sila(): book("defter_sila", "sila", 0.148, 0.210, 0.009, (0.055, 0.085, 0.165), 303, ribbon=(0.05, 0.09, 0.22))
def build_gunluk(): book("baris_gunluk", "gunluk", 0.148, 0.210, 0.006, (0.07, 0.10, 0.14), 304, spiral=True)


# ---------------------------------------------------------------- papers
def build_postit():
    begin()
    s = sheet("Not", 0.076, 0.076, doc("postit.jpg"), seed=311, curl=0.0045, nx=12, ny=12)
    for v in s.data.vertices:                                                  # glued at the top, the lower edge lifts
        v.co.z += 0.010 * max(0.0, (0.01 - v.co.y) / 0.048) ** 2
    export([s], "postit_suclamak.glb")
    preview("postit", (0, 0, 0), (0.03, -0.12, 0.17), 65, (600, 560))


def stack(fn, top, n, seed, under=None, clip=False, w=0.210, h=0.297):
    begin()
    q = random.Random(seed)
    P = []
    for i in range(n):
        last = i == n - 1
        s = sheet("s%d" % i, w, h, doc(top if last else (under or top)), seed=seed, curl=0.0016, nx=10, ny=12)          # same bend for all, so none pokes through the one above
        rot(s, 0 if last else q.uniform(-3.2, 3.2), "Z")
        P.append(at(s, 0 if last else q.uniform(-0.006, 0.006), 0 if last else q.uniform(-0.006, 0.006), 0.0011 * i))
    if clip:
        z = 0.0011 * n + 0.0016
        P.append(finish(sweep("atac", [(-0.080, 0.118, z), (-0.080, 0.1485, z), (-0.0775, 0.152, z), (-0.074, 0.152, z), (-0.0715, 0.1485, z), (-0.0715, 0.124, z), (-0.0735, 0.1215, z), (-0.0765, 0.1215, z), (-0.0780, 0.124, z), (-0.0780, 0.145, z)], 0.0005, 6), pbr("atac", (0.72, 0.72, 0.73), rough=0.25, metal=1.0)))
    export([join(P, "Kagit")], fn + ".glb")
    preview(fn, (0, 0, 0), (0.0, -0.24, 0.50), 55, (560, 640))


def build_bos(): stack("taburcu_bos", "taburcu_eylul.jpg", 7, 321, under="taburcu_bos.jpg")
def build_taburcu(): stack("mine_taburcu", "taburcu_mine.jpg", 1, 331)
def build_butce(): stack("butce_sk", "butce_sk.jpg", 6, 341, under="odeme_emri.jpg", clip=True)
def build_emir(): stack("odeme_emri", "odeme_emri.jpg", 1, 351)


def build_kart():
    begin()
    b = finish(box("k", (0.148, 0.105, 0.0005), (0, 0, 0.00025)), pbr("kart", (0.80, 0.76, 0.64), rough=0.9))
    s = at(sheet("y", 0.148, 0.105, doc("mine_indeks.jpg"), seed=361, curl=0.0), 0, 0, 0.0011)
    export([join([b, s], "Kart")], "mine_indeks.glb")
    preview("mine_indeks", (0, 0, 0), (0, -0.12, 0.24), 60, (600, 460))


def folder(P, k, W=0.235, H=0.318, angle=0.0):
    """Two-leaf cover, spine at -X; the front leaf stands open by 'angle' degrees."""
    for s, a in ((0, 0), (1, angle)):
        c = grid_box("yaprak", (W, H, 0.0014), (W / 2, 0, 0), 10, 12, 0.0)
        for v in c.data.vertices:
            v.co.z += 0.0012 * math.sin(v.co.x * 22 + s) * math.sin(v.co.y * 13 + s * 2) + (0.004 * (v.co.x / W) ** 2 if s and not a else 0)
            e = max(0.0, abs(v.co.y) - (H / 2 - 0.012)) + max(0.0, v.co.x - (W - 0.012))
            v.co.z += 0.10 * e * (1 if s else -0.3)
        rot(c, -a, "Y")
        P.append(finish(at(c, -W / 2, 0, 0.0016 + s * 0.0034), k, 60, cube=3.5))
    P.append(finish(box("sirt", (0.004, H, 0.0050), (-W / 2 - 0.001, 0, 0.0030), 0.0012), k, cube=3.5))


def build_kapak():
    begin()
    k = kraft("kapak", 371)
    P = []
    folder(P, k)
    P.append(label("V-2144/K", 0.036, (-0.005, 0.045, 0.0078), INK(), ttf="courbd.ttf"))
    export([join(P, "Kapak")], "kapak_v2144.glb")
    preview("kapak", (0, 0, 0), (0.10, -0.33, 0.42), 55)


def build_ss0534():
    begin()
    k = kraft("dosya", 381, (0.66, 0.55, 0.38))
    P = []
    folder(P, k, angle=168)
    P.append(at(sheet("s1", 0.205, 0.290, doc("ss0534.jpg"), seed=382, curl=0.002), 0.004, 0, 0.0034))
    P.append(finish(box("et", (0.070, 0.022, 0.0006), (0.055, 0.128, 0.0070)), pbr("mavi_etiket", (0.10, 0.27, 0.58), rough=0.7)))
    export([join(P, "Dosya")], "ss0534.glb")
    preview("ss0534", (-0.08, 0, 0), (-0.05, -0.38, 0.62), 50)


def build_klasor():
    """Archive box file with a blue label (ref KLASOR_MAVI_ETIKETLI), standing, spine to -Y."""
    begin()
    k = kraft("klasor", 391, (0.58, 0.42, 0.25))
    b = box("g", (0.070, 0.245, 0.315), (0, 0.1225, 0.1575), 0.003, 2)
    boolean(b, rot(lathe("d", [(0, -0.01), (0.011, -0.01), (0.011, 0.01), (0, 0.01)], 24, "Y", (0, 0, 0.060)), 0, "Z"))
    finish(b, k, cube=3)
    P = [b, finish(box("et", (0.056, 0.0008, 0.095), (0, -0.0004, 0.215)), pbr("mavi_etiket", (0.17, 0.42, 0.66), rough=0.75))]
    for i in range(3):
        P.append(finish(box("c", (0.040 - 0.008 * i, 0.0004, 0.0016), (-0.003, -0.0010, 0.240 - i * 0.013)), INK()))
    export([join(P, "Klasor")], "klasor_mavi_etiketli.glb")
    preview("klasor", (0, 0.1, 0.16), (-0.32, -0.62, 0.38), 55, (560, 640))


def build_bridge():
    begin()
    img = bpy.data.images.load(os.path.join(DOCS, "kopru.png"))
    s = sheet("Kopru", 0.48, 0.36, img, seed=401, curl=0.0, nx=1, ny=1)
    m = s.data.materials[0]
    nt = m.node_tree
    tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(tx.outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    rot(s, 90, "X")
    export([s], "kopru_kazima.glb")
    preview("kopru", (0, 0, 0), (0, -0.8, 0.0), 55)


def build_efsane():
    begin()
    s = rot(sheet("Kagit", 0.148, 0.105, doc("efsane.jpg"), seed=411, curl=0.0030), 90, "X")
    tape = pbr("bant", (0.80, 0.72, 0.42), rough=0.35)
    tape.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
    tape.surface_render_method = "BLENDED"
    P = [s]
    for x, z, a in ((-0.072, 0.050, 42), (0.072, 0.050, -40), (-0.072, -0.050, -38), (0.072, -0.050, 44)):
        P.append(finish(at(rot(box("b", (0.044, 0.0004, 0.014)), a, "Y"), x, -0.0042, z), tape))
    export([join(P, "Efsane")], "efsane_kagidi.glb")
    preview("efsane", (0, 0, 0), (0.05, -0.32, 0.03), 60, (640, 480))


def build_cerceve():
    begin()
    w = wood("cerceve_ahsap", (0.155, 0.070, 0.040), 421)
    W, H = 0.62, 0.48
    P = []
    prof = [(0.0, 0.0), (0.0, -0.030), (0.010, -0.036), (0.022, -0.030), (0.030, -0.022), (0.044, -0.020), (0.050, -0.012), (0.050, 0.0)]
    for (ax, L, off) in (("x", W, H / 2), ("x", W, -H / 2), ("z", H, W / 2), ("z", H, -W / 2)):          # four mitred mouldings
        sg = 1 if off > 0 else -1
        vs, fs = [], []
        for e in (-1, 1):
            for d, y in prof:
                t, o = e * (L / 2 - d), off - sg * d
                vs.append((t, y, o) if ax == "x" else (o, y, t))
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            fs.append((i, j, n + j, n + i))
        me = bpy.data.meshes.new("cita")
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new("cita", me)
        bpy.context.scene.collection.objects.link(o)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        P.append(finish(o, w, 30, cube=3))
    P.append(finish(box("arka", (W - 0.02, 0.004, H - 0.02), (0, -0.002, 0)), pbr("karton", (0.25, 0.2, 0.15), rough=1.0)))
    P.append(finish(box("pas", (W - 0.09, 0.002, H - 0.09), (0, -0.008, 0)), pbr("paspartu", (0.80, 0.77, 0.68), rough=0.95)))
    P.append(at(rot(sheet("Belge", 0.475, 0.348, doc("cerceve.jpg"), seed=422, curl=0.0, nx=1, ny=1), 90, "X"), 0, -0.0095, 0))
    gl = finish(box("Cam", (W - 0.09, 0.0015, H - 0.09), (0, -0.016, 0)), glass("cerceve_cam", 0.06, (0.9, 0.95, 0.95)))
    export([join(P, "Cerceve"), gl], "cerceve_sukun_2009.glb")
    preview("cerceve", (0, 0, 0), (-0.45, -1.15, 0.12), 55)


# ---------------------------------------------------------------- kitchen tray: 45 x 35 cm grey plastic (written description only)
def build_tepsi():
    for fn, img in (("tepsi_mavi", "tepsi_etiket.jpg"), ("tepsi_duz", None)):
        begin()
        pl = mat3("tepsi_gri", aged_plastic("tepsi_gri", (0.47, 0.49, 0.50), 431, 512))
        por = pbr("tabak", (0.84, 0.84, 0.81), rough=0.3)
        W, D = 0.45, 0.35
        b = box("g", (W, D, 0.024), (0, 0, 0.012), 0.010, 3)
        boolean(b, box("c", (W - 0.030, D - 0.030, 0.03), (0, 0, 0.020), 0.008, 3))
        P = [finish(b, pl, cube=3)]
        P.append(finish(lathe("tabak", [(0, 0.006), (0.060, 0.006), (0.066, 0.009), (0.100, 0.021), (0.102, 0.023), (0.099, 0.0235), (0.064, 0.012), (0, 0.011)], 44, "Z", (-0.075, -0.030, 0)), por))
        P.append(finish(lathe("kapak", [(0.092, 0.024), (0.090, 0.040), (0.070, 0.062), (0.030, 0.072), (0.012, 0.073), (0.010, 0.080), (0.016, 0.088), (0, 0.090)], 44, "Z", (-0.075, -0.030, 0)), pl, 50, cube=3))      # lid over the plate
        P.append(finish(lathe("kase", [(0, 0.006), (0.034, 0.006), (0.056, 0.030), (0.060, 0.046), (0.057, 0.046), (0.052, 0.030), (0.030, 0.011), (0, 0.011)], 36, "Z", (0.120, 0.070, 0)), por))
        P.append(finish(cyl("corba", 0.053, 0.032, 0.033, 0.120, 0.070, 32), pbr("corba", (0.55, 0.27, 0.07), rough=0.35)))
        P.append(finish(lathe("bardak", [(0, 0.006), (0.026, 0.006), (0.033, 0.082), (0.0315, 0.082), (0.025, 0.010), (0, 0.009)], 28, "Z", (0.155, -0.080, 0)), glass("bardak", 0.3)))
        st = pbr("catal", (0.72, 0.72, 0.73), rough=0.25, metal=1.0)
        P.append(finish(sweep("sap", [(0.065, -0.120, 0.008), (0.065, -0.020, 0.010), (0.065, 0.005, 0.008)], [0.0045, 0.0028, 0.0026], 8, flat=0.4), st))
        P.append(finish(at(lathe("kasik", [(0, 0), (0.017, 0.004), (0.016, 0.0055), (0, 0.0015)], 20, "Z"), 0.065, 0.020, 0.006), st))
        m = pbr("etiket", (0.85, 0.85, 0.82), rough=0.8) if img is None else None
        if img:
            e = at(rot(sheet("etiket", 0.070, 0.040, doc(img), seed=432, curl=0.0, nx=1, ny=1), 0, "Z"), -0.160, 0.125, 0.0068)
        else:
            e = finish(box("Etiket", (0.070, 0.040, 0.0006), (-0.160, 0.125, 0.0068)), m)
        e2 = finish(box("Etiket_on", (0.080, 0.0006, 0.020), (0.0, -D / 2 - 0.0002, 0.013)), pbr("etiket_on", (0.17, 0.40, 0.68), rough=0.8) if img else m)
        export([join(P, "Tepsi"), join([e, e2], "Etiket")], fn + ".glb")
        if img:
            preview("tepsi", (0, 0, 0.02), (-0.20, -0.62, 0.48), 55)


# ---------------------------------------------------------------- small metal things
def build_yedek():
    begin()
    brass = mat3("yedek_pirinc", brushed_metal("yedek_pirinc", (0.64, 0.48, 0.24), 441, dirt=0.5, size=256))
    nick = pbr("yedek_halka", (0.70, 0.70, 0.70), rough=0.3, metal=1.0)
    k = at(flat_key("Anahtar", 0.036, 0.0125, brass, 7), 0, 0.006, 0.0014)
    R = 0.012
    ring = finish(sweep("Halka", [(math.cos(a) * R, 0.018 + math.sin(a) * R, 0.0018) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], 0.0009, 8, closed=True), nick)
    tag = at(rot(box("Kunye", (0.020, 0.038, 0.0016), (0, 0, 0), 0.003), 24, "Z"), -0.010, 0.046, 0.0014)
    finish(tag, pbr("kunye", (0.50, 0.10, 0.08), rough=0.45))
    export([join([k, ring, tag], "Yedek")], "yedek_anahtar_bashekim.glb")
    preview("yedek", (0, 0.012, 0), (0.04, -0.12, 0.17), 70)


def build_para():
    """Plain worn silver coin: milled edge, raised rim, a numeral. No country, portrait or date (the reference shows a US dollar)."""
    begin()
    m = mat3("para", brushed_metal("para", (0.58, 0.57, 0.54), 451, dirt=0.25, size=256))
    c = lathe("p", [(0, 0), (0.0125, 0), (0.0131, 0.0003), (0.0131, 0.0019), (0.0125, 0.0022), (0.0116, 0.0021), (0.0113, 0.0017), (0, 0.0017)], 72, "Z")
    for i, v in enumerate(c.data.vertices):
        q = math.hypot(v.co.x, v.co.y)
        if q > 0.0130 and i % 2:
            v.co.x *= 0.985; v.co.y *= 0.985
    P = [finish(c, m, 30, cube=40), label("1", 0.0135, (0, 0, 0.0018), pbr("para_rakam", (0.20, 0.19, 0.18), rough=0.6, metal=0.8))]
    for k in range(24):
        a = 2 * math.pi * k / 24
        P.append(finish(cyl("n", 0.00042, 0.0016, 0.0020, math.cos(a) * 0.0102, math.sin(a) * 0.0102, 8), m))
    export([join(P, "Para")], "bozuk_para.glb")
    preview("para", (0, 0, 0), (0.0, -0.040, 0.055), 75, (560, 460))


def build_mandal():
    begin()
    st = mat3("mandal", brushed_metal("mandal", (0.74, 0.74, 0.72), 461, dirt=0.35, size=256))
    P = [finish(box("plaka", (0.026, 0.004, 0.080), (0, -0.002, 0), 0.0015), st, cube=20), finish(box("yuva", (0.016, 0.014, 0.030), (0.0, -0.010, 0.0), 0.002), st, cube=20)]
    P.append(finish(cyl("v1", 0.0042, 0.003, 0.0055, 0, -0.031, 20, "Y"), st, cube=40))
    kol = finish(join([cyl("mil", 0.0060, 0.014, 0.022, 0, 0.0, 24, "Y"), at(rot(box("kol", (0.060, 0.006, 0.011), (0.026, 0, 0), 0.002), 12, "Y"), 0, -0.021, 0)], "Kol"), st, cube=20)
    sc = cyl("Vida", 0.0046, 0.003, 0.0075, 0, 0.0, 24, "Y")
    boolean(sc, box("y", (0.0012, 0.004, 0.02), (0, -0.0085, 0)))
    finish(sc, st, cube=40)
    sc.location = (0, 0, 0.031)
    export([join(P, "Mandal"), kol, sc], "mandal_vida.glb")
    preview("mandal", (0.01, 0, 0), (-0.12, -0.24, 0.06), 65, (560, 560))


def build_bardak():
    begin()
    pap = pbr("kagit", (0.88, 0.88, 0.86), rough=0.9, double=True)
    c = lathe("b", [(0, 0.001), (0.0150, 0.001), (0.0225, 0.0265), (0.0240, 0.0280), (0.0232, 0.0288), (0.0215, 0.0270), (0.0142, 0.0022), (0, 0.0022)], 72, "Z")
    for i, v in enumerate(c.data.vertices):                                     # pleats
        q = math.hypot(v.co.x, v.co.y)
        if q > 0.014:
            k = 1 + 0.018 * (1 if int(round(math.atan2(v.co.y, v.co.x) / (2 * math.pi / 72))) % 3 else -1) * min(1, v.co.z / 0.010)
            v.co.x *= k; v.co.y *= k
    P = [finish(c, pap, 12)]
    pill = pbr("hap", (0.93, 0.92, 0.89), rough=0.5)
    for x, y, a in ((-0.005, 0.002, 12), (0.006, -0.003, -8)):
        h = lathe("h", [(0, 0), (0.0040, 0.0002), (0.0046, 0.0009), (0.0046, 0.0024), (0.0040, 0.0031), (0, 0.0033)], 24, "Z")
        P.append(finish(at(rot(h, a, "X"), x, y, 0.0030), pill))
    export([join(P, "Bardak")], "kagit_bardak.glb")
    preview("bardak", (0, 0, 0.012), (0.04, -0.11, 0.09), 65, (560, 460))
    begin()
    cup = finish(lathe("Bardak", [(0, 0.0012), (0.0235, 0.0012), (0.0245, 0.004), (0.0285, 0.030), (0.0292, 0.031), (0.0330, 0.0870), (0.0355, 0.0885), (0.0352, 0.0900), (0.0322, 0.0885), (0.0283, 0.0320), (0.0236, 0.0055), (0, 0.0030)], 40, "Z"), pbr("plastik", (0.90, 0.90, 0.90), rough=0.35))
    su = finish(cyl("Su", 0.0315, 0.0715, 0.0720, seg=36), glass("su", 0.35, (0.75, 0.85, 0.90)))
    export([cup, su], "plastik_bardak_final.glb")


# ---------------------------------------------------------------- furniture
def build_cekmeceli():
    """Wooden drawer unit of Nuray's room (wood and cup pulls as on the HOCAM_DEFTERI photo). Drawers 'Ust' and 'Alt' slide to -Y."""
    begin()
    w = wood("cekmece_ahsap", (0.33, 0.175, 0.085), 471)
    w2 = wood("cekmece_ic", (0.46, 0.32, 0.19), 472, 512)
    br = mat3("kulp", brushed_metal("kulp", (0.40, 0.31, 0.18), 473, dirt=0.9, size=256))
    W, D, H = 0.52, 0.45, 0.70
    P = [finish(box("ust", (W + 0.03, D + 0.03, 0.024), (0, 0, H - 0.012), 0.004), w, cube=2), finish(box("alt", (W, D, 0.018), (0, 0, 0.075)), w, cube=2), finish(box("arka", (W, 0.010, H - 0.10), (0, D / 2 - 0.005, 0.37)), w, cube=2), finish(box("ara", (W - 0.03, D - 0.02, 0.018), (0, 0, 0.375)), w, cube=2)]
    for s in (-1, 1):
        P.append(finish(box("yan", (0.018, D, H - 0.09), (s * (W / 2 - 0.009), 0, 0.371)), w, cube=2))
        for t in (-1, 1):
            P.append(finish(box("ayak", (0.040, 0.040, 0.070), (s * (W / 2 - 0.025), t * (D / 2 - 0.025), 0.035), 0.003), w, cube=2))
    out = [join(P, "Govde")]
    for nm, z0, z1 in (("Ust", 0.388, 0.672), ("Alt", 0.088, 0.362)):
        h = z1 - z0
        f = -D / 2
        d = [finish(box("on", (W - 0.044, 0.020, h), (0, f + 0.008, (z0 + z1) / 2), 0.004), w, cube=2), finish(box("taban", (W - 0.060, D - 0.05, 0.008), (0, 0.0, z0 + 0.050)), w2, cube=2), finish(box("ark", (W - 0.060, 0.010, 0.13), (0, D / 2 - 0.030, z0 + 0.11)), w2, cube=2)]
        for s in (-1, 1):
            d.append(finish(box("y", (0.010, D - 0.05, 0.13), (s * (W / 2 - 0.035), 0, z0 + 0.11)), w2, cube=2))
        zc = (z0 + z1) / 2
        cup = join([sweep("kulp", [(-0.045, f - 0.002, zc), (-0.040, f - 0.026, zc), (0.040, f - 0.026, zc), (0.045, f - 0.002, zc)], 0.0055, 12), box("p", (0.118, 0.003, 0.026), (0, f - 0.0030, zc), 0.001)], "kulp")
        d.append(finish(cup, br, 50, cube=20))
        d = join(d, nm)
        out.append(d)
    export(out, "cekmeceli_dolap.glb")
    out[2].location.y -= 0.28
    preview("cekmeceli", (0, 0, 0.36), (-0.75, -1.45, 0.95), 50, (640, 640))


def build_gardirop():
    """Plywood wardrobe (ref DOLAP_ARKA_TAHTA): left-hinged door node 'Kapi', loose back board node 'ArkaTahta', shelf, rail."""
    begin()
    w = wood("kontrplak", (0.66, 0.55, 0.39), 481, fr=110, k=0.09)
    w2 = wood("arka_tahta", (0.48, 0.28, 0.15), 482, fr=90, k=0.14)
    st = pbr("aski", (0.55, 0.55, 0.56), rough=0.35, metal=1.0)
    W, D, H = 0.70, 0.52, 1.90
    P = [finish(box("yan", (0.018, D, H), (s * (W / 2 - 0.009), 0, H / 2), 0.001), w, cube=1.2) for s in (-1, 1)]
    for z in (0.045, 1.55, H - 0.009):
        P.append(finish(box("raf", (W - 0.036, D - 0.02, 0.018), (0, 0, z)), w, cube=1.2))
    P.append(finish(box("baza", (W - 0.036, 0.018, 0.045), (0, -D / 2 + 0.03, 0.022)), w, cube=1.2))
    P.append(finish(sweep("aski", [(-W / 2 + 0.018, 0, 1.47), (W / 2 - 0.018, 0, 1.47)], 0.0125, 14), st))
    bt = finish(box("ArkaTahta", (W - 0.036, 0.006, H - 0.07), (0, D / 2 - 0.006, H / 2 + 0.02)), w2, cube=1.1)
    dr = [finish(box("k", (W - 0.004, 0.018, H - 0.05), (0, -D / 2 - 0.010, H / 2 + 0.02), 0.002), w, cube=1.2), finish(cyl("top", 0.014, 0.0, 0.030, W / 2 - 0.05, 1.0, 20, "Y"), st)]
    at(dr[1], 0, -D / 2 - 0.018, 0)
    for z in (0.25, 1.0, 1.72):
        P.append(finish(box("mentese", (0.05, 0.05, 0.05), (-W / 2 + 0.035, -D / 2 + 0.03, z), 0.004), st))
    dr = join(dr, "Kapi")
    set_origin(dr, (-W / 2, -D / 2 - 0.001, 0))
    export([join(P, "Govde"), bt, dr], "dolap_arka_tahta.glb")
    dr.rotation_euler = (0, 0, math.radians(-105))
    preview("gardirop", (0, 0, 0.95), (1.5, -3.2, 1.5), 50, (560, 760))


def build_dolap_s():
    begin()
    g = mat3("dolap_s", painted_metal("dolap_s", (0.33, 0.36, 0.36), 0.12, 491, 1024))
    st = pbr("kol", (0.50, 0.50, 0.50), rough=0.35, metal=1.0)
    W, D, H = 0.46, 0.50, 1.85
    f = -D / 2
    P = [finish(box("g", (W, D, H), (0, 0, H / 2), 0.004), g, cube=1.3), finish(box("kapi", (W - 0.050, 0.014, H - 0.10), (0, f - 0.004, H / 2), 0.004), g, cube=1.3)]
    for k in range(5):
        P.append(finish(box("izgara", (0.16, 0.004, 0.006), (0, f - 0.012, H - 0.16 - k * 0.022), 0.001), pbr("yarik", (0.03, 0.03, 0.03), rough=0.9)))
    P.append(finish(box("plaka", (0.030, 0.006, 0.110), (W / 2 - 0.060, f - 0.013, 0.98), 0.002), st))
    P.append(finish(sweep("kol", [(W / 2 - 0.060, f - 0.014, 1.005), (W / 2 - 0.060, f - 0.040, 1.005), (W / 2 - 0.060, f - 0.042, 0.930)], 0.0070, 10), st))
    P.append(finish(cyl("kilit", 0.0085, 0.012, 0.022, W / 2 - 0.060, 0.955, 20, "Y"), st))
    at(P[-1], 0, f, 0)
    e = at(rot(sheet("e", 0.190, 0.098, doc("safak_etiket.jpg"), seed=492, curl=0.0008), 90, "X"), -0.02, f - 0.0125, 1.46)
    n = at(rot(rot(sheet("n", 0.120, 0.074, doc("safak_not.jpg"), seed=493, curl=0.0020), 2.0, "Z"), 90, "X"), -0.03, f - 0.0125, 1.32)
    tape = pbr("bant", (0.80, 0.74, 0.52), rough=0.3)
    tape.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.5
    tape.surface_render_method = "BLENDED"
    for x, z, a in ((-0.115, 1.508, 40), (0.075, 1.508, -40), (-0.115, 1.412, -40), (0.075, 1.412, 40)):
        P.append(finish(at(rot(box("b", (0.040, 0.0004, 0.014)), a, "Y"), x, f - 0.0146, z), tape))
    export([join(P + [e, n], "Dolap")], "dolap_s.glb")
    preview("dolap_s", (0, 0, 0.95), (-0.9, -3.0, 1.4), 50, (480, 760))
    shot(os.path.join(PREV, "q_dolap_s_y.png"), (-0.02, f, 1.40), (-0.05, f - 0.6, 1.42), 60, (640, 560))


def build_sk9():
    begin()
    wh = mat3("sk9_govde", aged_plastic("sk9_govde", (0.84, 0.855, 0.855), 501, 512))
    gr = pbr("sk9_gri", (0.34, 0.36, 0.37), rough=0.5)
    st = pbr("sk9_celik", (0.66, 0.67, 0.68), rough=0.3, metal=1.0)
    W, D, H = 0.90, 0.70, 1.80
    f = -D / 2
    P = [finish(box("g", (W, D, H - 0.06), (0, 0, H / 2 + 0.03), 0.012, 3), wh, cube=1.6), finish(box("kapi", (W - 0.02, 0.045, 1.38), (0, f - 0.020, 0.90), 0.012, 3), wh, cube=1.6), finish(box("fitil", (W - 0.03, 0.010, 1.40), (0, f + 0.002, 0.90)), gr),
         finish(box("panel", (W - 0.04, 0.012, 0.140), (0, f - 0.006, 1.69), 0.004), gr), finish(box("ekran", (0.120, 0.004, 0.050), (0.24, f - 0.013, 1.69), 0.002), pbr("sk9_ekran", (0.01, 0.03, 0.03), rough=0.1)), finish(box("izgara", (W - 0.08, 0.010, 0.09), (0, f - 0.002, 0.13), 0.003), gr)]
    for k in range(6):
        P.append(finish(box("y", (W - 0.14, 0.006, 0.005), (0, f - 0.008, 0.098 + k * 0.013)), pbr("yarik", (0.03, 0.03, 0.03), rough=0.9)))
    P.append(finish(sweep("kol", [(0.38, f - 0.040, 1.16), (0.38, f - 0.085, 1.14), (0.38, f - 0.085, 0.74), (0.38, f - 0.040, 0.72)], 0.0115, 12), st))
    for x in (-0.36, 0.36):
        for y in (-0.26, 0.26):
            P.append(finish(cyl("ayak", 0.022, 0, 0.065, x, y), gr))
    P.append(finish(box("et", (0.230, 0.0010, 0.090), (-0.10, f - 0.0430, 1.38)), pbr("sk9_etiket", (0.90, 0.90, 0.88), rough=0.8)))
    P.append(label("SK-9", 0.066, (-0.10, f - 0.0437, 1.38), pbr("sk9_yazi", (0.05, 0.10, 0.24), rough=0.8), WALL))
    export([join(P, "SK9")], "sogutucu_sk9.glb")
    preview("sk9", (0, 0, 0.9), (-1.2, -3.2, 1.4), 50, (520, 760))


def build_pano():
    """New grey steel door, 210 x 90 cm, in a fresh frame; sign and new lock (C2 10.5). Wall plane y = 0, hinge left."""
    begin()
    g = mat3("pano_kapi", aged_plastic("pano_kapi", (0.46, 0.49, 0.50), 511, 1024))
    st = pbr("pano_celik", (0.72, 0.73, 0.74), rough=0.25, metal=1.0)
    P = [finish(box("kanat", (0.90, 0.040, 2.10), (0, -0.020, 1.05), 0.003), g, cube=1.0)]
    for x in (-0.48, 0.48):
        P.append(finish(box("kasa", (0.06, 0.060, 2.16), (x, -0.030, 1.08), 0.003), g, cube=1.0))
    P.append(finish(box("kasa", (1.02, 0.060, 0.06), (0, -0.030, 2.13), 0.003), g, cube=1.0))
    P += [finish(box("kilit", (0.055, 0.016, 0.230), (0.385, -0.048, 1.02), 0.004), st), finish(sweep("kol", [(0.385, -0.055, 1.07), (0.385, -0.095, 1.07), (0.270, -0.098, 1.07)], 0.0095, 12), st), finish(at(cyl("sil", 0.0105, 0.0, 0.008, 0.385, 0.965, 24, "Y"), 0, -0.055, 0), st)]
    for z in (0.25, 1.05, 1.85):
        P.append(finish(cyl("mentese", 0.009, z - 0.05, z + 0.05, -0.455, -0.045), st))
    P.append(finish(box("lev", (0.420, 0.003, 0.130), (0, -0.0415, 1.56), 0.001), pbr("levha", (0.93, 0.78, 0.10), rough=0.5)))
    k = INK()
    P += [label("ELEKTRİK PANOSU", 0.036, (0, -0.0434, 1.583), k, WALL), label("Yetkili Personel", 0.030, (0, -0.0434, 1.530), k, WALL)]
    export([join(P, "PanoKapi")], "pano_kapi_yeni.glb")
    preview("pano", (0, 0, 1.05), (-1.0, -3.4, 1.4), 50, (520, 760))
    begin()
    b = [finish(box("g", (0.090, 0.026, 0.150), (0, -0.013, 0), 0.006, 3), pbr("tus_govde", (0.10, 0.105, 0.11), rough=0.5)), finish(box("c", (0.076, 0.004, 0.030), (0, -0.0265, 0.052), 0.001), pbr("tus_cam", (0.01, 0.015, 0.015), rough=0.1))]
    out = [join(b, "Govde")]
    for i, (nm, c) in enumerate((("sari", (0.86, 0.66, 0.06)), ("yesil", (0.10, 0.50, 0.20)), ("mavi", (0.08, 0.24, 0.62)), ("kirmizi", (0.66, 0.06, 0.05)))):
        o = finish(box("Tus_" + nm, (0.030, 0.010, 0.030), (0, 0, 0), 0.004, 3), pbr("tus_" + nm, c, rough=0.4))
        o.location = ((-1) ** (i + 1) * 0.019, -0.029, 0.008 - 0.042 * (i // 2))
        out.append(o)
    export(out, "tustakim_4renk.glb")
    preview("tustakim", (0, 0, 0), (-0.12, -0.34, 0.08), 60, (420, 560))


def build_fotokopi():
    """Office copier of the archive (no reference folder: shape is a production choice). Lid node 'Kapak', light bar node 'Isik'."""
    begin()
    wh = mat3("fk_govde", aged_plastic("fk_govde", (0.74, 0.74, 0.71), 521, 512))
    gr = mat3("fk_gri", aged_plastic("fk_gri", (0.30, 0.31, 0.33), 522, 256))
    W, D = 0.62, 0.60
    f = -D / 2
    P = [finish(box("g", (W, D, 0.80), (0, 0, 0.45), 0.012, 3), wh, cube=2), finish(box("baza", (W - 0.04, D - 0.04, 0.05), (0, 0, 0.030)), gr), finish(box("ust", (W + 0.02, D + 0.02, 0.055), (0, 0, 0.875), 0.010, 3), gr, cube=2),
         finish(box("Cam", (0.44, 0.33, 0.003), (-0.05, 0.03, 0.9030)), pbr("fk_cam", (0.03, 0.05, 0.05), rough=0.05))]
    for z in (0.16, 0.34, 0.52):
        P.append(finish(box("cek", (W - 0.05, 0.016, 0.155), (0, f - 0.004, z), 0.005), wh, cube=2))
        P.append(finish(box("tut", (0.16, 0.006, 0.024), (0, f - 0.012, z + 0.045), 0.003), gr))
    P.append(finish(box("cikis", (0.06, 0.34, 0.10), (W / 2 - 0.02, 0, 0.72)), pbr("yarik", (0.02, 0.02, 0.02), rough=0.9)))
    P.append(finish(box("tepsi", (0.24, 0.32, 0.008), (W / 2 + 0.11, 0, 0.690), 0.003), gr))
    P.append(finish(at(rot(box("pan", (0.50, 0.10, 0.018), (0, 0, 0), 0.006), 18, "X"), 0, f - 0.045, 0.892), gr))
    P.append(finish(at(rot(box("ekr", (0.10, 0.055, 0.004)), 18, "X"), -0.12, f - 0.048, 0.903), pbr("fk_ekran", (0.10, 0.30, 0.28), rough=0.2)))
    for i in range(8):
        P.append(finish(at(rot(box("t", (0.014, 0.012, 0.005), (0, 0, 0), 0.002), 18, "X"), 0.02 + 0.022 * (i % 4), f - 0.038 - 0.020 * (i // 4), 0.906 - 0.006 * (i // 4)), wh))
    P.append(finish(at(rot(box("t", (0.026, 0.026, 0.006), (0, 0, 0), 0.006), 18, "X"), 0.160, f - 0.048, 0.904), pbr("fk_yesil", (0.08, 0.50, 0.20), rough=0.4)))
    ls = pbr("fk_isik", (0.75, 1.0, 0.95), rough=0.3)
    bs = ls.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (0.70, 1.0, 0.92, 1)
    bs.inputs["Emission Strength"].default_value = 4.0
    lg = finish(box("Isik", (0.018, 0.32, 0.002), (0, 0, 0)), ls)
    lg.location = (-0.25, 0.03, 0.9052)
    lid = finish(box("Kapak", (0.56, 0.44, 0.030), (0, -0.22, 0.015), 0.008, 3), wh, cube=2)
    lid.location = (-0.02, 0.24, 0.906)
    export([join(P, "Govde"), lg, lid], "fotokopi.glb")
    lid.rotation_euler = (math.radians(-62), 0, 0)
    preview("fotokopi", (0, 0, 0.5), (-1.0, -2.0, 1.55), 50, (600, 640))


ALL3 = {"hocam": build_hocam, "mutfak": build_mutfak, "sila": build_sila, "gunluk": build_gunluk, "postit": build_postit, "bos": build_bos, "taburcu": build_taburcu, "butce": build_butce, "emir": build_emir, "kart": build_kart,
        "kapak": build_kapak, "ss0534": build_ss0534, "klasor": build_klasor, "kopru": build_bridge, "efsane": build_efsane, "cerceve": build_cerceve, "tepsi": build_tepsi, "yedek": build_yedek, "para": build_para, "mandal": build_mandal,
        "bardak": build_bardak, "cekmeceli": build_cekmeceli, "gardirop": build_gardirop, "dolap_s": build_dolap_s, "sk9": build_sk9, "pano": build_pano, "fotokopi": build_fotokopi}
for n in (_b[2].split(",") if len(_b) > 2 else ALL3):
    if n in ALL3:
        ALL3[n]()
