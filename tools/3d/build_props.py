"""Builds the hero props as GLB (Blender 4.5). All geometry/textures are original.

blender -b --python tools/3d/build_props.py -- <out_dir> [preview_dir]

Blender axes: object front looks to -Y, up is +Z (=> +Z / +Y in Godot). Units: metres.
Pivots: cabinet = floor centre, door/button nodes = their own hinge/centre, wall phone = wall plane centre,
handset = centre of its grip, key = hole of the bow, papers = centre of the sheet,
clock and fire board = wall plane centre, index cards = centre of the card.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ss_common import *

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
PREV = argv[1] if len(argv) > 1 else None
TEX = os.path.join(PREV or OUT, "_tex_props")
rng = np.random.default_rng(216)


# ------------------------------------------------------------------ mesh helpers
def finish(o, mat, smooth_angle=35, cube=None):
    if cube:
        cube_uv(o, cube)
    set_mat(o, mat)
    select_only(o)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return o


def cube_uv(o, scale):
    """Box projection, scale = repeats per metre."""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (c[a] * scale + 0.37 * ax, c[b] * scale)


def box(name, size, loc=(0, 0, 0), bevel=0.0, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, profile=0.6, affect="EDGES")
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def lathe(name, prof, seg=32, axis="Y", loc=(0, 0, 0)):
    """Revolve [(radius, height)] around an axis; height goes towards -axis for Y (to the viewer)."""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < 1e-6:
            p = (0, 0, h) if axis == "Z" else (0, -h, 0)
            rings.append([bm.verts.new(p)])
            continue
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            c, s = math.cos(a) * r, math.sin(a) * r
            ring.append(bm.verts.new((c, s, h) if axis == "Z" else (c, -h, s)))
        rings.append(ring)
    for A, C in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            q = [A[k % len(A)], A[j % len(A)], C[j % len(C)], C[k % len(C)]]
            q = list(dict.fromkeys(q))
            if len(q) >= 3:
                bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def sweep(name, pts, radius, seg=8, closed=False, flat=1.0, up=(0, 0, 1)):
    """Tube along a polyline."""
    P = [Vector(p) for p in pts]
    n = len(P)
    bm = bmesh.new()
    rings = []
    prev = None
    for i, p in enumerate(P):
        a = P[(i - 1) % n] if closed or i else P[0]
        b = P[(i + 1) % n] if closed or i < n - 1 else P[-1]
        t = (b - a).normalized()
        if prev is None:
            s = t.cross(Vector(up))
            s = s.normalized() if s.length > 1e-4 else t.orthogonal().normalized()
        else:
            s = (prev - t * prev.dot(t)).normalized()
        prev = s
        u = t.cross(s)
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        rings.append([bm.verts.new(p + s * math.cos(2 * math.pi * k / seg) * r + u * math.sin(2 * math.pi * k / seg) * r * flat) for k in range(seg)])
    for i in range(n if closed else n - 1):
        A, C = rings[i], rings[(i + 1) % n]
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((A[k], A[j], C[j], C[k]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def join(objs, name):
    select_only(*objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN")
    m.object = cutter
    m.operation = op
    m.solver = "EXACT"
    select_only(o)
    bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cutter, do_unlink=True)


def set_origin(o, at):
    at = Vector(at)
    o.data.transform(Matrix.Translation(-at))
    o.location = at


def parent(o, p):
    o.parent = p
    o.location = Vector(o.location) - Vector(p.matrix_world.translation if p.parent is None else p.location)


def text_mesh(name, s, size, loc, rot=(math.radians(90), 0, 0), extrude=0.0003, align="CENTER", ttf="arialbd.ttf"):
    """Real geometry text (Turkish glyphs come from the font, never from a reference picture)."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.font = bpy.data.fonts.load("C:\\Windows\\Fonts\\" + ttf, check_existing=True)
    cu.body = s
    cu.size = size
    cu.extrude = extrude
    cu.resolution_u = 3
    cu.align_x = align
    cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    select_only(o)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return bpy.context.active_object


# ------------------------------------------------------------------ textures
def painted_metal(name, paint, wear, seed, size=1024):
    """Old green-grey enamel: scratches, chips down to primer/steel, stains. Returns color, orm, normal."""
    r = np.random.default_rng(seed)
    big, mid, fine = value_noise(size, 4, r, 5), value_noise(size, 16, r, 5), value_noise(size, 128, r, 3)
    col = np.array(paint, np.float32) * (0.86 + 0.22 * big + 0.10 * (fine - 0.5))[..., None]
    stain = np.clip((mid - 0.56) * 5, 0, 1)[..., None] * 0.30
    col = col * (1 - stain) + stain * np.array([0.30, 0.27, 0.20], np.float32)
    chip = np.clip((value_noise(size, 10, r, 6) - (0.775 - 0.05 * wear)) * 40, 0, 1)
    edge = np.clip(blur2(chip, 3) * 2.2, 0, 1) - chip * 0.4
    scr = np.zeros((size, size), np.float32)
    for _ in range(int(60 + 110 * wear)):
        x, y, a, L = r.random() * size, r.random() * size, r.normal(0.2, 0.7), r.uniform(20, 190)
        t = np.linspace(0, L, int(L * 1.5))
        scr[(y + np.sin(a) * t).astype(int) % size, (x + np.cos(a) * t).astype(int) % size] = r.uniform(0.25, 0.8)
    rust = np.array([0.25, 0.155, 0.105], np.float32) * (0.7 + 0.7 * fine)[..., None]
    steel = np.array([0.36, 0.35, 0.33], np.float32) * (0.8 + 0.4 * fine)[..., None]
    core = np.where((mid > 0.5)[..., None], steel, rust)
    col = col * (1 - np.clip(edge, 0, 1)[..., None] * 0.45)
    col = col * (1 - chip[..., None]) + core * chip[..., None]
    col = col * (1 - 0.45 * scr[..., None]) + 0.45 * scr[..., None] * np.array([0.62, 0.63, 0.60], np.float32)
    rough = np.clip(0.46 + 0.22 * (fine - 0.5) + 0.18 * stain[..., 0] + 0.25 * chip + 0.10 * wear, 0, 1)
    metal = chip * (mid > 0.5) * 0.8
    orm = np.stack([np.ones_like(rough), rough, metal], 2)
    n = normal_from_height(-chip * 1.2 - scr * 0.25 + fine * 0.25 + mid * 1.2, 0.9)
    return (to_image(name, col, TEX), to_image(name + "_orm", orm, TEX, noncolor=True), to_image(name + "_n", n, TEX, noncolor=True))


def blur2(a, r):
    for ax in (0, 1):
        a = sum(np.roll(a, i, ax) for i in range(-r, r + 1)) / (2 * r + 1)
    return a


def brushed_metal(name, base, seed, dirt=0.35, size=512, metal=1.0):
    r = np.random.default_rng(seed)
    st = np.repeat(r.random((size, 32)).astype(np.float32), size // 32, axis=1)
    for _ in range(3):
        st = sum(np.roll(st, i, 1) for i in range(-14, 15)) / 29
    st = (st - st.min()) / (st.max() - st.min())
    big, fine = value_noise(size, 5, r, 5), value_noise(size, 64, r, 3)
    d = np.clip((big - 0.45) * 3, 0, 1) * dirt
    col = np.array(base, np.float32) * (0.82 + 0.18 * st + 0.16 * (fine - 0.5))[..., None]
    col = col * (1 - d[..., None]) + d[..., None] * np.array(base, np.float32) * np.array([0.52, 0.44, 0.34], np.float32)
    orm = np.stack([np.ones_like(st), np.clip(0.30 + 0.16 * st + 0.35 * d + 0.12 * fine, 0, 1), metal * np.clip(1.0 - d * 0.35, 0, 1)], 2)
    n = normal_from_height(st * 0.4 + fine * 0.5, 0.5)
    return (to_image(name, col, TEX), to_image(name + "_orm", orm, TEX, noncolor=True), to_image(name + "_n", n, TEX, noncolor=True))


def aged_plastic(name, base, seed, size=512):
    r = np.random.default_rng(seed)
    big, fine = value_noise(size, 4, r, 5), value_noise(size, 128, r, 2)
    col = np.array(base, np.float32) * (0.90 + 0.15 * big + 0.05 * (fine - 0.5))[..., None]
    sp = np.clip((value_noise(size, 40, r, 3) - 0.82) * 14, 0, 1)[..., None] * 0.18
    col = col * (1 - sp) + sp * np.array([0.30, 0.25, 0.18], np.float32)
    orm = np.stack([np.ones_like(big), 0.40 + 0.18 * big + 0.10 * fine, np.zeros_like(big)], 2)
    return (to_image(name, col, TEX), to_image(name + "_orm", orm, TEX, noncolor=True), to_image(name + "_n", normal_from_height(fine, 0.35), TEX, noncolor=True))


def mat3(name, t, **kw):
    return pbr(name, img=t[0], orm=t[1], nrm=t[2], **kw)


# ------------------------------------------------------------------ export / preview
def export(objs, fn):
    bpy.ops.object.select_all(action="DESELECT")
    tris = 0
    for o in objs:
        o.select_set(True)
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    p = os.path.join(OUT, fn)
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False, export_image_format="AUTO", export_jpeg_quality=88)
    print("EXPORTED", fn, tris, "tris", round(os.path.getsize(p) / 1e6, 2), "MB")


def begin():
    reset()


os.makedirs(OUT, exist_ok=True)


# ================================================================== OBJ_DOLAP_PLAKA_3DUGME
def tri_pts(r):
    return [(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r) for a in (90, 210, 330)]


def symbol_cutter(kind, y0, depth, w=0.0075):
    """Raised symbol (prism) for one button cap, centred on x/z, starts at y0 and goes +Y."""
    bm = bmesh.new()
    def prism(outer, inner=None):
        for loop in ([outer] if inner is None else [outer, inner]):
            pass
        if inner is None:
            a = [bm.verts.new((x, y0, z)) for x, z in outer]
            b = [bm.verts.new((x, y0 + depth, z)) for x, z in outer]
            bm.faces.new(a)
            bm.faces.new(b[::-1])
            for i in range(len(a)):
                j = (i + 1) % len(a)
                bm.faces.new((a[j], a[i], b[i], b[j]))
        else:
            n = len(outer)
            V = [[bm.verts.new((x, y, z)) for x, z in lp] for y in (y0, y0 + depth) for lp in (outer, inner)]
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((V[0][i], V[0][j], V[1][j], V[1][i]))
                bm.faces.new((V[2][j], V[2][i], V[3][i], V[3][j]))
                bm.faces.new((V[0][j], V[0][i], V[2][i], V[2][j]))
                bm.faces.new((V[1][i], V[1][j], V[3][j], V[3][i]))
    if kind == "ring":
        c = [(math.cos(2 * math.pi * k / 32), math.sin(2 * math.pi * k / 32)) for k in range(32)]
        prism([(x * 0.036, z * 0.036) for x, z in c], [(x * (0.036 - w), z * (0.036 - w)) for x, z in c])
    elif kind == "tri":
        prism([(x, z - 0.006) for x, z in tri_pts(0.043)], [(x, z - 0.006) for x, z in tri_pts(0.043 - 2 * w)])
    else:
        prism([(-0.036, -w / 2), (0.036, -w / 2), (0.036, w / 2), (-0.036, w / 2)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("cut")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("cut", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def build_cabinet():
    """Keeps the gameplay footprint of the box cabinet: 1.2 x 1.94 x 0.6 m, hinge on the left, plate at z=1.35."""
    begin()
    paint = mat3("dolap_boya", painted_metal("dolap_boya", (0.40, 0.43, 0.385), 0.55, 9))
    steel = mat3("dolap_celik", brushed_metal("dolap_celik", (0.62, 0.60, 0.55), 3))
    dark = mat3("dugme_metal", brushed_metal("dugme_metal", (0.40, 0.385, 0.36), 4, dirt=0.5))
    relief = mat3("kabartma", brushed_metal("kabartma", (0.80, 0.74, 0.60), 6, dirt=0.25, size=256))
    rubbed = mat3("asinmis", brushed_metal("asinmis", (0.50, 0.485, 0.455), 8, dirt=0.5, size=256))
    inner = pbr("dolap_ic", (0.16, 0.175, 0.16), rough=0.8)
    W, H, D = 1.2, 1.94, 0.60
    body = [box("a", (0.035, D, H - 0.08), (s * (W / 2 - 0.0175), 0, H / 2 + 0.04), 0.004) for s in (-1, 1)]
    body += [box("t", (W, D, 0.04), (0, 0, H - 0.02), 0.006), box("b", (W, D, 0.05), (0, 0, 0.105), 0.004),
             box("k", (W - 0.02, 0.02, H - 0.12), (0, D / 2 - 0.012, H / 2 + 0.04), 0.002)]
    body += [box("top", (W + 0.03, D + 0.02, 0.018), (0, 0, H + 0.004), 0.006)]
    body += [box("leg", (0.05, 0.05, 0.085), (x * (W / 2 - 0.05), y * (D / 2 - 0.05), 0.0425), 0.004) for x in (-1, 1) for y in (-1, 1)]
    body += [box("lip", (W - 0.07, 0.02, 0.03), (0, -D / 2 + 0.03, H - 0.055), 0.003)]
    for o in body:
        finish(o, paint, cube=1.1)
    sh = [finish(box("s", (W - 0.075, D - 0.06, 0.022), (0, 0.005, z), 0.004), inner, cube=1.1) for z in (0.55, 1.0, 1.45)]
    rail = [finish(box("r", (0.012, 0.02, H - 0.2), (s * (W / 2 - 0.045), y, H / 2 + 0.03), 0.001), steel, cube=4) for s in (-1, 1) for y in (-0.2, 0.2)]
    govde = join(body + sh + rail, "Dolap_Govde")

    # door: origin on the hinge line (left edge, front face of the body)
    hx, hy = -W / 2, -D / 2
    dt = 0.026
    yf = hy - 0.004 - dt                                   # outer face
    door = [box("d", (W - 0.012, dt, H - 0.17), (0, hy - 0.004 - dt / 2, H / 2 + 0.045), 0.006, 3)]
    # pressed frame + recessed lower field with ventilation louvres
    z0, z1 = 0.20, 1.02
    for (sx, sz, x, z) in ((W - 0.16, 0.022, 0, z1), (W - 0.16, 0.022, 0, z0), (0.022, z1 - z0, -W / 2 + 0.09, (z0 + z1) / 2), (0.022, z1 - z0, W / 2 - 0.09, (z0 + z1) / 2)):
        door.append(box("f", (sx + (0.022 if sx > sz else 0), 0.008, sz), (x, yf - 0.003, z), 0.0035))
    for i in range(6):
        l = box("lv", (0.34, 0.012, 0.016), (0, yf - 0.004, 0.36 + i * 0.042), 0.004)
        door.append(l)
    for o in door:
        finish(o, paint, cube=1.1)
    hard = []
    for z in (0.30, 1.0, 1.72):                             # hinges
        hard.append(finish(lathe("h", [(0, -0.05), (0.011, -0.05), (0.012, -0.047), (0.012, 0.047), (0.011, 0.05), (0, 0.05)], 16, "Z", (hx + 0.004, yf - 0.006, z)), steel, cube=6))
        hard.append(finish(box("hp", (0.06, 0.005, 0.085), (hx + 0.045, yf - 0.002, z), 0.0015), steel, cube=6))
        for q in (-0.026, 0.026):
            hard.append(finish(lathe("sc", [(0.006, 0), (0.006, 0.002), (0.004, 0.0035), (0, 0.004)], 12, "Y", (hx + 0.055, yf - 0.004, z + q)), steel, cube=20))
    # pull handle on the free edge
    hard.append(finish(sweep("pull", [(W / 2 - 0.075, yf, 1.13), (W / 2 - 0.075, yf - 0.034, 1.115), (W / 2 - 0.075, yf - 0.040, 1.06), (W / 2 - 0.075, yf - 0.034, 1.005), (W / 2 - 0.075, yf, 0.99)], 0.0075, 12, up=(1, 0, 0)), steel, cube=8))
    # label holder; the text itself is geometry
    lz = 1.70
    hard.append(finish(box("lh", (0.62, 0.006, 0.105), (0, yf - 0.002, lz), 0.002), steel, cube=4))
    card = finish(box("lc", (0.585, 0.003, 0.075), (0, yf - 0.0055, lz), 0.0006), pbr("etiket_kagit", (0.80, 0.76, 0.63), rough=0.85))
    txt = text_mesh("lt", "GECE SERVİS — ÇİZELGE", 0.042, (0, yf - 0.0072, lz - 0.001))
    set_mat(txt, pbr("etiket_yazi", (0.06, 0.055, 0.05), rough=0.8))
    hard += [card, txt]
    # button plate
    pz, pw, ph = 1.35, 0.95, 0.36
    pl = box("pl", (pw, 0.008, ph), (0, yf - 0.004, pz), 0.0025)
    finish(pl, steel, cube=1.6)
    hard.append(pl)
    for x in (-1, 1):
        for z in (-1, 1):
            c = (x * (pw / 2 - 0.035), yf - 0.008, pz + z * (ph / 2 - 0.035))
            s = lathe("scr", [(0.0135, 0), (0.0135, 0.002), (0.010, 0.0055), (0, 0.0065)], 20, "Y", c)
            cut = box("sl", (0.022, 0.004, 0.0028), (c[0], c[1] - 0.0065, c[2]))
            cut.data.transform(Matrix.Translation(c) @ Matrix.Rotation(rng.uniform(0, 3), 4, "Y") @ Matrix.Translation([-v for v in c]))
            boolean(s, cut)
            hard.append(finish(s, dark, cube=20))
    for x in (-0.3, 0.0, 0.3):                              # collars around the buttons
        hard.append(finish(lathe("col", [(0.092, 0), (0.096, 0.003), (0.096, 0.010), (0.090, 0.015), (0.083, 0.015), (0.083, 0.0)], 40, "Y", (x, yf - 0.008, pz)), dark, cube=6))
    kapak = join(door + hard, "Dolap_Kapak")
    set_origin(kapak, (hx, hy, 0))

    # three buttons, each with a crisp cap (Y0) and - for the outer two - a worn cap (Y1)
    out = [govde, kapak]
    prof = lambda worn: [(0.080, -0.010), (0.080, 0.022), (0.0775, 0.028), (0.072, 0.0315), (0.060, 0.0322 if worn else 0.031), (0, 0.0326 if worn else 0.031)]
    for i, (x, kind) in enumerate(((-0.3, "tri"), (0.0, "ring"), (0.3, "bar"))):
        for worn in ([False] if i == 1 else [False, True]):
            b = lathe("btn", prof(worn), 48, "Y")
            finish(b, dark, 28, cube=5)
            cap = symbol_cutter(kind, -0.0336, 0.0040)            # raised relief
            finish(cap, relief, 20, cube=12)
            if worn:                                        # only an unreadable trace of the symbol is left
                bpy.data.objects.remove(cap, do_unlink=True)
                rub = finish(lathe('rub', [(0.047, 0.0320), (0.043, 0.0331), (0, 0.0332)], 40, 'Y'), rubbed, cube=9)
                b = join([b, rub], 'b')
            else:
                b = join([b, cap], "b")
            nm = "Dugme_%d%s" % (i, "_Asinmis" if worn else "")
            b.name = b.data.name = nm
            b.location = (x, yf - 0.010, pz)
            b.parent = kapak
            b.location = Vector(b.location) - Vector(kapak.location)
            out.append(b)
    export(out, "dolap_plaka_3dugme.glb")
    if PREV:
        studio()
        for o in out:
            if o.name.endswith("_Asinmis"):
                o.hide_render = True
        shot(PREV + "/p_dolap.png", (0, 0, 0.95), (1.3, -3.6, 1.5), 45, (620, 800))
        shot(PREV + "/p_plaka.png", (0, -0.3, 1.45), (0.35, -1.6, 1.55), 50, (900, 620))
        for o in out:
            if o.name in ("Dugme_0", "Dugme_2"):
                o.hide_render = True
            if o.name.endswith("_Asinmis"):
                o.hide_render = False
        shot(PREV + "/p_plaka_y1.png", (0, -0.3, 1.45), (0.35, -1.6, 1.55), 50, (900, 620))


# ================================================================== OBJ_DUVAR_TELEFONU_KOSE
def handset():
    """Classic grip with two rounded cups. Local frame: grip centre = origin, long axis Z, cups face +Y, ear cup on top."""
    n = 26
    pts, rad = [], []
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        pts.append((0, -0.020 + 0.024 * abs(t) ** 3.0, t * 0.088))
        rad.append(0.0155 + 0.007 * abs(t) ** 4)
    parts = [sweep("g", pts, rad, 16, flat=0.80, up=(0, 1, 0))]
    for z in (0.082, -0.082):
        c = lathe("c", [(0, -0.016), (0.018, -0.016), (0.026, -0.011), (0.0285, -0.002), (0.0285, 0.010), (0.026, 0.016), (0.022, 0.018), (0.020, 0.0165), (0, 0.0165)], 28, "Y")
        c.data.transform(Matrix.Translation((0, 0.004, z)) @ Matrix.Rotation(math.pi, 4, "Z"))
        parts.append(c)
    return parts


def coil(name, a, b, sag, turns, r=0.0085, wire=0.0021):
    """Coiled cord hanging between two points."""
    A, C = Vector(a), Vector(b)
    pts = []
    N = turns * 9
    def cen(t):
        p = A.lerp(C, t)
        p.z -= sag * (1 - (2 * t - 1) ** 2) ** 0.75
        return p
    for i in range(N + 1):
        t = i / N
        c = cen(t)
        d = (cen(min(1, t + 0.01)) - cen(max(0, t - 0.01))).normalized()
        s = d.cross(Vector((0, 1, 0)))
        s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
        u = d.cross(s).normalized()
        e = min(1.0, t * 14, (1 - t) * 14)
        an = 2 * math.pi * turns * t
        pts.append(c + (s * math.cos(an) + u * math.sin(an)) * r * e)
    return sweep(name, pts, wire, 5)


def build_phone():
    begin()
    beige = mat3("telefon_plastik", aged_plastic("telefon_plastik", (0.78, 0.71, 0.565), 5))
    dark = pbr("telefon_koyu", (0.05, 0.045, 0.04), rough=0.6)
    paper = pbr("telefon_etiket", (0.86, 0.85, 0.80), rough=0.7)
    led = pbr("telefon_led", (0.35, 0.02, 0.02), rough=0.2)
    keyink = pbr("telefon_yazi", (0.07, 0.065, 0.06), rough=0.7)
    cop = pbr("telefon_bakir", (0.75, 0.40, 0.22), rough=0.35, metal=1.0)
    W, H, D = 0.18, 0.24, 0.050
    # body lies on the wall (y=0) and grows to -Y
    base = finish(box("b", (W, D, H), (0, -D / 2, 0), 0.012, 4), beige, cube=3)
    parts = [base, finish(box("bk", (W + 0.004, 0.012, H + 0.004), (0, -0.006, 0), 0.003), beige, cube=3)]
    yf = -D
    hx = -0.048                                            # handset column on the left, as in the reference
    for z in (0.082, -0.082):                              # cradle recesses
        parts.append(finish(lathe("cr", [(0.034, -0.001), (0.036, 0.004), (0.033, 0.006), (0.030, 0.002), (0, 0.001)], 32, "Y", (hx, yf, z)), beige, cube=6))
    parts.append(finish(box("hook", (0.030, 0.024, 0.018), (hx - 0.022, yf - 0.012, 0.050), 0.004, 3), beige, cube=6))
    for i in range(5):                                     # speaker holes
        for j in range(6):
            parts.append(finish(lathe("sp", [(0.0017, -0.0005), (0.0017, 0.0004), (0, 0.0004)], 8, "Y", (hx - 0.010 + i * 0.005, yf, 0.022 - j * 0.005)), dark))
    kx, kz = 0.040, 0.030
    labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
    for i, s in enumerate(labels):
        x, z = kx + (i % 3 - 1) * 0.0205, kz - (i // 3) * 0.0195
        parts.append(finish(box("k", (0.0148, 0.008, 0.0135), (x, yf - 0.003, z), 0.0022, 3), beige, cube=8))
        t = text_mesh("t", s, 0.0095, (x, yf - 0.0071, z - (0.002 if s == "*" else 0)), extrude=0.0001)
        set_mat(t, keyink)
        parts.append(t)
    parts.append(finish(box("lab", (0.056, 0.002, 0.016), (kx, yf - 0.0005, 0.078), 0.0005), paper))
    parts.append(finish(box("led", (0.008, 0.004, 0.014), (0.076, yf - 0.0005, 0.104), 0.001), led))
    for x in (kx - 0.0205, kx + 0.0205):
        for z in (0.056, -0.052):
            parts.append(finish(box("f", (0.015, 0.005, 0.006), (x, yf - 0.002, z), 0.0015), beige, cube=8))
    govde = join(parts, "Telefon_Govde")
    trunk = finish(box("tr", (0.022, 0.014, 1.33), (-0.030, -0.007, -H / 2 - 0.665), 0.002), beige, cube=3)
    trunk.name = "Telefon_Kanal"
    # handset resting in the cradle: cups face the body
    h = [finish(o, beige, 40, cube=6) for o in handset()]
    ahize = join(h, "Ahize")
    ahize.location = (hx, yf - 0.026, 0)
    cord_from = (hx, yf - 0.020, -0.108)
    c = finish(coil("Kordon", cord_from, (-0.055, -0.020, -H / 2 - 0.004), 0.23, 34), beige)
    # Year 1: the line under the phone is cut - bare end + torn trunking stub
    cut = [finish(sweep("k1", [(-0.030, -0.012, -H / 2), (-0.031, -0.014, -H / 2 - 0.045), (-0.024, -0.022, -H / 2 - 0.085), (-0.010, -0.030, -H / 2 - 0.105)], 0.0032, 8), beige)]
    for dx, dz in ((0.004, -0.010), (0.010, -0.004), (0.008, -0.013)):
        cut.append(finish(sweep("k2", [(-0.012, -0.030, -H / 2 - 0.104), (-0.010 + dx, -0.031, -H / 2 - 0.105 + dz)], 0.0007, 5), cop))
    kesik = join(cut, "Kablo_Kesik")
    out = [govde, trunk, ahize, c, kesik]
    c.name = "Kordon"
    export(out, "duvar_telefonu.glb")
    if PREV:
        studio()
        wall = box("wall", (1.2, 0.02, 1.4), (0, 0.01, -0.1))
        set_mat(wall, pbr("w", (0.72, 0.72, 0.66), rough=0.9))
        kesik.hide_render = True
        shot(PREV + "/p_telefon.png", (0, 0, -0.08), (0.45, -0.95, 0.12), 60, (560, 760))
        bpy.data.objects.remove(wall, do_unlink=True)

    # stand-alone handset for the character's hand
    begin()
    beige = mat3("telefon_plastik", aged_plastic("telefon_plastik", (0.78, 0.71, 0.565), 5, 256))
    ahize = join([finish(o, beige, 40, cube=6) for o in handset()], "Ahize")
    export([ahize], "ahize.glb")


# ================================================================== papers
FONT = r"C:\Windows\Fonts"


def sheet(name, w, h, img_front, img_back=None, curl=0.004, seed=1, nx=14, ny=18, thick=0.0003):
    """Slightly curled sheet lying in the XY plane, top edge to +Y, printed side up."""
    r = np.random.default_rng(seed)
    a, b, c = r.uniform(-1, 1, 3)
    vs, uv, fs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x, y = (u - 0.5) * w, (v - 0.5) * h
            z = curl * (0.55 * abs(2 * u - 1) ** 3 * (0.6 + 0.4 * a) + 0.5 * abs(2 * v - 1) ** 4 * (0.6 + 0.4 * b)) + 0.0006 * math.sin(5 * u + 3 * v + 6 * c)
            vs.append((x, y, z + thick))
            uv.append((u, v))
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i
            fs.append((k, k + 1, k + nx + 2, k + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        l.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    m = pbr(name + "_m", rough=0.88, img=img_front, double=True, spec=0.2)
    set_mat(o, m)
    for p in me.polygons:
        p.use_smooth = True
    return o


def build_papers():
    """Textures come from tools/3d/make_documents.py (typeset from the game text, not from the reference pictures)."""
    docs = os.path.join(PREV or OUT, "_docs")
    begin()
    a = bpy.data.images.load(os.path.join(docs, "cizelge_1.jpg"))
    b = bpy.data.images.load(os.path.join(docs, "cizelge_2.jpg"))
    s2 = sheet("Cizelge_Alt", 0.210, 0.297, b, seed=4, curl=0.003)
    s2.data.transform(Matrix.Rotation(math.radians(2.2), 4, "Z"))
    s1 = sheet("Cizelge_Ust", 0.210, 0.297, a, seed=9, curl=0.005)
    s1.data.transform(Matrix.Translation((0.002, 0, 0.0016)))
    st = finish(box("Zimba", (0.012, 0.0008, 0.0008), (-0.088, 0.136, 0.0075), 0.0002), pbr("zimba", (0.6, 0.6, 0.6), rough=0.3, metal=1.0))
    st.data.transform(Matrix.Translation((-0.088, 0.136, 0)) @ Matrix.Rotation(0.6, 4, "Z") @ Matrix.Translation((0.088, -0.136, 0)))
    export([s1, s2, st], "servis_cizelge.glb")
    if PREV:
        studio()
        shot(PREV + "/p_cizelge.png", (0, 0, 0), (0.0, -0.22, 0.52), 50, (560, 700))
    begin()
    k = bpy.data.images.load(os.path.join(docs, "kagit_sembol.jpg"))
    s = sheet("Kagit_Sembol", 0.148, 0.210, k, seed=2, curl=0.006)
    export([s], "kagit_sembol.glb")
    if PREV:
        studio()
        shot(PREV + "/p_kagit.png", (0, 0, 0), (0.0, -0.16, 0.38), 50, (560, 700))


# ================================================================== OBJ_ANAHTAR_216
def build_key():
    """6 cm brass key, hangs from the bow: origin = inside top of the bow, shaft goes to -Z."""
    begin()
    brass = mat3("pirinc", brushed_metal("pirinc", (0.70, 0.52, 0.27), 7, dirt=0.75))
    parts = []
    bow = []
    for k in range(40):                                    # kidney-shaped bow like the reference
        a = 2 * math.pi * k / 40
        r = 1 - 0.20 * math.exp(-((math.cos(a)) / 0.28) ** 2)
        bow.append((math.cos(a) * 0.0115 * r, 0, math.sin(a) * 0.0082 * r - 0.0066))
    parts.append(sweep("bow", bow, 0.0019, 10, closed=True, flat=0.8, up=(0, 1, 0)))
    parts.append(lathe("shaft", [(0, -0.060), (0.0022, -0.060), (0.0027, -0.0592), (0.0027, -0.046), (0.0036, -0.0455), (0.0036, -0.0430), (0.0025, -0.0425), (0.0025, -0.024),
                                 (0.0038, -0.0235), (0.0038, -0.0218), (0.0029, -0.0212), (0.0029, -0.0200), (0.0038, -0.0194), (0.0036, -0.0178), (0.0024, -0.0150), (0, -0.0140)], 20, "Z"))
    bit = box("bit", (0.0085, 0.0020, 0.0105), (0.0062, 0, -0.0530), 0.0003)
    boolean(bit, box("n1", (0.0035, 0.01, 0.0022), (0.0102, 0, -0.0530)))
    boolean(bit, box("n2", (0.0020, 0.01, 0.0030), (0.0065, 0, -0.0480)))
    boolean(bit, box("n3", (0.0020, 0.01, 0.0030), (0.0072, 0, -0.0580)))
    parts.append(bit)
    for o in parts:
        finish(o, brass, 40, cube=30)
    key = join(parts, "Anahtar")
    # stamped tag "214/216" - the game text says the number is engraved on the key
    tag = finish(lathe("tag", [(0, -0.0006), (0.0118, -0.0006), (0.0122, 0), (0.0118, 0.0006), (0, 0.0006)], 36, "Y"), brass, cube=30)
    boolean(tag, lathe("hole", [(0, -0.01), (0.0016, -0.01), (0.0016, 0.01), (0, 0.01)], 14, "Y", (0, 0, 0.0092)))
    t = text_mesh("tt", "214/216", 0.0056, (0, -0.0007, -0.0010), extrude=0.00018)
    set_mat(t, pbr("oyma", (0.025, 0.018, 0.01), rough=0.9))
    tag = join([tag, t], "Kunye")
    ring = finish(sweep("ring", [(math.cos(2 * math.pi * k / 28) * 0.0062, 0.0, math.sin(2 * math.pi * k / 28) * 0.0062) for k in range(28)], 0.0006, 8, closed=True, up=(0, 1, 0)), brass, cube=30)
    ring.data.transform(Matrix.Translation((0.0080, -0.0010, -0.0160)))
    ring.name = "Halka"
    tag.data.transform(Matrix.Translation((0.0125, -0.0028, -0.0300)) @ Matrix.Rotation(math.radians(-14), 4, "Y"))
    export([key, tag, ring], "anahtar_216.glb")
    if PREV:
        studio()
        shot(PREV + "/p_anahtar.png", (0.003, 0, -0.030), (0.03, -0.16, -0.01), 60, (560, 700))


# ================================================================== OBJ_DUVAR_SAATI_HEMSIRE
def ring_pt(r, deg, y):
    a = math.radians(90 - deg)
    return (math.cos(a) * r, y, math.sin(a) * r)


def build_clock():
    """30 cm white plastic clock. Origin = wall plane; the back is hollow so the hook and the key fit behind the dial."""
    begin()
    white = mat3("saat_plastik", aged_plastic("saat_plastik", (0.86, 0.86, 0.835), 21))
    face = mat3("saat_kadran", aged_plastic("saat_kadran", (0.90, 0.90, 0.88), 22))
    ink = pbr("saat_siyah", (0.022, 0.022, 0.024), rough=0.5)
    glass = pbr("saat_cam", (0.9, 0.95, 0.95), rough=0.04)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.07
    glass.surface_render_method = "BLENDED"
    R = 0.150
    rim = finish(lathe("rim", [(R - 0.006, 0.0), (R, 0.0015), (R, 0.036), (R - 0.002, 0.045), (R - 0.008, 0.0515), (R - 0.014, 0.053), (R - 0.0185, 0.0515),
                               (R - 0.0215, 0.047), (R - 0.0225, 0.040), (R - 0.0225, 0.0385)], 72, "Y"), white, 30, cube=4)
    back = finish(lathe("in", [(R - 0.006, 0.0), (R - 0.008, 0.034), (0, 0.034)], 72, "Y"), white, 30, cube=4)
    dial = finish(lathe("dial", [(R - 0.021, 0.0385), (0, 0.0385)], 72, "Y"), face, cube=3)
    parts = [rim, back, dial]
    yd = -0.0386
    for m in range(60):
        big = m % 5 == 0
        ln, w = (0.0085, 0.0038) if big else (0.0060, 0.0012)
        t = box("t", (w, 0.0003, ln), (0, 0, 0))
        t.data.transform(Matrix.Translation(ring_pt(0.1205 - ln / 2, m * 6, yd)) @ Matrix.Rotation(math.radians(m * 6), 4, "Y"))
        parts.append(finish(t, ink))
    for h in range(1, 13):
        t = text_mesh("n", str(h), 0.0285, ring_pt(0.0935, h * 30, yd), extrude=0.0002, ttf="arial.ttf")
        set_mat(t, ink)
        parts.append(t)
    def hand(name, deg, ln, tail, w, dy):
        o = box(name, (w, 0.0009, ln + tail), (0, 0, (ln - tail) / 2), 0.0003, 1)
        o.data.transform(Matrix.Rotation(math.radians(deg), 4, "Y"))
        o.data.transform(Matrix.Translation((0, yd - dy, 0)))
        return finish(o, ink)
    akrep = hand("Akrep", 305, 0.066, 0.016, 0.0062, 0.0020)              # 10:10 like the reference
    yelk = hand("Yelkovan", 60, 0.100, 0.018, 0.0048, 0.0036)
    san = hand("Saniye", 201, 0.098, 0.034, 0.0011, 0.0050)
    parts.append(finish(lathe("cap", [(0.0055, 0.0386), (0.0055, 0.0440), (0.0040, 0.0452), (0, 0.0454)], 24, "Y"), ink))
    body = join(parts, "Saat_Govde")
    cam = finish(lathe("Cam", [(R - 0.0215, 0.0470), (0.09, 0.0484), (0.045, 0.0490), (0, 0.0492)], 72, "Y"), glass)
    out = [body, akrep, yelk, san, cam]
    export(out, "duvar_saati.glb")
    if PREV:
        studio()
        shot(PREV + "/p_saat.png", (0, -0.02, 0), (0.28, -0.75, 0.10), 60, (700, 700))


# ================================================================== OBJ_YANGIN_TALIMAT_PANOSU
def build_board():
    """40 x 60 cm printed board in a thin metal frame. Origin = wall plane; it stands 36 mm off the wall, hiding the hook."""
    begin()
    docs = os.path.join(PREV or OUT, "_docs")
    red = mat3("pano_kirmizi", painted_metal("pano_kirmizi", (0.60, 0.085, 0.07), 0.15, 31))
    alu = mat3("pano_cerceve", brushed_metal("pano_cerceve", (0.70, 0.70, 0.69), 32, dirt=0.3))
    white = pbr("pano_yazi", (0.88, 0.87, 0.83), rough=0.55)
    W, H, D = 0.40, 0.60, 0.036
    parts = [finish(box("p", (W - 0.012, 0.003, H - 0.012), (0, -D + 0.0075, 0), 0.0005), red, cube=1.6)]
    for s in (-1, 1):
        parts.append(finish(box("fv", (0.014, D, H), (s * (W / 2 - 0.007), -D / 2, 0), 0.0025, 3), alu, cube=5))
        parts.append(finish(box("fh", (W - 0.024, D, 0.014), (0, -D / 2, s * (H / 2 - 0.007)), 0.0025, 3), alu, cube=5))
    yf = -D + 0.006
    t = text_mesh("t", "YANGIN TALİMATI", 0.0405, (0, yf, H / 2 - 0.052), extrude=0.0006)
    set_mat(t, white)
    parts.append(t)
    img = bpy.data.images.load(os.path.join(docs, "yangin_talimati.jpg"))
    pw, ph = 0.330, 0.495
    s = sheet("s", pw, ph, img, seed=5, curl=0.0008, nx=6, ny=8)
    s.data.transform(Matrix.Translation((0, yf - 0.0004, -0.037)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    parts.append(s)
    for x in (-1, 1):
        for z in (-1, 1):
            parts.append(finish(lathe("v", [(0.0046, 0), (0.0046, 0.001), (0.003, 0.0024), (0, 0.0028)], 16, "Y", (x * 0.176, yf, z * 0.276)), alu, cube=20))
    b = join(parts, "Pano")
    export([b], "yangin_panosu.glb")
    if PREV:
        studio()
        shot(PREV + "/p_pano.png", (0, 0, 0), (0.35, -1.25, 0.05), 60, (560, 760))


# ================================================================== OBJ_INDEKS_SS0417 (+ the look-alike SS-0471 it is confused with)
def card(name, front, back, w=0.148, h=0.105, t=0.0006, seed=1):
    """Standing card: front to -Y, reverse to +Y (turned over in the game), rounded and slightly bent corners. Origin = centre."""
    r = np.random.default_rng(seed)
    nx, ny, c = 16, 12, 0.004
    vs, uv, fs, mi = [], [], [], []
    k = r.uniform(0.4, 1.0, 4)
    def pt(i, j):
        u, v = i / nx * 2 - 1, j / ny * 2 - 1
        x, z = u * w / 2, v * h / 2
        ex, ez = abs(x) - (w / 2 - c), abs(z) - (h / 2 - c)
        if ex > 0 and ez > 0:
            q = c / max(math.hypot(ex, ez), c)
            x, z = math.copysign(w / 2 - c + ex * q, x), math.copysign(h / 2 - c + ez * q, z)
        bend = 0.0035 * max(0, abs(u) + abs(v) - 1.55) ** 1.5 * 6 * k[(u > 0) * 2 + (v > 0)] + 0.0012 * u * u
        return x, bend, z
    for side in (0, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                x, b, z = pt(i, j)
                vs.append((x, b + (-t / 2 if side == 0 else t / 2), z))
                uv.append(((x / w + 0.5) if side == 0 else (0.5 - x / w), z / h + 0.5))
        for j in range(ny):
            for i in range(nx):
                a = side * (nx + 1) * (ny + 1) + j * (nx + 1) + i
                f = (a, a + 1, a + nx + 2, a + nx + 1)
                fs.append(f if side == 0 else f[::-1])
                mi.append(side)
    n = (nx + 1) * (ny + 1)
    loop = [i for i in range(nx)] + [j * (nx + 1) + nx for j in range(ny)] + [ny * (nx + 1) + i for i in range(nx, 0, -1)] + [j * (nx + 1) for j in range(ny, 0, -1)]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        fs.append((b, a, a + n, b + n))
        mi.append(0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        l.data[lp.index].uv = uv[lp.vertex_index]
    docs = os.path.join(PREV or OUT, "_docs")
    for f in (front, back):
        me.materials.append(pbr(f, rough=0.9, spec=0.2, img=bpy.data.images.load(os.path.join(docs, f + ".jpg"))))
    for p, m in zip(me.polygons, mi):
        p.material_index = m
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def build_index():
    begin()
    rust = mat3("atac", brushed_metal("atac", (0.42, 0.29, 0.20), 41, dirt=0.8, size=256))
    wood = pbr("altlik", (0.115, 0.066, 0.040), rough=0.65)
    out = []
    for i, num in enumerate(("0417", "0471")):
        c = card("Kart_" + num, "kart_%s_on" % num, "kart_%s_arka" % num, seed=60 + i)
        x, z, w = -0.040, 0.040, 0.0038                      # same clip on both cards: it must not give the answer away
        y = -0.0014
        path = [(x - w, y, z - 0.008), (x - w, y, z + 0.010), (x - w * 0.6, y, z + 0.0145), (x, y, z + 0.0158), (x + w * 0.6, y, z + 0.0145), (x + w, y, z + 0.010),
                (x + w, y, z - 0.014), (x + w * 0.5, y, z - 0.0175), (x - w * 0.1, y, z - 0.0175), (x - w * 0.6, y, z - 0.014), (x - w * 0.62, y, z + 0.004)]
        cl = finish(sweep("clip", path, 0.00045, 6, up=(0, 1, 0)), rust, cube=40)
        c = join([c, cl], "Kart_" + num)
        out.append(c)
    base = finish(box("Altlik", (0.60, 0.034, 0.014), (0, 0, 0.007), 0.002), wood)
    out.append(base)
    export(out, "indeks_kartlari.glb")
    if PREV:
        studio()
        base.hide_render = True
        out[0].location = (-0.08, 0, 0.06)
        out[1].location = (0.08, 0, 0.06)
        shot(PREV + "/p_kart_on.png", (0, 0, 0.05), (0.05, -0.62, 0.09), 60, (900, 420))
        out[1].location = (-0.08, 0, 0.06)
        out[0].location = (0.08, 0, 0.06)
        for o in out[:2]:
            o.rotation_euler = (0, 0, math.pi)
        shot(PREV + "/p_kart_arka.png", (0, 0, 0.05), (0.05, -0.62, 0.09), 60, (900, 420))


# ================================================================== OBJ_NOT1
def folded(name, img, seed, open_deg, w=0.210, h=0.297):
    """A4 sheet that was folded in three: the middle lies flat, the outer thirds stay lifted by open_deg."""
    s = sheet(name, w, h, img, seed=seed, curl=0.0015, nx=12, ny=24)
    for v in s.data.vertices:
        for sg, dg in ((1, open_deg[0]), (-1, open_deg[1])):
            d = v.co.y * sg - h / 6
            if d > 0:
                a = math.radians(dg) * min(1.0, d / 0.012)
                v.co.y = sg * (h / 6 + d * math.cos(a))
                v.co.z += d * math.sin(a)
    s.data.update()
    return s


def build_letter():
    begin()
    docs = os.path.join(PREV or OUT, "_docs")
    ld = lambda f: bpy.data.images.load(os.path.join(docs, f))
    cop = ld("fotokopi_1.jpg")
    out = []
    for i, (dx, dy, rz) in enumerate(((0.045, 0.030, -9.0), (0.030, 0.012, 5.0))):
        s = folded("Fotokopi_%d" % i, cop, 70 + i, (3, 4))
        s.data.transform(Matrix.Translation((dx, dy, 0.0002 + 0.0022 * i)) @ Matrix.Rotation(math.radians(rz), 4, "Z"))
        out.append(s)
    m = folded("Mektup", ld("mektup.jpg"), 75, (9, 12))
    m.data.transform(Matrix.Translation((-0.012, -0.008, 0.0062)))
    out.append(m)
    export(out, "not1_mektup.glb")
    if PREV:
        studio()
        shot(PREV + "/p_mektup.png", (0, 0, 0), (0.0, -0.26, 0.55), 50, (620, 760))


only = argv[2].split(",") if len(argv) > 2 else ["dolap", "telefon", "kagit", "anahtar", "saat", "pano", "indeks", "mektup"]
for n, f in (("dolap", build_cabinet), ("telefon", build_phone), ("kagit", build_papers), ("anahtar", build_key),
             ("saat", build_clock), ("pano", build_board), ("indeks", build_index), ("mektup", build_letter)):
    if n in only:
        f()
