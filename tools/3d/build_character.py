"""Builds the rigged Sila / Alp GLB files.

blender -b --python tools/3d/build_character.py -- <sila|alp> <mh_assets_dir> <out_glb> [preview_dir]

Needs: Blender 4.5 + MPFB 2.0.18 and the extracted MakeHuman CC0 packs
(makehuman_system_assets_cc0, pants01, shirts01). See assets/LICENSES.md.
Hair, cardigan cut, rolled sleeves, wristband, watch and all animations are generated here.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ss_common import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:]
ROLE, MH, OUT = argv[0], argv[1], argv[2]
PREV = argv[3] if len(argv) > 3 else None
TEX = os.path.join(os.path.dirname(OUT) if not PREV else PREV, "_tex_" + ROLE)
SILA = ROLE == "sila"
rng = np.random.default_rng(417 if SILA else 534)

bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

SPEC = {
    "sila": dict(
        macro=dict(gender=0.0, age=0.52, muscle=0.40, weight=0.42, proportions=0.6, height=0.50),
        face={"head-oval": 0.5, "nose-hump-incr": 0.25, "nose-scale-vert-incr": 0.2, "nose-width1-decr": 0.3,
              "nose-point-width-decr": 0.2, "mouth-lowerlip-volume-incr": 0.25, "mouth-angles-down": 0.15,
              "l-eye-bag-incr": 0.35, "r-eye-bag-incr": 0.35, "l-eye-scale-incr": 0.2, "r-eye-scale-incr": 0.2,
              "chin-width-decr": 0.2, "l-cheek-bones-incr": 0.25, "r-cheek-bones-incr": 0.25},
        skin="skins/young_caucasian_female/young_caucasian_female.mhmat", skin_tint=(0.97, 0.885, 0.80),
        brows="eyebrows/eyebrow001/eyebrow001.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes04/shoes04.mhclo"),
    "alp": dict(
        macro=dict(gender=1.0, age=0.53, muscle=0.42, weight=0.42, proportions=0.6, height=0.55),
        face={"head-rectangular": 0.3, "chin-width-incr": 0.1, "chin-prominent-incr": 0.15, "nose-hump-incr": 0.4,
              "nose-scale-vert-incr": 0.2, "l-eye-bag-incr": 0.4, "r-eye-bag-incr": 0.4, "eyebrows-trans-down": 0.3,
              "l-cheek-bones-incr": 0.3, "r-cheek-bones-incr": 0.3, "l-cheek-volume-decr": 0.35, "r-cheek-volume-decr": 0.35},
        skin="skins/young_caucasian_male/young_caucasian_male.mhmat", skin_tint=(0.95, 0.885, 0.825),
        brows="eyebrows/eyebrow009/eyebrow009.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes01/shoes01.mhclo"),
}[ROLE]

# ================================================================== 1. body + rig
reset()
mac = TargetService.get_default_macro_info_dict()
mac.update(SPEC["macro"])
mac["race"] = {"asian": 0.05, "caucasian": 0.93, "african": 0.02}
body = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True,
                                 feet_on_ground=True, scale=0.1, macro_detail_dict=mac)
TargetService.bulk_load_targets(body, [{"target": k, "value": v} for k, v in SPEC["face"].items()])
# detailed_helpers=True creates the joint-* groups the rig is fitted to; without them MPFB silently
# falls back to default bone positions (this is what broke the earlier _char_work characters).
TargetService.bake_targets(body)
rig = HumanService.add_builtin_rig(body, "game_engine", import_weights=True)


def add(rel, kind="Clothes"):
    return HumanService.add_mhclo_asset(os.path.join(MH, rel), body, asset_type=kind, material_type="MAKESKIN", subdiv_levels=0)


eyes = add("eyes/high-poly/high-poly.mhclo", "Eyes")
brows = add(SPEC["brows"], "Eyebrows")
lashes = add(SPEC["lashes"], "Eyelashes")
shoes = add(SPEC["shoes"])
if SILA:
    g_blouse = add("clothes/female_elegantsuit01/female_elegantsuit01.mhclo")
    g_pants = add("clothes/toigo_wool_pants/toigo_wool_pants.mhclo")
    g_outer = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
    garments = [g_blouse, g_pants, g_outer]
else:
    g_outer = add("clothes/male_casualsuit05/male_casualsuit05.mhclo")
    g_inner = add("clothes/male_casualsuit02/male_casualsuit02.mhclo")
    garments = [g_outer, g_inner]
meshes = [body, eyes, brows, lashes, shoes] + garments

# bake object transforms, one clean armature modifier each, soles on z = 0
bpy.context.view_layer.update()
zmin = min((shoes.matrix_world @ v.co).z for v in shoes.data.vertices)
lift = Matrix.Translation((0, 0, -zmin))
for o in meshes:
    mw = lift @ o.matrix_world
    if o.data.shape_keys:
        o.shape_key_clear()
    o.data.transform(mw)
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    o.modifiers.clear()
rig.data.transform(lift @ rig.matrix_world)
rig.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()
B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
HEIGHT = max(v.co.z for v in body.data.vertices if body.data.vertices and v.index < 13380)
print("HEIGHT", round(HEIGHT, 3), "head bone", [round(x, 3) for x in B["head"][0]])


# ================================================================== helpers
def vgi(o, name):
    g = o.vertex_groups.get(name)
    return g.index if g else -1


def weights(o, *names):
    ids = {vgi(o, n) for n in names} - {-1}
    return np.array([sum(g.weight for g in v.groups if g.group in ids) for v in o.data.vertices], np.float32)


def coords(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def set_coords(o, a):
    o.data.vertices.foreach_set("co", a.astype(np.float32).ravel())
    o.data.update()


def edit(o, fn):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    r = fn(bm)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return r


def delete_verts(o, mask):
    def f(bm):
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(mask)[0]], context="VERTS")
    edit(o, f)


def split_loose(o):
    """-> list of (vertex index arrays) per connected part."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    seen, parts = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, cur = [v], []
        seen.add(v.index)
        while st:
            q = st.pop()
            cur.append(q.index)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen:
                    seen.add(w.index)
                    st.append(w)
        parts.append(np.array(cur))
    bm.free()
    return parts


def dup(o, name):
    n = o.copy()
    n.data = o.data.copy()
    n.name = name
    bpy.context.scene.collection.objects.link(n)
    return n


def smooth(o, it, fac=0.5, mask=None):
    ed = np.empty(len(o.data.edges) * 2, np.int32)
    o.data.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)
    c = coords(o)
    n = len(c)
    deg = np.bincount(ed.ravel(), minlength=n).astype(np.float32)
    m = np.ones(n, np.float32) if mask is None else mask
    for _ in range(it):
        s = np.zeros_like(c)
        np.add.at(s, ed[:, 0], c[ed[:, 1]])
        np.add.at(s, ed[:, 1], c[ed[:, 0]])
        c = c + (s / np.maximum(deg, 1)[:, None] - c) * (fac * m)[:, None]
    set_coords(o, c)


def vert_normals(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)


def subdivide(o, levels=1):
    m = o.modifiers.new("s", "SUBSURF")
    m.levels = m.render_levels = levels
    select_only(o)
    bpy.ops.object.modifier_apply(modifier="s")


def solidify(o, t):
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness = t
    m.offset = -1
    m.use_even_offset = False
    select_only(o)
    bpy.ops.object.modifier_apply(modifier="t")


def copy_weights(src, dst, k=3):
    """Bone weights of dst = inverse-distance blend of the k nearest src vertices."""
    kd = KDTree(len(src.data.vertices))
    for v in src.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    dst.vertex_groups.clear()
    names = {g.index: g.name for g in src.vertex_groups if g.name in B}
    for n in names.values():
        dst.vertex_groups.new(name=n)
    for v in dst.data.vertices:
        acc, tot = {}, 0.0
        for co, idx, d in kd.find_n(v.co, k):
            w = 1.0 / (d + 1e-4)
            tot += w
            for g in src.data.vertices[idx].groups:
                if g.group in names:
                    acc[names[g.group]] = acc.get(names[g.group], 0.0) + g.weight * w
        for n, w in acc.items():
            dst.vertex_groups[n].add([v.index], w / tot, "REPLACE")


def new_mesh(name, verts, faces, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    if uvs is not None:
        l = me.uv_layers.new(name="UVMap")
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        l.data.foreach_set("uv", np.asarray(uvs, np.float32)[idx].ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def arm_t(c, side):
    """Parameter along the forearm (0 elbow .. 1 wrist) and radial vector."""
    h, t = (np.array(x) for x in B["lowerarm_" + side])
    d = t - h
    u = (c - h) @ d / (d @ d)
    return u, c - (h + np.outer(u, d))


def raster(o, vals, size):
    """Rasterise a per-vertex scalar into UV space."""
    me = o.data
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) * size
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tv = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tv)
    out = np.zeros((size, size), np.float32)
    for l, v in zip(tl.reshape(-1, 3), tv.reshape(-1, 3)):
        w = vals[v]
        if w.max() <= 0:
            continue
        a, b, c = uv[l]
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2, size)
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-9:
            continue
        l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / det
        l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / det
        l2 = 1 - l0 - l1
        ins = (l0 > -0.05) & (l1 > -0.05) & (l2 > -0.05)
        val = l0 * w[0] + l1 * w[1] + l2 * w[2]
        reg = out[y0:y1, x0:x1]
        reg[ins] = np.maximum(reg[ins], val[ins])
    return np.clip(out, 0, 1)


def blur(a, r):
    for ax in (0, 1):
        k = np.zeros_like(a)
        for i in range(-r, r + 1):
            k += np.roll(a, i, ax)
        a = k / (2 * r + 1)
    return a


def lum(a):
    return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11


# ================================================================== 2. face / skin texture
BODY_N = 13380                      # real body verts; the rest are MakeHuman helper cages
bc = coords(body)
eye_c = coords(eyes)
EYE_Z = float(eye_c[:, 2].mean())
face_front = bc[:BODY_N][(np.abs(bc[:BODY_N, 0]) < 0.01) & (bc[:BODY_N, 2] > B["head"][0].z - 0.05)]
SKULL_TOP = float(bc[:BODY_N, 2].max())
HEAD_C = np.array([0.0, float(eye_c[:, 1].mean()) + 0.085, EYE_Z + 0.03])
print("EYE_Z", EYE_Z, "SKULL_TOP", SKULL_TOP, "HEAD_C", HEAD_C)

skin_dir = os.path.join(MH, os.path.dirname(SPEC["skin"]))
diff = [f for f in os.listdir(skin_dir) if "diffuse" in f.lower() and f.endswith(".png")][0]
SK = 2048
skin = resize(load_rgba(os.path.join(skin_dir, diff))[..., :3], SK)
skin = skin * np.array(SPEC["skin_tint"], np.float32)
scalp_w = weights(body, "scalp")
if SILA:
    lips_w = weights(body, "lips")
    lm = blur(raster(body, lips_w, SK), 3)[..., None]
    skin = skin * (1 - lm * np.array([0.04, 0.12, 0.10], np.float32))
sm = blur(raster(body, scalp_w, SK), 10)[..., None]
strand = 0.75 + 0.5 * value_noise(SK, 256, rng, 3)[..., None]
skin = skin * (1 - sm) + sm * np.array([0.185, 0.135, 0.108] if SILA else [0.14, 0.11, 0.095], np.float32) * strand
if not SILA:
    lips_w = weights(body, "lips")
    x, y, z = bc[:, 0], bc[:, 1], bc[:, 2]
    ez = EYE_Z
    fy = float(eye_c[:, 1].min())                          # eye surface front
    beard = np.clip((ez - 0.052 - z) / 0.012, 0, 1) * np.clip((z - (ez - 0.150)) / 0.02, 0, 1)
    beard *= np.clip((fy + 0.095 - y) / 0.02, 0, 1)
    cheek = np.clip((np.abs(x) - 0.022) / 0.012, 0, 1) * np.clip((z - (ez - 0.078)) / 0.012, 0, 1) * np.clip((fy + 0.055 - y) / 0.02, 0, 1)
    side = np.clip((np.abs(x) - 0.055) / 0.008, 0, 1) * np.clip((ez - 0.005 - z) / 0.02, 0, 1) * np.clip((z - (ez - 0.09)) / 0.02, 0, 1) * np.clip((fy + 0.095 - y) / 0.015, 0, 1) * np.clip((y - (fy + 0.055)) / 0.015, 0, 1)
    beard = np.maximum(beard * (1 - cheek), side) * (1 - np.clip(lips_w * 1.4, 0, 1))
    beard[BODY_N:] = 0
    bmask = blur(raster(body, beard, SK), 8)
    dots = np.clip((rng.random((SK, SK)).astype(np.float32) - 0.45) * 2.4, 0, 1)
    dots = np.clip(blur(dots, 1) * 1.5, 0, 1) * (0.55 + 0.7 * value_noise(SK, 64, rng, 2))
    k = (bmask * np.clip(0.26 + 0.52 * dots, 0, 0.86))[..., None]
    skin = skin * (1 - k) + k * np.array([0.13, 0.10, 0.085], np.float32)
pores = value_noise(SK, 512, rng, 2)
skin_nrm = normal_from_height(resize(pores, 1024), 0.55)
M_skin = pbr("skin", rough=0.52, spec=0.35, img=to_image(ROLE + "_skin", skin, TEX, quality=90),
             nrm=to_image(ROLE + "_skin_n", skin_nrm, TEX, quality=80, noncolor=True), nrm_strength=0.5)
set_mat(body, M_skin)

# eyes: drop the opaque cornea shell, keep the iris/sclera ball
def cut_cornea(bm):
    uvl = bm.loops.layers.uv.active
    bad = [f for f in bm.faces if all(l[uvl].uv.x > 0.85 and l[uvl].uv.y < 0.15 for l in f.loops)]
    bmesh.ops.delete(bm, geom=bad, context="FACES")
edit(eyes, cut_cornea)
eye_png = resize(load_rgba(os.path.join(MH, "eyes", "materials", "brown_eye.png"))[..., :3], 512)
eye_l = lum(eye_png)[..., None]
iris = np.clip((eye_png.max(2, keepdims=True) - eye_png.min(2, keepdims=True)) * 4, 0, 1)     # coloured part only
eye_png = (1 - iris) * eye_png * 0.90 + iris * np.clip(eye_l * 2.3 + 0.05, 0, 1) * np.array([0.62, 0.43, 0.30], np.float32)
set_mat(eyes, pbr("eyes", rough=0.08, spec=0.6, img=to_image(ROLE + "_eye", eye_png, TEX, quality=92)))


def alpha_part(o, tint, name, gain):
    """Hair-like MakeHuman part: keep its alpha, force the colour."""
    src = [n.image.filepath for s in o.material_slots if s.material for n in s.material.node_tree.nodes
           if n.type == "TEX_IMAGE" and n.image]
    a = resize(load_rgba(bpy.path.abspath(src[0])), 512)
    rgb = np.array(tint, np.float32) * (0.8 + 0.4 * lum(a))[..., None]
    im = to_image(name, np.concatenate([rgb, np.clip(a[..., 3:4] * gain, 0, 1)], 2), TEX, "PNG")
    set_mat(o, pbr(name, rough=0.8, spec=0.1, img=im, alpha="blend", double=True))


alpha_part(brows, (0.13, 0.095, 0.075), ROLE + "_brow", 1.15 if SILA else 1.2)
alpha_part(lashes, (0.05, 0.04, 0.035), ROLE + "_lash", 0.75)

# ================================================================== 3. garments
def garment_tex(folder, color, name, detail=0.3, ao=0.8, size=1024, brighten=1.0):
    d = os.path.join(MH, "clothes", folder)
    fs = os.listdir(d)
    pick = lambda *k: next((os.path.join(d, f) for f in fs if any(q in f.lower() for q in k) and f.lower().endswith(".png")), None)
    dif = resize(load_rgba(pick("diffuse", "wool.png", "knit.png"))[..., :3], size)
    L = lum(dif)
    loc = blur(blur(L, 24), 24) + 0.05
    det = np.clip(L / loc, 0.4, 1.6)
    out = np.array(color, np.float32) * (1 + (det - 1) * detail)[..., None] * brighten
    p = pick("_ao")
    if p:
        A = resize(load_rgba(p)[..., :1], size)
        out = out * (1 - ao + ao * A)
    n = pick("_normal", "norm")
    nimg = to_image(name + "_n", resize(load_rgba(n)[..., :3], size), TEX, quality=88, noncolor=True) if n else None
    return to_image(name, out, TEX, quality=88), nimg


def body_axis(c, z):
    """Torso centre (y) as function of z."""
    zs = np.array([B["pelvis"][0].z, B["spine_01"][0].z, B["spine_02"][0].z, B["spine_03"][0].z, B["neck_01"][0].z])
    ys = np.array([B["pelvis"][0].y, B["spine_01"][0].y, B["spine_02"][0].y, B["spine_03"][0].y, B["neck_01"][0].y]) - 0.01
    return np.interp(z, zs, ys)


ARM = ["upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r"]


def loosen(o, amount, hang, z_top):
    """Push a top outward and let it hang from its widest point instead of hugging the waist."""
    c = coords(o) + vert_normals(o) * amount
    arm = np.clip(weights(o, *ARM) * 1.6, 0, 1)
    ax = body_axis(c, c[:, 2])
    dx, dy = c[:, 0], c[:, 1] - ax
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    nb = 48
    b = ((ang + np.pi) / (2 * np.pi) * nb).astype(int) % nb
    want = r.copy()
    for k in range(nb):
        sel = np.nonzero(((np.abs(b - k) <= 1) | (np.abs(b - k) >= nb - 1)) & (arm < 0.3) & (c[:, 2] < z_top))[0]
        own = np.nonzero((b == k) & (arm < 0.6) & (c[:, 2] < z_top))[0]
        if len(sel) == 0:
            continue
        for i in own:
            up = sel[c[sel, 2] >= c[i, 2] - 0.01]
            if len(up):
                want[i] = max(want[i], r[up].max() * hang)
    f = (want / np.maximum(r, 1e-4) - 1) * (1 - arm) + 1
    c[:, 0] = dx * f
    c[:, 1] = ax + dy * f
    set_coords(o, c)
    smooth(o, 6, 0.5, mask=(c[:, 2] < z_top + 0.03).astype(np.float32) * (1 - arm))


def keep_outside(o, inner, gap):
    """Push vertices of o until they clear the inner layers by gap (closest-point test)."""
    trees = [BVHTree.FromPolygons([v.co for v in g.data.vertices], [p.vertices for p in g.data.polygons]) for g in inner]
    c = coords(o)
    for _ in range(3):
        for i in range(len(c)):
            for t in trees:
                loc, n, idx, d = t.find_nearest(Vector(c[i]), 0.06)
                if loc is None:
                    continue
                sd = (Vector(c[i]) - loc).dot(n)
                if sd < gap:
                    c[i] += np.array(n) * (gap - sd)
        set_coords(o, c)
        smooth(o, 1, 0.35)
        c = coords(o)


def cut_sleeves(o, t_cut, cuff=0.16, flare=0.004, ripple=0.0025):
    for s in "lr":
        c = coords(o)
        u, rad = arm_t(c, s)
        w = weights(o, "lowerarm_" + s, "hand_" + s, "upperarm_" + s) > 0.5
        h, t = B["lowerarm_" + s]
        d = (t - h)
        co = h + d * t_cut
        def f(bm):
            bm.verts.ensure_lookup_table()
            vs = {bm.verts[i] for i in np.nonzero(w & (u > 0.05))[0]}
            fs = [x for x in bm.faces if all(v in vs for v in x.verts)]
            es = {e for x in fs for e in x.edges}
            bmesh.ops.bisect_plane(bm, geom=fs + list(es) + list(vs), plane_co=co, plane_no=d.normalized(), clear_outer=True)
        edit(o, f)
        c = coords(o)
        u, rad = arm_t(c, s)
        w = weights(o, "lowerarm_" + s, "hand_" + s) > 0.4
        k = np.clip((u - (t_cut - cuff)) / 0.03, 0, 1) * w
        rn = rad / np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-5)
        bunch = np.clip(1 - np.abs(u - (t_cut - cuff * 2.2)) / (cuff * 1.6), 0, 1) * w
        c += rn * (k * flare + bunch * (0.003 + ripple * np.sin(u * 95 + 2.2 * np.arctan2(rad[:, 2], rad[:, 0]))))[:, None]
        set_coords(o, c)


def front_opening(o, x_top, z_top, x_bot, z_bot):
    """Two slanted cuts, then remove the strip between them on the front side."""
    for sx in (1, -1):
        a, b = Vector((sx * x_top, 0, z_top)), Vector((sx * x_bot, 0, z_bot))
        n = (a - b).cross(Vector((0, 1, 0))).normalized()
        def f(bm):
            fs = [q for q in bm.faces if q.calc_center_median().y < 0.0 and abs(q.calc_center_median().x) < 0.16]
            es = {e for q in fs for e in q.edges}
            vs = {v for q in fs for v in q.verts}
            bmesh.ops.bisect_plane(bm, geom=fs + list(es) + list(vs), plane_co=a, plane_no=n)
        edit(o, f)
    def g(bm):
        bad = []
        for q in bm.faces:
            m = q.calc_center_median()
            lim = x_bot + (x_top - x_bot) * (m.z - z_bot) / (z_top - z_bot)
            if m.y < -0.01 and abs(m.x) < lim - 1e-5:
                bad.append(q)
        bmesh.ops.delete(bm, geom=bad, context="FACES")
    edit(o, g)


def edge_line(o, sx, x_top, z_top, x_bot, z_bot, eps=0.004):
    """Ordered (bottom->top) boundary points on one side of the front opening."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    pts = []
    for v in bm.verts:
        if v.is_boundary and v.co.y < 0.0 and v.co.x * sx > 0:
            lim = x_bot + (x_top - x_bot) * (v.co.z - z_bot) / (z_top - z_bot)
            if abs(abs(v.co.x) - lim) < eps:
                pts.append(tuple(v.co))
    bm.free()
    p = np.array(sorted(pts, key=lambda q: q[2]))
    zs = np.linspace(p[0, 2], p[-1, 2], 26)
    q = np.stack([np.interp(zs, p[:, 2], p[:, i]) for i in range(3)], 1)
    for _ in range(3):
        q[1:-1] = q[1:-1] * 0.5 + (q[:-2] + q[2:]) * 0.25
    return q


def placket(o, line, sx, width, thick, name):
    """Raised band that follows a front edge, projected on the garment."""
    bvh = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    ring = [(-0.10, -0.6), (-0.10, 1.0), (0.35, 1.25), (0.75, 1.2), (1.0, 0.9), (1.0, -0.3)]
    vs, uv, fs = [], [], []
    acc = 0.0
    for i, p in enumerate(line):
        if i:
            acc += float(np.linalg.norm(line[i] - line[i - 1]))
        for j, (fx, ft) in enumerate(ring):
            q = Vector(p) + Vector((sx * width * fx, 0, 0))
            hit = bvh.ray_cast(Vector((q.x, q.y - 0.12, q.z)), Vector((0, 1, 0)), 0.3) if fx > 0 else (None,)
            y = hit[0].y if hit[0] is not None else p[1] + abs(fx) * width * 0.15
            vs.append((q.x, y - thick * ft, q.z))
            uv.append((fx * width * 14, acc * 14))
    m = len(ring)
    for i in range(len(line) - 1):
        for j in range(m - 1):
            a = i * m + j
            f = (a, a + 1, a + m + 1, a + m)
            fs.append(f if sx < 0 else f[::-1])
    b = new_mesh(name, vs, fs, uv)
    copy_weights(o, b)
    return b


def disc(name, center, normal, r, h, seg=14, holes=False):
    """Small button / dial with a bevelled rim."""
    n = Vector(normal).normalized()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    prof = [(r, 0), (r, h * 0.7), (r * 0.88, h), (r * 0.62, h * 0.85), (0.0, h * 0.8)]
    vs, fs = [], []
    for pr, ph in prof[:-1]:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append(Vector(center) + (t * math.cos(a) + b * math.sin(a)) * pr + n * ph)
    vs.append(Vector(center) + n * prof[-1][1])
    for i in range(len(prof) - 2):
        for k in range(seg):
            fs.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    top = (len(prof) - 2) * seg
    for k in range(seg):
        fs.append((top + k, top + (k + 1) % seg, len(vs) - 1))
    return new_mesh(name, vs, fs, [(0.5, 0.5)] * len(vs))


extra = []
keep_forearm_from = 0.35
if SILA:
    # --- blouse: keep the shirt part of the suit, drop the skirt and sleeves (hidden by the cardigan)
    parts = split_loose(g_blouse)
    c = coords(g_blouse)
    low = np.zeros(len(c), bool)
    for p in parts:
        if c[p, 2].max() < 1.12 and c[p, 2].min() < 0.75:
            low[p] = True
    delete_verts(g_blouse, low | (weights(g_blouse, "lowerarm_l", "lowerarm_r") > 0.35))
    c = coords(g_blouse)
    waist = float(coords(g_pants)[:, 2].max())
    k = np.clip((waist + 0.05 - c[:, 2]) / 0.05, 0, 1)
    set_coords(g_blouse, c - vert_normals(g_blouse) * (0.010 * k)[:, None])
    delete_verts(g_blouse, c[:, 2] < waist - 0.035)
    d, n = garment_tex("female_elegantsuit01", (0.90, 0.875, 0.83), "sila_gomlek", detail=0.0, ao=0.65)
    set_mat(g_blouse, pbr("gomlek", rough=0.85, img=d, nrm=n, spec=0.25, double=True))
    g_blouse.name = "Sila_Gomlek"

    # --- trousers: straight leg instead of the tapered original
    c = coords(g_pants)
    for s, sg in (("l", 1), ("r", -1)):
        hip, knee = (np.array(v) for v in B["thigh_" + s])
        ank = np.array(B["calf_" + s][1])
        sel = (c[:, 0] * sg > 0.0) & (c[:, 2] < hip[2] - 0.10)
        z = c[sel, 2]
        axx = np.interp(z, [ank[2], knee[2], hip[2]], [ank[0], knee[0], hip[0]])
        axy = np.interp(z, [ank[2], knee[2], hip[2]], [ank[1] - 0.005, knee[1] + 0.005, hip[1]])
        dx, dy = c[sel, 0] - axx, c[sel, 1] - axy
        r = np.hypot(dx, dy)
        k = np.clip((knee[2] + 0.16 - z) / 0.22, 0, 1)
        r2 = r * (1 - k) + np.maximum(r, 0.088) * k
        lim = np.maximum(axx * sg - 0.006, 0.02)                 # do not cross the mid line
        f = r2 / np.maximum(r, 1e-4)
        dx2 = dx * f
        inner = dx2 * sg < 0
        dx2[inner] = np.maximum(np.abs(dx2[inner]) * -1, -lim[inner]) * sg
        c[sel, 0], c[sel, 1] = axx + dx2, axy + dy * f
        c[sel, 2] = np.where(z < 0.35, z - (0.35 - z) / 0.29 * (c[sel, 2].min() - 0.035), z)
    set_coords(g_pants, c + vert_normals(g_pants) * 0.004)
    smooth(g_pants, 4, 0.5, mask=((coords(g_pants)[:, 2] < 0.7) & (coords(g_pants)[:, 2] > 0.09)).astype(np.float32))
    subdivide(g_pants)
    d, n = garment_tex("toigo_wool_pants", (0.215, 0.205, 0.21), "sila_pantolon", detail=0.5)
    weave = normal_from_height(value_noise(1024, 256, rng, 2) * 0.6 + value_noise(1024, 6, rng, 3) * 6.0, 0.8)
    n = to_image("sila_pantolon_n", weave, TEX, quality=85, noncolor=True)
    set_mat(g_pants, pbr("pantolon", rough=0.92, img=d, nrm=n, nrm_strength=0.7, spec=0.2, double=True))
    g_pants.name = "Sila_Pantolon"

    # --- cardigan from the knitted sweater
    zt, zb = float(coords(g_outer)[:, 2].max()), float(coords(g_outer)[:, 2].min())
    subdivide(g_outer)
    loosen(g_outer, 0.011, 0.97, zt - 0.16)
    c = coords(g_outer)
    k = np.clip((zt - 0.20 - c[:, 2]) / (zt - 0.20 - zb), 0, 1) * (1 - np.clip(weights(g_outer, *ARM) * 2, 0, 1))
    c[:, 2] -= k * 0.035
    set_coords(g_outer, c)
    keep_outside(g_outer, [g_pants, g_blouse], 0.010)
    XT, XB = 0.078, 0.052
    zb -= 0.035
    front_opening(g_outer, XT, zt, XB, zb)
    cut_sleeves(g_outer, 0.62, cuff=0.20, flare=0.006, ripple=0.004)
    d, n = garment_tex("toigo_fisherman_sweater", (0.30, 0.355, 0.435), "sila_hirka", detail=0.55)
    M_knit = pbr("hirka", rough=0.95, img=d, nrm=n, nrm_strength=1.0, spec=0.15, double=True)
    rib = np.tile((np.sin(np.arange(256) * 2 * np.pi / 16) * 0.5 + 0.5)[None, :], (256, 1)).astype(np.float32)
    ribc = np.array((0.27, 0.32, 0.395), np.float32) * (0.72 + 0.34 * rib + 0.12 * value_noise(256, 64, rng, 2))[..., None]
    M_rib = pbr("hirka_lastik", rough=0.95, spec=0.15, double=True, img=to_image("sila_lastik", ribc, TEX),
                nrm=to_image("sila_lastik_n", normal_from_height(rib, 1.2), TEX, noncolor=True))
    M_btn = pbr("dugme", (0.035, 0.028, 0.025), rough=0.35)
    for sx in (1, -1):
        ln = edge_line(g_outer, sx, XT, zt, XB, zb)
        band = placket(g_outer, ln, sx, 0.027, 0.0045, "Sila_HirkaKenar_%s" % ("L" if sx > 0 else "R"))
        set_mat(band, M_rib)
        extra.append(band)
        if sx > 0:
            for i in range(5):
                p = ln[int(1 + i * 4.2)]
                b = disc("Sila_Dugme%d" % i, (p[0] + 0.0125, p[1] - 0.0045 + 0.001, p[2]), (0.15, -1, 0), 0.0085, 0.003)
                copy_weights(band, b, 1)
                set_mat(b, M_btn)
                extra.append(b)
    set_mat(g_outer, M_knit)
    solidify(g_outer, 0.0035)
    g_outer.name = "Sila_Hirka"
    CUT = 0.62
else:
    # --- overshirt: jacket part of suit05; tee + jeans: suit02
    c = coords(g_outer)
    parts = split_loose(g_outer)
    print("SUIT05 parts", [(len(p), round(float(c[p, 2].min()), 2), round(float(c[p, 2].max()), 2), round(float(np.abs(c[p, 0]).max()), 2)) for p in parts])
    drop = np.ones(len(c), bool)
    for p in parts:
        if np.abs(c[p, 0]).max() > 0.45 or c[p, 2].min() > 1.2:          # shell with sleeves + collar
            drop[p] = False
    delete_verts(g_outer, drop)
    c = coords(g_inner)
    parts = split_loose(g_inner)
    print("SUIT02 parts", [(len(p), round(float(c[p, 2].min()), 2), round(float(c[p, 2].max()), 2), round(float(np.abs(c[p, 0]).max()), 2)) for p in parts])
    g_jean = dup(g_inner, "Alp_Kot")
    top = np.zeros(len(c), bool)
    for p in parts:
        if c[p, 2].min() > 0.6:
            top[p] = True
    delete_verts(g_jean, top)
    delete_verts(g_inner, ~top | (weights(g_inner, "lowerarm_l", "lowerarm_r") > 0.3))
    garments.append(g_jean)
    set_coords(g_inner, coords(g_inner) - vert_normals(g_inner) * 0.003)
    d, n = garment_tex("male_casualsuit02", (0.175, 0.18, 0.205), "alp_kazak", detail=0.0, ao=0.6)
    fine = value_noise(1024, 256, rng, 2)
    set_mat(g_inner, pbr("kazak", rough=0.95, img=d, nrm=n, spec=0.15, double=True))
    d2, _ = garment_tex("male_casualsuit02", (0.095, 0.095, 0.105), "alp_kot", detail=0.55, ao=0.7)
    set_mat(g_jean, pbr("kot", rough=0.85, img=d2, nrm=n, spec=0.25, double=True))
    g_inner.name = "Alp_Kazak"
    subdivide(g_jean)
    subdivide(g_outer)
    c = coords(g_outer)
    slim = 0.004 + 0.012 * np.clip(weights(g_outer, *ARM, "clavicle_l", "clavicle_r") * 1.3, 0, 1)
    set_coords(g_outer, c - vert_normals(g_outer) * slim[:, None])
    keep_outside(g_outer, [g_inner], 0.005)
    cut_sleeves(g_outer, 0.55, cuff=0.17, flare=0.007, ripple=0.004)
    d, n = garment_tex("male_casualsuit05", (0.225, 0.215, 0.175), "alp_gomlek", detail=0.45, ao=0.7)
    set_mat(g_outer, pbr("gomlek_haki", rough=0.9, img=d, nrm=n, spec=0.2, double=True))
    solidify(g_outer, 0.003)
    g_outer.name = "Alp_Gomlek"
    CUT = 0.55

# shoes
sd = os.path.join(MH, os.path.dirname(SPEC["shoes"]))
sf = [f for f in os.listdir(sd) if f.endswith(".png")]
sdif = next(f for f in sf if "diff" in f.lower() or "norm" not in f.lower() and "ao" not in f.lower())
a = resize(load_rgba(os.path.join(sd, sdif))[..., :3], 1024)
L = lum(a)[..., None]
if SILA:
    a = np.clip(L * 1.1, 0, 1) * np.array([0.42, 0.40, 0.40], np.float32)
else:
    a = np.clip(L * 1.25, 0, 1) * np.array([0.50, 0.36, 0.27], np.float32)
snrm = next((f for f in sf if "norm" in f.lower()), None)
set_mat(shoes, pbr("ayakkabi", rough=0.5, spec=0.4, double=True, img=to_image(ROLE + "_ayakkabi", a, TEX),
                   nrm=to_image(ROLE + "_ayakkabi_n", resize(load_rgba(os.path.join(sd, snrm))[..., :3], 1024), TEX, noncolor=True) if snrm else None))

# ================================================================== 4. trim the body under the clothes
bc = coords(body)
kill = np.zeros(len(bc), bool)
kill[BODY_N:] = True
hidden = weights(body, *[g.name for g in body.vertex_groups if g.name.startswith("Delete")]) > 0.5
fore = np.zeros(len(bc), bool)
for s in "lr":
    u, _ = arm_t(bc, s)
    fore |= (weights(body, "lowerarm_" + s, "hand_" + s) > 0.5) & (u > CUT - 0.16)
kill |= hidden & ~fore
scalp_keep = scalp_w.copy()
hairbase = dup(body, "hairbase")            # untouched copy used for growing hair
delete_verts(body, kill)


# ================================================================== 5. hair cards
def hair_texture(name, strips=8, size=1024):
    rgb = np.zeros((size, size, 3), np.float32)
    alpha = np.zeros((size, size), np.float32)
    v = np.linspace(0, 1, size)                       # 0 tip .. 1 root
    base = np.array([0.215, 0.150, 0.115] if SILA else [0.165, 0.125, 0.105], np.float32)
    rgb[:] = base * 0.75
    sw = size // strips
    for s in range(strips):
        for k in range(46):
            x0 = rng.uniform(0.10, 0.90)
            amp, fr, ph = rng.uniform(0.0, 0.05), rng.uniform(0.6, 2.2), rng.uniform(0, 6.28)
            tip = rng.uniform(0.0, 0.30) ** 1.3
            conv = 0.5 + (x0 - 0.5) * (0.55 + 0.45 * v)           # clump converges at the tip
            xs = (conv + amp * np.sin(fr * 6.28 * v + ph)) * sw + s * sw
            w = rng.uniform(1.0, 2.6) * np.clip((v - tip) / 0.25, 0, 1) ** 0.6
            col = base * rng.uniform(0.65, 1.55)
            for y in np.nonzero(v > tip)[0]:
                a0, a1 = int(xs[y] - w[y]), int(xs[y] + w[y]) + 1
                a0, a1 = max(a0, s * sw + 1), min(a1, (s + 1) * sw - 1)
                if a1 > a0:
                    alpha[y, a0:a1] = 1
                    rgb[y, a0:a1] = col * (0.80 + 0.25 * v[y])
    return to_image(name, np.concatenate([rgb, alpha[..., None]], 2), TEX, "PNG")


def grow_hair():
    hb = hairbase
    hb.data.calc_loop_triangles()
    P = coords(hb)
    N = vert_normals(hb)
    tris = np.array([t.vertices[:] for t in hb.data.loop_triangles])
    tris = tris[(tris < BODY_N).all(1)]
    sc = scalp_keep[tris].min(1) > 0.5
    if SILA:
        pass
    st = tris[sc]
    area = np.linalg.norm(np.cross(P[st[:, 1]] - P[st[:, 0]], P[st[:, 2]] - P[st[:, 0]]), axis=1)
    obst_v, obst_f = [Vector(p) for p in P[:BODY_N]], [tuple(int(i) for i in t) for t in tris]
    for g in ([g_outer, g_blouse] if SILA else []):
        off = len(obst_v)
        obst_v += [v.co.copy() for v in g.data.vertices]
        obst_f += [tuple(i + off for i in p.vertices) for p in g.data.polygons]
    bvh = BVHTree.FromPolygons(obst_v, obst_f)
    n_cards = 950 if SILA else 1500
    pick = rng.choice(len(st), n_cards, p=area / area.sum())
    r1, r2 = rng.random(n_cards), rng.random(n_cards)
    s1 = np.sqrt(r1)
    bar = np.stack([1 - s1, s1 * (1 - r2), s1 * r2], 1)
    roots = (P[st[pick]] * bar[..., None]).sum(1)
    nors = (N[st[pick]] * bar[..., None]).sum(1)
    nors /= np.linalg.norm(nors, axis=1, keepdims=True)
    sx0, sx1 = roots[:, 0].min(), roots[:, 0].max()
    fy = float(eye_c[:, 1].min())
    chin_z = EYE_Z - 0.115
    V, F, U, NR = [], [], [], []
    down = np.array([0, 0, -1.0])
    for i in range(n_cards):
        p, n = roots[i].copy(), nors[i]
        layer = rng.random()
        part = 0.012 + rng.normal(0, 0.006)
        up = np.clip((p[2] - (EYE_Z + 0.02)) / 0.09, 0, 1)            # 1 at the crown, 0 at the sides
        front = np.clip((HEAD_C[1] - 0.02 - p[1]) / 0.06, 0, 1)
        sgn = 1.0 if p[0] > part else -1.0
        if SILA:
            seg, steps = 0.0125, 30
            bk = np.clip((p[1] - HEAD_C[1] + 0.02) / 0.05, 0, 1)            # back of the head falls straight
            comb = np.array([sgn * (0.9 + 0.4 * front) * (1 - 0.92 * bk) + rng.normal(0, 0.18), 0.55 - 0.35 * front, -0.2 - 0.5 * bk])
            v = n * (0.22 + 0.16 * layer) + comb * 0.8
            zend = B["neck_01"][0].z - 0.005 + rng.uniform(-0.055, 0.035)
            off = 0.004 + 0.014 * layer
            grav, amp, wl = 0.17, rng.uniform(0.005, 0.010), rng.uniform(0.055, 0.085)
            width = rng.uniform(0.013, 0.022)
        else:
            ln = (0.030 + 0.034 * up + 0.012 * front) * rng.uniform(0.8, 1.15)
            steps = 10
            seg = ln / steps
            sweep = np.array([0.45 * (0.6 if p[0] > -0.02 else -0.6), -0.55 * front * up + 0.55 * (1 - front), 0.15 * up - 0.9 * (1 - up)])
            v = n * (0.12 + 0.20 * up) + sweep * 0.95 + rng.normal(0, 0.09, 3)
            zend, off = -9, 0.003 + 0.014 * layer * (0.40 + 0.60 * up)
            grav, amp, wl = 0.19, rng.uniform(0.0030, 0.0055), rng.uniform(0.030, 0.046)
            width = rng.uniform(0.010, 0.016)
        v /= np.linalg.norm(v)
        path = [p - n * 0.003]
        left = 99
        for k in range(steps):
            left -= 1
            if left < 0:
                break
            v = v * (1 - grav) + down * grav
            v /= np.linalg.norm(v)
            q = path[-1] + v * seg
            loc, nn, idx, dist = bvh.find_nearest(Vector(q))
            if loc is not None:
                sd = (Vector(q) - loc).dot(nn)
                want = off * min(1.0, (k + 1) / 3)
                if sd < want and dist < 0.06:
                    if SILA and q[2] < B["neck_01"][0].z + 0.02:
                        want = min(want, 0.008)                         # rests on the shoulder, then ends
                        left = min(left, 3)
                    q = np.array(loc + nn * want)
            if SILA and q[1] < fy + 0.075 and chin_z - 0.06 < q[2] < EYE_Z + 0.055:
                lim = 0.066 + 0.012 * layer                             # keep the face free
                if abs(q[0]) < lim:
                    q[0] = lim * (1 if q[0] * sgn >= 0 else -1) * sgn if abs(q[0]) > 1e-4 else lim * sgn
                q[1] = max(q[1], fy + 0.028)
            dv = q - path[-1]
            v = dv / max(np.linalg.norm(dv), 1e-6)
            path.append(q)
            if q[2] < zend:
                break
        path = np.array(path)
        m = len(path)
        if m < 3:
            continue
        tan = np.gradient(path, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
        axis_pt = np.stack([np.zeros(m), np.full(m, HEAD_C[1]), np.minimum(path[:, 2], HEAD_C[2])], 1)
        out = path - axis_pt
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
        wv = np.cross(tan, out)
        wv /= np.maximum(np.linalg.norm(wv, axis=1, keepdims=True), 1e-6)
        t = np.linspace(0, 1, m)
        s_len = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        # neighbouring cards share a phase, so waves read as locks and not as noise
        ph = 9.0 * math.sin(roots[i][0] * 38) + 7.0 * math.cos(roots[i][1] * 33 + roots[i][2] * 21) + rng.normal(0, 0.5)
        env = np.clip(t * 2.2, 0, 1) * (0.7 + 0.5 * t)
        a = 2 * np.pi * s_len / wl + ph
        path = path + wv * (amp * env * np.sin(a))[:, None] + out * (amp * 0.75 * env * (np.cos(a) + 0.4))[:, None]
        tw = 0.45 * np.sin(a * 0.5 + ph) * t + rng.normal(0, 0.25)
        side = wv * np.cos(tw)[:, None] + out * np.sin(tw)[:, None]
        w = width * (0.75 + 0.45 * np.sin(np.pi * np.clip(t * 0.9 + 0.1, 0, 1))) * 0.5
        s = rng.integers(0, 8)
        base = len(V)
        v0 = 1.0 - 0.0
        for k in range(m):
            V.append(path[k] - side[k] * w[k])
            V.append(path[k] + side[k] * w[k])
            vv = 0.995 - 0.99 * t[k]
            U.append(((s + 0.02) / 8, vv))
            U.append(((s + 0.98) / 8, vv))
            nn = out[k] * 0.85 + np.cross(side[k], tan[k]) * 0.0 + np.array([0, 0, 0.15])
            nn /= np.linalg.norm(nn)
            NR += [nn - side[k] * 0.25, nn + side[k] * 0.25]
            if k:
                b = base + 2 * k
                F.append((b - 2, b - 1, b + 1, b))
    o = new_mesh(ROLE.capitalize() + "_Sac", V, F, U)
    NR = np.array(NR)
    NR /= np.linalg.norm(NR, axis=1, keepdims=True)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.normals_split_custom_set_from_vertices([tuple(q) for q in NR])
    g = o.vertex_groups.new(name="head")
    g2 = o.vertex_groups.new(name="neck_01")
    zc, z1 = EYE_Z - 0.10, B["neck_01"][0].z
    for vtx in o.data.vertices:
        k = float(np.clip((zc - vtx.co.z) / max(zc - z1, 1e-3), 0, 1)) * 0.45 if SILA else 0.0
        g.add([vtx.index], 1 - k, "REPLACE")
        if k > 0:
            g2.add([vtx.index], k, "REPLACE")
    set_mat(o, pbr("sac", rough=0.72, spec=0.18, img=hair_texture(ROLE + "_sac"), alpha=True, double=True))
    return o


hair = grow_hair()
bpy.data.objects.remove(hairbase, do_unlink=True)


# ================================================================== 6. wrist accessories
def wrist_ring(name, side, t, thick, width, seg=28):
    """Band that follows the real wrist cross-section."""
    h, e = (Vector(x) for x in B["lowerarm_" + side])
    d = (e - h).normalized()
    c0 = h + (e - h) * t
    bvh = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])
    a = d.orthogonal().normalized()
    b = d.cross(a)
    vs, uv, fs = [], [], []
    prof = [(-0.5, 0.0), (-0.5, 1.0), (0.5, 1.0), (0.5, 0.0)]
    for k in range(seg + 1):
        an = 2 * math.pi * k / seg
        r = a * math.cos(an) + b * math.sin(an)
        rad = 0.0
        for q in (-0.5, 0, 0.5):
            org = c0 + d * width * q
            hit = bvh.ray_cast(org + r * 0.09, -r, 0.09)
            if hit[0] is not None:
                rad = max(rad, (hit[0] - org).length)
        rad = (rad or 0.028) + 0.0012
        for q, tq in prof:
            vs.append(c0 + d * width * q + r * (rad + thick * tq))
            uv.append((k / seg, 0.5 + q))
    for k in range(seg):
        for j in range(3):
            i = k * 4 + j
            fs.append((i, i + 1, i + 5, i + 4))
    o = new_mesh(name, vs, fs, uv)
    o.vertex_groups.new(name="lowerarm_" + side).add(list(range(len(vs))), 1.0, "REPLACE")
    return o, c0, d


if SILA:
    band, _, _ = wrist_ring("Sila_Bileklik", "l", 0.90, 0.0008, 0.019)
    set_mat(band, pbr("bileklik", (0.90, 0.90, 0.87), rough=0.45, double=True))
    extra.append(band)
else:
    strap, c0, d = wrist_ring("Alp_SaatKayis", "l", 0.86, 0.0022, 0.017)
    set_mat(strap, pbr("saat_kayis", (0.075, 0.045, 0.03), rough=0.65, double=True))
    extra.append(strap)
    # outer side of the wrist = away from the body
    hd = Vector(B["hand_l"][1]) - Vector(B["hand_l"][0])
    pn = (Vector(B["index_01_l"][0]) - Vector(B["hand_l"][0])).cross(Vector(B["pinky_01_l"][0]) - Vector(B["hand_l"][0])).normalized()
    if pn.x < 0:
        pn = -pn
    pn = (pn - d * pn.dot(d)).normalized()
    far = max(((v.co - c0) - d * (v.co - c0).dot(d)).dot(pn) for v in strap.data.vertices)
    case = disc("Alp_SaatKasa", c0 + pn * (far - 0.002), pn, 0.0195, 0.0085, 28)
    set_mat(case, pbr("saat_kasa", (0.45, 0.45, 0.46), rough=0.3, metal=1.0))
    dial = disc("Alp_SaatKadran", c0 + pn * (far + 0.0052), pn, 0.0165, 0.0012, 28)
    set_mat(dial, pbr("saat_kadran", (0.02, 0.02, 0.025), rough=0.12))
    for q in (case, dial):
        q.vertex_groups.new(name="lowerarm_l").add(list(range(len(q.data.vertices))), 1.0, "REPLACE")
        extra.append(q)

# ================================================================== 7. final mesh clean-up + skin binding
everything = [body, eyes, brows, lashes, shoes, hair] + garments + extra
body.name = ROLE.capitalize() + "_Beden"
eyes.name, brows.name, lashes.name = (ROLE.capitalize() + s for s in ("_Goz", "_Kas", "_Kirpik"))
shoes.name = ROLE.capitalize() + "_Ayakkabi"
tot = 0
for o in everything:
    for g in list(o.vertex_groups):
        if g.name not in B:
            o.vertex_groups.remove(g)
    if o is not hair:
        for p in o.data.polygons:
            p.use_smooth = True
    select_only(o)
    if o.vertex_groups:
        bpy.ops.object.vertex_group_limit_total(limit=4)
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    for k in list(o.keys()):
        del o[k]
    o.data.calc_loop_triangles()
    tot += len(o.data.loop_triangles)
    print("MESH", o.name, len(o.data.loop_triangles), "tris")
print("TOTAL TRIS", tot)

# join everything that shares a material, keep the mesh count low
def join(objs, name):
    select_only(*objs)
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]

btns = [o for o in extra if o.name.startswith("Sila_Dugme")]
if btns:
    join(btns, "Sila_Dugmeler")
bands = [o for o in bpy.data.objects if o.name.startswith("Sila_HirkaKenar")]
if bands:
    join(bands, "Sila_HirkaKenar")
objs = [o for o in bpy.data.objects if o.type == "MESH"]
for o in objs:
    o.parent = rig
    m = o.modifiers.new("Armature", "ARMATURE")
    m.object = rig
rig.name = ROLE.capitalize() + "_Rig"

# ================================================================== 8. animation
REST = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
PAR = {b.name: (b.parent.name if b.parent else None) for b in rig.data.bones}
ORDER = [b.name for b in rig.data.bones]
LEN = {n: (B[n][1] - B[n][0]).length for n in B}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
I = Quaternion()


def q(axis, deg):
    return Quaternion(axis, math.radians(deg))


class Pose:
    """Rotations are deltas in armature space relative to the (already posed) parent."""

    def __init__(self):
        self.d = {}
        self.loc = Vector()

    def rot(self, bone, *qs):
        for r in qs:
            self.d[bone] = r @ self.d.get(bone, I)

    def acc(self, bone):
        chain = []
        while bone:
            chain.append(bone)
            bone = PAR[bone]
        r = I.copy()
        for b in reversed(chain):
            r = r @ self.d.get(b, I)
        return r

    def head(self, bone):
        chain, b = [], bone
        while b:
            chain.append(b)
            b = PAR[b]
        chain.reverse()
        r, p = I.copy(), Vector(B[chain[0]][0])
        for i, b in enumerate(chain):
            if i:
                p = p + r @ (Vector(B[b][0]) - Vector(B[chain[i - 1]][0]))
            if b == "pelvis":
                p = p + self.loc
            r = r @ self.d.get(b, I)
        return p

    def aim(self, bone, to, child=None):
        """Point bone (head -> tail/child head) towards a world direction."""
        pr = self.acc(PAR[bone])
        end = Vector(B[child][0]) if child else Vector(B[bone][1])
        cur = (end - Vector(B[bone][0])).normalized()
        self.d[bone] = cur.rotation_difference(pr.inverted() @ Vector(to).normalized())

    def ik(self, up, low, end, target, pole):
        s = self.head(up)
        a = (Vector(B[low][0]) - Vector(B[up][0])).length
        b = (Vector(B[end][0]) - Vector(B[low][0])).length
        t = Vector(target) - s
        L = min(max(t.length, abs(a - b) + 1e-3), a + b - 1e-3)
        dr = t.normalized()
        ca = (a * a + L * L - b * b) / (2 * a * L)
        pl = Vector(pole)
        pl = (pl - dr * pl.dot(dr)).normalized()
        mid = s + dr * (a * ca) + pl * (a * math.sqrt(max(0.0, 1 - ca * ca)))
        self.aim(up, mid - s, low)
        self.aim(low, (s + dr * L) - mid, end)

    def key(self, act_frame):
        for n in ORDER:
            pb = rig.pose.bones[n]
            pb.rotation_mode = "QUATERNION"
            R = REST[n].to_quaternion()
            r = R.inverted() @ self.d.get(n, I) @ R
            prev = LASTQ.get(n)
            if prev is not None and prev.dot(r) < 0:
                r.negate()
            LASTQ[n] = r.copy()
            pb.rotation_quaternion = r
            pb.keyframe_insert("rotation_quaternion", frame=act_frame)
            if n == "pelvis":
                pb.location = REST[n].inverted() @ self.loc
                pb.keyframe_insert("location", frame=act_frame)


LASTQ = {}


def palm_normal(s):
    a = (Vector(B["index_01_" + s][0]) - Vector(B["hand_" + s][0])).cross(Vector(B["pinky_01_" + s][0]) - Vector(B["hand_" + s][0]))
    return (a if s == "l" else -a).normalized()


FINGERS = ["index", "middle", "ring", "pinky"]


def curl(p, s, deg, thumb=10):
    """Close the fingers towards the palm."""
    pn = palm_normal(s)
    for f in FINGERS:
        for k, m in ((1, 1.0), (2, 1.1), (3, 0.7)):
            n = "%s_0%d_%s" % (f, k, s)
            d = (Vector(B[n][1]) - Vector(B[n][0])).normalized()
            ax = d.cross(PALM_IN[s]).normalized()
            dg = deg[FINGERS.index(f)] if isinstance(deg, (list, tuple)) else deg
            p.rot(n, q(ax, dg * m))
    for k in (2, 3):
        n = "thumb_0%d_%s" % (k, s)
        d = (Vector(B[n][1]) - Vector(B[n][0])).normalized()
        tgt = (Vector(B["middle_01_" + s][0]) - Vector(B[n][0])).normalized()
        p.rot(n, q(d.cross(tgt).normalized(), thumb))


# palm side: fingers rest slightly curled, so the finger tips deviate towards the palm
PALM_IN = {}
for s in "lr":
    m0, m3 = Vector(B["middle_01_" + s][0]), Vector(B["middle_03_" + s][1])
    w0 = Vector(B["hand_" + s][0])
    d = (m0 - w0).normalized()
    dev = (m3 - m0) - d * (m3 - m0).dot(d)
    pn = palm_normal(s)
    PALM_IN[s] = pn if pn.dot(dev) > 0 else -pn


def stance(p, arm_swing=(0.0, 0.0), br=0.0):
    """Relaxed upright stance: arms hang, forearms slightly bent and turned in."""
    for s, sg, sw in (("l", 1, arm_swing[0]), ("r", -1, arm_swing[1])):
        p.rot("clavicle_" + s, q(Y, 4 * sg))
        out = 0.17 if SILA else 0.21
        up = Vector((sg * out, 0.05, -1)).normalized()
        up = q(X, -sw) @ up
        p.aim("upperarm_" + s, up, "lowerarm_" + s)
        lo = q(X, -sw * 1.15 - 13) @ Vector((sg * 0.05, 0.0, -1)).normalized()
        p.aim("lowerarm_" + s, lo, "hand_" + s)
        # turn the palm towards the thigh: twist forearm + hand around their own axis
        acc = p.acc("lowerarm_" + s)
        cur = acc @ PALM_IN[s]
        want = Vector((-sg, 0.25, 0))
        ax = lo.normalized()
        c1 = (cur - ax * cur.dot(ax)).normalized()
        c2 = (want - ax * want.dot(ax)).normalized()
        ang = math.atan2(ax.dot(c1.cross(c2)), c1.dot(c2))
        pr = p.acc(PAR["lowerarm_" + s])
        p.d["lowerarm_" + s] = pr.inverted() @ Quaternion(ax, ang * 0.55) @ pr @ p.d["lowerarm_" + s]
        pr = p.acc("lowerarm_" + s)
        hd = (q(X, -sw * 1.0 - 6) @ Vector((sg * 0.02, 0, -1))).normalized()
        rest = (Vector(B["middle_01_" + s][0]) - Vector(B["hand_" + s][0])).normalized()
        r0 = (pr @ rest).rotation_difference(hd)
        cur = r0 @ pr @ PALM_IN[s]
        c1 = (cur - hd * cur.dot(hd)).normalized()
        c2 = (want - hd * want.dot(hd)).normalized()
        ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
        w = Quaternion(hd, ang) @ r0
        p.d["hand_" + s] = pr.inverted() @ w @ pr
        curl(p, s, [10, 14, 17, 20], 6)
    p.rot("spine_03", q(X, -br * 0.9))
    p.rot("neck_01", q(X, 3 + br * 0.4))


TAU = 2 * math.pi
# legs stand closer together than in the rest pose
def legs_neutral(p, tw=1.0):
    for s, sg in (("l", 1), ("r", -1)):
        hip, ank = Vector(B["thigh_" + s][0]), Vector(B["foot_" + s][0])
        p.ik("thigh_" + s, "calf_" + s, "foot_" + s, Vector((sg * (0.088 if SILA else 0.10), ank.y, ank.z)), (sg * 0.12, -1, 0))
        r = p.acc("calf_" + s)
        p.d["foot_" + s] = r.inverted() @ q(Z, sg * 6)


def a_idle(t):
    p = Pose()
    br = math.sin(TAU * t * 2)
    sway = math.sin(TAU * t)
    p.loc = Vector((0.006 * sway, 0, -0.004))
    p.rot("spine_01", q(Y, -0.6 * sway))
    if SILA:                                    # guarded: shoulders slightly drawn in, head a little low
        p.rot("spine_03", q(X, 2.5))
    else:                                       # weight slightly forward
        p.rot("spine_01", q(X, 2.0))
    legs_neutral(p)
    stance(p, (0.8 * sway, -0.8 * sway), br)
    p.rot("head", q(Z, 3.0 * math.sin(TAU * t + 0.8)), q(X, (3.0 if SILA else 1.0) + 0.8 * math.sin(TAU * t * 2 + 1)))
    return p


STRIDE = 0.72 if SILA else 0.80


def a_walk(t):
    p = Pose()
    p.loc = Vector((0.012 * math.sin(TAU * t), 0, -0.018 + 0.010 * math.cos(2 * TAU * t)))
    p.rot("pelvis", q(Z, 4 * math.cos(TAU * t)))
    p.rot("spine_01", q(Z, -4 * math.cos(TAU * t)))
    p.rot("spine_03", q(Z, -4 * math.cos(TAU * t)), q(X, 2.5))
    for s, sg, ph in (("l", 1, t), ("r", -1, t + 0.5)):
        u = ph % 1.0
        ank = Vector(B["foot_" + s][0])
        st = 0.60                                # stance share of the cycle
        if u < st:                               # foot planted, moves backwards at constant speed
            k = u / st
            y = -STRIDE * st * 0.5 + STRIDE * st * k
            z = 0.045 * max(0.0, (k - 0.72) / 0.28) ** 1.5
            pitch = -14 * max(0.0, 1 - k / 0.18) + 28 * max(0.0, (k - 0.68) / 0.32)
        else:                                    # swing
            k = (u - st) / (1 - st)
            e = k * k * (3 - 2 * k)
            y = STRIDE * st * 0.5 - STRIDE * st * e
            z = 0.045 * (1 - k) ** 2 + 0.075 * math.sin(math.pi * k)
            pitch = 28 * (1 - k) ** 1.5 - 14 * k ** 2
        p.ik("thigh_" + s, "calf_" + s, "foot_" + s, Vector((sg * 0.075, ank.y + y, ank.z + z)), (sg * 0.05, -1, 0))
        r = p.acc("calf_" + s)
        p.d["foot_" + s] = r.inverted() @ q(X, pitch) @ q(Z, sg * 5)
        if u < st:
            p.rot("ball_" + s, q(X, -22 * max(0.0, (u / st - 0.72) / 0.28)))
    sw = 13 * math.cos(TAU * t)
    stance(p, (-sw, sw))
    p.rot("head", q(Z, 1.5 * math.cos(TAU * t)), q(X, 2))
    return p


def ear(p, s):
    hq = p.acc("head")
    e = Vector(((1 if s == "l" else -1) * EAR.x, EAR.y, EAR.z))
    return p.head("head") + hq @ (e - Vector(B["head"][0]))


hv = [v.co for v in body.data.vertices if abs(v.co.z - (EYE_Z - 0.012)) < 0.012]
EAR = Vector((max(v.x for v in hv), HEAD_C[1] + 0.005, EYE_Z - 0.018))


def handset_frame(p):
    """Where the handset (ahize.glb: long axis +Z, cups face +Y) sits at the right ear, armature space."""
    hq = p.acc("head")
    z = hq @ Vector((-0.10, 0.56, 0.82)).normalized()           # mouth piece goes down and forward along the cheek
    y = hq @ Vector((1, 0, 0))
    y = (y - z * y.dot(z)).normalized()
    R = Matrix((y.cross(z), y, z)).transposed()
    return R, ear(p, "r") - R @ Vector((0, 0.027, 0.080))


def a_phone(t):
    p = Pose()
    br = math.sin(TAU * t * 2)
    sway = math.sin(TAU * t)
    p.loc = Vector((0.004 * sway, 0, -0.004))
    p.rot("spine_03", q(X, 3 if SILA else 2))
    legs_neutral(p)
    stance(p, (0.5 * sway, 0), br)
    p.rot("head", q(Y, -5), q(Z, 2.0 * sway), q(X, 5 + 0.8 * br))
    # right hand carries the handset: wrist below/behind the ear, fingers along the grip
    R, o = handset_frame(p)
    grip = o + R @ Vector((0, -0.020, -0.006))                  # centre of the handset grip
    hd = Vector((0.10, -0.42, 0.90)).normalized()               # knuckles cross the grip at a slant
    wrist = grip - hd * 0.082 + Vector((-0.030, 0.0, 0.0))
    p.d["upperarm_r"] = I
    p.d["lowerarm_r"] = I
    p.ik("upperarm_r", "lowerarm_r", "hand_r", wrist, (-0.42, -0.85, -1))
    pr = p.acc("lowerarm_r")
    rest = (Vector(B["middle_01_r"][0]) - Vector(B["hand_r"][0])).normalized()
    r0 = (pr @ rest).rotation_difference(hd)
    want = Vector((1, -0.35, 0))                                # palm faces the cheek
    cur = r0 @ pr @ PALM_IN["r"]
    c1 = (cur - hd * cur.dot(hd)).normalized()
    c2 = (want - hd * want.dot(hd)).normalized()
    ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
    # half of the twist is taken by the forearm so the wrist does not candy-wrap
    lo = (p.head("hand_r") - p.head("lowerarm_r")).normalized()
    pu = p.acc("upperarm_r")
    p.d["lowerarm_r"] = pu.inverted() @ Quaternion(lo, ang * 0.5) @ pu @ p.d["lowerarm_r"]
    pr = p.acc("lowerarm_r")
    r0 = (pr @ rest).rotation_difference(hd)
    cur = r0 @ pr @ PALM_IN["r"]
    c1 = (cur - hd * cur.dot(hd)).normalized()
    ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
    p.d["hand_r"] = pr.inverted() @ Quaternion(hd, ang) @ r0 @ pr
    for f in FINGERS + ["thumb"]:
        for k in (1, 2, 3):
            p.d.pop("%s_0%d_r" % (f, k), None)
    curl(p, "r", [44, 46, 48, 50], 16)
    return p


def a_sit(t):
    p = Pose()
    br = math.sin(TAU * t * 2)
    p.rot("spine_01", q(X, 7))
    p.rot("spine_03", q(X, 8 + 0.8 * br))
    p.rot("neck_01", q(X, 6))
    p.rot("head", q(X, 4), q(Z, 1.5 * math.sin(TAU * t)))
    for s, sg in (("l", 1), ("r", -1)):
        p.aim("thigh_" + s, (sg * 0.16, -1, -0.02), "calf_" + s)
        p.aim("calf_" + s, (sg * 0.02, 0.06, -1), "foot_" + s)
        r = p.acc("calf_" + s)
        p.d["foot_" + s] = r.inverted() @ q(Z, sg * 8)
        knee = p.head("calf_" + s)
        hip = p.head("thigh_" + s)
        tgt = hip.lerp(knee, 0.72) + Vector((-sg * 0.01, 0, 0.105))
        p.ik("upperarm_" + s, "lowerarm_" + s, "hand_" + s, tgt, (sg * 0.7, 0.7, -0.5))
        pr = p.acc("lowerarm_" + s)
        rest = (Vector(B["middle_01_" + s][0]) - Vector(B["hand_" + s][0])).normalized()
        hd = Vector((-sg * 0.35, -1, -0.12)).normalized()
        r0 = (pr @ rest).rotation_difference(hd)
        cur = r0 @ pr @ PALM_IN[s]
        want = Vector((0, 0, -1))
        c1 = (cur - hd * cur.dot(hd)).normalized()
        c2 = (want - hd * want.dot(hd)).normalized()
        ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
        lo = (p.head("hand_" + s) - p.head("lowerarm_" + s)).normalized()
        pu = p.acc("upperarm_" + s)
        p.d["lowerarm_" + s] = pu.inverted() @ Quaternion(lo, ang * 0.5) @ pu @ p.d["lowerarm_" + s]
        pr = p.acc("lowerarm_" + s)
        r0 = (pr @ rest).rotation_difference(hd)
        cur = r0 @ pr @ PALM_IN[s]
        c1 = (cur - hd * cur.dot(hd)).normalized()
        ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
        p.d["hand_" + s] = pr.inverted() @ Quaternion(hd, ang) @ r0 @ pr
        curl(p, s, [12, 14, 16, 18], 5)
    return p


# extra (non-deforming) bone: carries the handset with the right hand. BoneAttachment3D in Godot uses it as is.
_p = a_phone(0)
_R, _o = handset_frame(_p)
_q = _p.acc("hand_r").inverted()
_M = Matrix.Translation(Vector(B["hand_r"][0]) + _q @ (_o - _p.head("hand_r"))) @ (_q.to_matrix() @ _R).to_4x4()
select_only(rig)
bpy.ops.object.mode_set(mode="EDIT")
_b = rig.data.edit_bones.new("ahize_r")
_b.head, _b.tail = (0, 0, 0), (0, 0.05, 0)
_b.matrix = _M
_b.parent = rig.data.edit_bones["hand_r"]
_b.use_deform = False
bpy.ops.object.mode_set(mode="OBJECT")
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"

sc = bpy.context.scene
sc.render.fps = 30
rig.animation_data_create()
acts = {}
for name, frames, fn, step in (("idle", 150, a_idle, 5), ("walk", 36, a_walk, 1), ("phone", 150, a_phone, 5), ("sit", 150, a_sit, 5)):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data.action = act
    LASTQ.clear()
    for f in range(0, frames + 1, step):
        fn(f / frames).key(f)
    acts[name] = act
    tr = rig.animation_data.nla_tracks.new()
    tr.name = name
    tr.strips.new(name, 0, act).name = name
    tr.mute = True
rig.animation_data.action = None

# ================================================================== 9. preview + export
def show(name, frame):
    rig.animation_data.action = acts[name]
    if hasattr(rig.animation_data, "action_slot") and acts[name].slots:
        rig.animation_data.action_slot = acts[name].slots[0]
    sc.frame_set(frame)


if PREV:
    studio()
    ez = EYE_Z
    show("idle", 0)
    shot(PREV + "/%s_front.png" % ROLE, (0, 0, HEIGHT * 0.5), (0, -4.2, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_side.png" % ROLE, (0, 0, HEIGHT * 0.5), (4.2, 0, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_back.png" % ROLE, (0, 0, HEIGHT * 0.5), (0.6, 4.2, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_face.png" % ROLE, (0, 0, ez - 0.03), (0.22, -0.95, ez), 75, (620, 860))
    show("walk", 4)
    shot(PREV + "/%s_walk.png" % ROLE, (0, 0, HEIGHT * 0.5), (3.2, -2.7, HEIGHT * 0.55), 62, (480, 860))
    show("phone", 0)
    hs = os.path.join(PREV, "..", "glbp", "ahize.glb")
    if os.path.exists(hs):
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=hs)
        bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o not in old]:
            o.name = "prev_" + o.name
            o.parent = None
            o.matrix_world = rig.matrix_world @ rig.pose.bones["ahize_r"].matrix
    shot(PREV + "/%s_phone.png" % ROLE, (0, 0, HEIGHT * 0.8), (-1.3, -1.7, ez), 62, (620, 860))
    for o in [o for o in bpy.data.objects if o.name.startswith("prev_Ahize")]:
        bpy.data.objects.remove(o, do_unlink=True)
    show("sit", 0)
    shot(PREV + "/%s_sit.png" % ROLE, (0, -0.2, HEIGHT * 0.5), (2.2, -3.2, HEIGHT * 0.6), 58, (480, 860))
    for o in [o for o in bpy.data.objects if o.name.startswith("prev_")]:
        bpy.data.objects.remove(o, do_unlink=True)
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.location = (0, 0, 0)
sc.frame_set(0)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS",
                          export_image_format="AUTO", export_jpeg_quality=88, export_yup=True, export_apply=False,
                          export_skins=True, export_morph=False, export_tangents=False, export_force_sampling=True,
                          export_def_bones=False)
print("EXPORTED", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")
if PREV:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PREV, ROLE + ".blend"))
