"""Builds the rigged character GLB files.

blender -b --python tools/3d/build_character.py -- <sila|alp|nuray|zeki|baris|a name from npc_specs.py> <mh_assets_dir> <out_glb> [preview_dir]

Needs: Blender 4.5 + MPFB 2.0.18 and the extracted MakeHuman CC0 packs
(makehuman_system_assets_cc0, pants01, shirts01). See assets/LICENSES.md.
Hair, garment cuts (cardigan, tunic, vest, hoodie), wristband, watches, badges, glasses, keyring and all
animations are generated here. sila/alp export idle, walk, phone, sit; the staff roles export idle, walk, talk.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ss_common import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:]
from npc_specs import NPCS
NAME, MH, OUT = argv[0], argv[1], argv[2]
NPC = NPCS.get(NAME, {})                    # supporting cast: one of the five base builds + differences
ROLE = NPC.get("base", NAME)
HAIR = NPC.get("hair_as", ROLE)
BUILD = NPC.get("build", ROLE)              # which clothes are made: a base build, or "suit"
HIRKA = NPC.get("hirka")                    # extra open cardigan over the base clothes
DROP = tuple(NPC.get("drop", ()))
PREV = argv[3] if len(argv) > 3 else None
TEX = os.path.join(os.path.dirname(OUT) if not PREV else PREV, "_tex_" + NAME)
SILA = ROLE == "sila"
FEM = ROLE in ("sila", "nuray")
PLAYER = ROLE in ("sila", "alp")
rng = np.random.default_rng({"sila": 417, "alp": 534, "nuray": 52, "zeki": 58, "baris": 24}[ROLE] + (0 if NAME == ROLE else sum(map(ord, NAME)) + NPC.get("seed", 0)))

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
        shoes="clothes/shoes04/shoes04.mhclo", shoe=(1.1, (0.42, 0.40, 0.40)),
        hair=(0.215, 0.150, 0.115), scalp=(0.185, 0.135, 0.108), brow=((0.13, 0.095, 0.075), 1.15)),
    "alp": dict(
        macro=dict(gender=1.0, age=0.53, muscle=0.42, weight=0.42, proportions=0.6, height=0.55),
        face={"head-rectangular": 0.3, "chin-width-incr": 0.1, "chin-prominent-incr": 0.15, "nose-hump-incr": 0.4,
              "nose-scale-vert-incr": 0.2, "l-eye-bag-incr": 0.4, "r-eye-bag-incr": 0.4, "eyebrows-trans-down": 0.3,
              "l-cheek-bones-incr": 0.3, "r-cheek-bones-incr": 0.3, "l-cheek-volume-decr": 0.35, "r-cheek-volume-decr": 0.35},
        skin="skins/young_caucasian_male/young_caucasian_male.mhmat", skin_tint=(0.95, 0.885, 0.825),
        brows="eyebrows/eyebrow009/eyebrow009.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes01/shoes01.mhclo", shoe=(1.25, (0.50, 0.36, 0.27)),
        hair=(0.165, 0.125, 0.105), scalp=(0.14, 0.11, 0.095), brow=((0.13, 0.095, 0.075), 1.2),
        beard=(1.0, (0.13, 0.10, 0.085))),
    # ~52, medium build, composed; chestnut low bun with a few silver strands
    "nuray": dict(
        macro=dict(gender=0.0, age=0.77, muscle=0.45, weight=0.58, proportions=0.5, height=0.52),
        face={"head-oval": 0.4, "nose-hump-incr": 0.3, "nose-scale-vert-incr": 0.25, "nose-point-width-decr": 0.1, "nose-width1-decr": 0.2,
              "mouth-angles-up": 0.50, "eyebrows-angle-up": 0.22, "mouth-laugh-lines-in": 0.35, "l-cheek-bones-incr": 0.35, "r-cheek-bones-incr": 0.35,
              "l-eye-bag-incr": 0.35, "r-eye-bag-incr": 0.35, "chin-prominent-incr": 0.15, "neck-double-incr": 0.10},
        skin="skins/middleage_caucasian_female/x.mhmat", skin_mix=("skins/old_caucasian_female", 0.62), skin_tint=(0.93, 0.86, 0.78),
        brows="eyebrows/eyebrow001/eyebrow001.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes04/shoes04.mhclo", shoe=(None, (0.86, 0.85, 0.82)),
        hair=(0.150, 0.098, 0.072), scalp=(0.120, 0.082, 0.064), brow=((0.10, 0.072, 0.058), 1.1),
        silver=(0.01, 0.01, 0.02, 0.02, 0.03, 0.03, 0.15, 0.20), silver_col=(0.40, 0.37, 0.35)),
    # late 50s, thin, narrow anxious face, thinning side-combed salt-and-pepper hair
    "zeki": dict(
        macro=dict(gender=1.0, age=0.77, muscle=0.34, weight=0.40, proportions=0.45, height=0.47),
        face={"head-rectangular": 0.35, "head-scale-horiz-decr": 0.35, "nose-hump-incr": 0.35, "nose-scale-vert-incr": 0.35, "nose-point-down": 0.25,
              "l-cheek-volume-decr": 0.5, "r-cheek-volume-decr": 0.5, "l-eye-bag-incr": 0.6, "r-eye-bag-incr": 0.6, "mouth-angles-down": 0.45,
              "mouth-laugh-lines-in": 0.5, "eyebrows-angle-down": 0.0, "eyebrows-angle-up": 0.5, "mouth-upperlip-volume-decr": 0.3},
        skin="skins/old_caucasian_male/x.mhmat", skin_tint=(0.90, 0.865, 0.835),
        brows="eyebrows/eyebrow009/eyebrow009.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes04/shoes04.mhclo", shoe=(1.1, (0.30, 0.29, 0.29)),
        hair=(0.20, 0.175, 0.16), scalp=(0.36, 0.30, 0.265), scalp_k=0.45, brow=((0.15, 0.128, 0.115), 1.9),
        beard=(0.38, (0.36, 0.34, 0.325)), silver=(0.45, 0.5, 0.4, 0.55, 0.5, 0.6, 0.7, 0.7)),
    # ~24, slim, soft tired face, short messy black hair, minimal stubble
    "baris": dict(
        macro=dict(gender=1.0, age=0.49, muscle=0.34, weight=0.36, proportions=0.6, height=0.54),
        face={"head-oval": 0.35, "nose-hump-incr": 0.2, "nose-scale-vert-incr": 0.15, "l-eye-bag-incr": 0.45, "r-eye-bag-incr": 0.45,
              "eyebrows-angle-up": 0.35, "eyebrows-trans-down": 0.15, "mouth-angles-down": 0.25, "mouth-lowerlip-volume-incr": 0.3,
              "l-eye-scale-incr": 0.2, "r-eye-scale-incr": 0.2, "l-cheek-volume-decr": 0.2, "r-cheek-volume-decr": 0.2},
        skin="skins/young_caucasian_male/young_caucasian_male.mhmat", skin_tint=(0.96, 0.905, 0.85),
        brows="eyebrows/eyebrow009/eyebrow009.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo",
        shoes="clothes/shoes02/shoes02.mhclo", shoe=(None, (0.74, 0.73, 0.70)),
        hair=(0.085, 0.070, 0.062), scalp=(0.080, 0.066, 0.058), brow=((0.07, 0.056, 0.05), 1.3),
        beard=(0.42, (0.13, 0.10, 0.085))),
}
SPEC = {**SPEC[NPC.get("like", ROLE)], **{k: v for k, v in SPEC[HAIR].items() if k in ("hair", "scalp", "scalp_k", "brow", "beard", "silver", "silver_col")}, **NPC.get("spec", {})}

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
if BUILD == "sila":
    g_blouse = add("clothes/female_elegantsuit01/female_elegantsuit01.mhclo")
    g_pants = add("clothes/toigo_wool_pants/toigo_wool_pants.mhclo")
    g_outer = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
    garments = [g_blouse, g_pants, g_outer]
elif BUILD == "alp":
    g_outer = add("clothes/male_casualsuit05/male_casualsuit05.mhclo")
    g_inner = add("clothes/male_casualsuit02/male_casualsuit02.mhclo")
    garments = [g_outer, g_inner]
elif BUILD == "nuray":
    g_outer = add("clothes/namuhekam_male_polo_shirt/namuhekam_male_polo_shirt.mhclo")
    g_pants = add("clothes/toigo_wool_pants/toigo_wool_pants.mhclo")
    garments = [g_outer, g_pants]
elif BUILD == "zeki":
    g_inner = add("clothes/male_casualsuit03/male_casualsuit03.mhclo")
    g_pants = add("clothes/toigo_wool_pants/toigo_wool_pants.mhclo")
    g_outer = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
    garments = [g_inner, g_pants, g_outer]
elif BUILD == "suit":
    g_suit = add("clothes/male_elegantsuit01/male_elegantsuit01.mhclo")
    garments = [g_suit]
    if "acik" in SPEC:                      # jacket worn open: own trousers, the front of shirt or knitwear is seen
        g_pants = add("clothes/toigo_wool_pants/toigo_wool_pants.mhclo")
        garments.append(g_pants)
    if "coat" in SPEC or "blazer" in SPEC:
        g_outer = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
        garments.append(g_outer)
else:
    g_inner = add("clothes/elvs_crude_t-shirt_male/elvs_crude_t-shirt_male.mhclo")
    g_pants = add("clothes/male_casualsuit02/male_casualsuit02.mhclo")
    g_outer = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
    garments = [g_inner, g_pants, g_outer]
if HIRKA and BUILD != "zeki":
    g_hirka = add("clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo")
    garments.append(g_hirka)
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
SK = 2048 if NAME == ROLE else 1024
skin = resize(load_rgba(os.path.join(skin_dir, diff))[..., :3], SK)
if SPEC.get("skin_mix"):
    d2 = os.path.join(MH, SPEC["skin_mix"][0])
    f2 = [f for f in os.listdir(d2) if "diffuse" in f.lower() and f.endswith(".png")][0]
    skin += (resize(load_rgba(os.path.join(d2, f2))[..., :3], SK) - skin) * SPEC["skin_mix"][1]
skin = skin * np.array(SPEC["skin_tint"], np.float32)
scalp_w = weights(body, "scalp")
if FEM:
    lips_w = weights(body, "lips")
    lm = blur(raster(body, lips_w, SK), 3)[..., None]
    skin = skin * (1 - lm * np.array([0.04, 0.12, 0.10], np.float32))
sm = blur(raster(body, scalp_w, SK), 10)[..., None]
strand = 0.75 + 0.5 * value_noise(SK, 256, rng, 3)[..., None]
sm = sm * SPEC.get("scalp_k", 1.0)
skin = skin * (1 - sm) + sm * np.array(SPEC["scalp"], np.float32) * strand
if "beard" in SPEC:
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
    k = (bmask * np.clip(0.26 + 0.52 * dots, 0, 0.86) * SPEC["beard"][0])[..., None]
    skin = skin * (1 - k) + k * np.array(SPEC["beard"][1], np.float32)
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


alpha_part(brows, SPEC["brow"][0], ROLE + "_brow", SPEC["brow"][1])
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


def rib_cuffs(o, mat, t_end, length=0.17, name="Hirka_Manset"):
    """Pushed-up knitted sleeve: a snug ribbed cuff over its end and soft folds gathered above it."""
    bvh = tree(o)
    N = 44
    for s in "lr":
        h, t = (Vector(x) for x in B["lowerarm_" + s])
        d = t - h
        L, ax = d.length, d.normalized()
        e1 = ax.cross(Vector((0, 1, 0))).normalized()
        e2 = ax.cross(e1)
        dirs = [e1 * math.cos(TAU_ * i / N) + e2 * math.sin(TAU_ * i / N) for i in range(N)]
        R = []
        for u in (t_end - length * 0.9, t_end - length * 0.5):
            r = []
            for q in dirs:
                hit = bvh.ray_cast(h + d * u, q, 0.12)
                r.append(hit[3] if hit[0] else np.nan)
            r = np.array(r)
            r[np.isnan(r)] = np.nanmean(r)
            for _ in range(6):
                r = r * 0.5 + (np.roll(r, 1) + np.roll(r, -1)) * 0.25
            R.append(0.45 * r + 0.55 * r.mean())
        r = np.minimum(R[0], R[1]) * 0.95
        prof = [(-length, -0.0015), (-length * 0.96, 0.0025), (-length * 0.6, 0.0022), (-length * 0.25, 0.0010), (0.0, 0.0010), (0.012, 0.0002), (0.014, -0.0015), (0.0, -0.0025), (-length * 0.5, -0.0025)]
        vs, uv, fs = [], [], []
        for j, (du, dr) in enumerate(prof):
            for i in range(N + 1):
                vs.append(h + d * (t_end + du) + dirs[i % N] * (r[i % N] + dr))
                uv.append((i / N * 3.0, j * 0.1))
        for j in range(len(prof) - 1):
            for i in range(N):
                a = j * (N + 1) + i
                fs.append((a, a + 1, a + N + 2, a + N + 1))
        c = new_mesh(name + "_" + s, vs, fs, uv)
        copy_weights(o, c)
        set_mat(c, mat)
        extra.append(c)
        # the sleeve itself: gathered above the cuff, tucked in under it
        co = coords(o)
        u, rad = arm_t(co, s)
        w = weights(o, "lowerarm_" + s, "hand_" + s, "upperarm_" + s) > 0.5
        rr = np.linalg.norm(rad, axis=1)
        rn = rad / np.maximum(rr, 1e-5)[:, None]
        an = np.arctan2(rad @ np.array(e2), rad @ np.array(e1))
        rc = np.interp(an % TAU_, np.arange(N + 1) * TAU_ / N, np.append(r, r[0]))
        x = (t_end - length - u) * L                   # metres above the cuff
        fold = np.clip(x / 0.008, 0, 1) * np.clip((0.115 - x) / 0.05, 0, 1)
        push = fold * (0.0035 + 0.0050 * np.sin(x * TAU_ / 0.027 + 1.1 * np.sin(an * 2 + (0.6 if s == "l" else 2.0))))
        new = rr + push
        under = (u > t_end - length * 0.93)
        new = np.where(under, np.minimum(new, rc - 0.0035), new)
        sel = w & (u > -0.35)
        co[sel] += (rn * (new - rr)[:, None])[sel]
        set_coords(o, co)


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
            wd = width[i] if hasattr(width, "__len__") else width
            q = Vector(p) + Vector((sx * wd * fx, 0, 0))
            hit = bvh.ray_cast(Vector((q.x, q.y - 0.12, q.z)), Vector((0, 1, 0)), 0.3) if fx > 0 else (None,)
            y = hit[0].y if hit[0] is not None else p[1] + abs(fx) * wd * 0.15
            vs.append((q.x, y - thick * ft, q.z))
            uv.append((fx * wd * 14, acc * 14))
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


def straight_legs(o, leg_r):
    """Straight trouser leg instead of the tapered original."""
    c = coords(o)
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
        r2 = r * (1 - k) + np.maximum(r, leg_r) * k
        lim = np.maximum(axx * sg - 0.006, 0.02)                 # do not cross the mid line
        f = r2 / np.maximum(r, 1e-4)
        dx2 = dx * f
        inner = dx2 * sg < 0
        dx2[inner] = np.maximum(np.abs(dx2[inner]) * -1, -lim[inner]) * sg
        c[sel, 0], c[sel, 1] = axx + dx2, axy + dy * f
        c[sel, 2] = np.where(z < 0.35, z - (0.35 - z) / 0.29 * (c[sel, 2].min() - 0.035), z)
    set_coords(o, c + vert_normals(o) * 0.004)
    smooth(o, 4, 0.5, mask=((coords(o)[:, 2] < 0.7) & (coords(o)[:, 2] > 0.09)).astype(np.float32))
    subdivide(o)


def tube(name, pts, r, seg=8, closed=False, flat=1.0):
    P = [Vector(p) for p in pts]
    n, vs, uv, fs, prev = len(P), [], [], [], None
    for i, p in enumerate(P):
        a = P[(i - 1) % n] if closed or i else P[0]
        b = P[(i + 1) % n] if closed or i < n - 1 else P[-1]
        tn = (b - a).normalized()
        sd = (prev - tn * prev.dot(tn)).normalized() if prev is not None else tn.orthogonal().normalized()
        prev = sd
        up = tn.cross(sd)
        rr = r[i] if isinstance(r, (list, tuple)) else r
        for k in range(seg):
            an = 2 * math.pi * k / seg
            vs.append(p + sd * math.cos(an) * rr + up * math.sin(an) * rr * flat)
            uv.append((k / seg, i / n))
    for i in range(n if closed else n - 1):
        for k in range(seg):
            j = (k + 1) % seg
            i2 = (i + 1) % n
            fs.append((i * seg + k, i * seg + j, i2 * seg + j, i2 * seg + k))
    if not closed:
        fs += [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    return new_mesh(name, vs, fs, uv)


def ball(C, ax, bx, cx, ra, rb, nt=10, np_=20):
    vs, fs = [], []
    for i in range(nt + 1):
        th = math.pi * i / nt
        for k in range(np_):
            ph = 2 * math.pi * k / np_
            vs.append(C + ax * math.cos(th) * ra + (bx * math.cos(ph) + cx * math.sin(ph)) * math.sin(th) * rb)
    for i in range(nt):
        for k in range(np_):
            j = (k + 1) % np_
            fs.append((i * np_ + k, (i + 1) * np_ + k, (i + 1) * np_ + j, i * np_ + j))
    return vs, fs, [(0.5, 0.5)] * len(vs)


TAU_ = 2 * math.pi


def tree(*obs):
    vs, fs = [], []
    for o in obs:
        k = len(vs)
        vs += [v.co.copy() for v in o.data.vertices]
        fs += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


def even_edges(o, xmin, it=14):
    """Smooths ragged boundary loops (arm holes) away from the middle of the garment."""
    def f(bm):
        vs = [v for v in bm.verts if v.is_boundary and abs(v.co.x) > xmin]
        for _ in range(it):
            new = {}
            for v in vs:
                nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
                if len(nb) == 2:
                    new[v] = v.co * 0.5 + (nb[0] + nb[1]) * 0.25
            for v, c in new.items():
                v.co = c
    edit(o, f)


def rigid(o, src, at):
    """The whole object follows one point of the garment."""
    v = min(src.data.vertices, key=lambda q: (q.co - Vector(at)).length_squared)
    o.vertex_groups.clear()
    for g in v.groups:
        n = src.vertex_groups[g.group].name
        if n in B:
            o.vertex_groups.new(name=n).add(list(range(len(o.data.vertices))), g.weight, "REPLACE")


def to_bone(o, bone):
    o.vertex_groups.clear()
    o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))), 1.0, "REPLACE")


def pocket(o, name, c, u, v, w, h, ray, lift=0.0022, n=10, reach=0.2):
    """Patch pocket projected on the garment, edges sewn down. reach: how far outside of c the projection starts."""
    bvh, c, u, v, ray = tree(o), Vector(c), Vector(u), Vector(v), Vector(ray).normalized()
    ts = [0.0, 0.03] + [0.03 + 0.94 * i / n for i in range(1, n)] + [0.97, 1.0]
    m, vs, uv, fs = len(ts), [], [], []
    for j, b in enumerate(ts):
        for i, a in enumerate(ts):
            q = c + u * (a - 0.5) * w + v * (b - 0.5) * h
            hit = bvh.ray_cast(q - ray * reach, ray, 2 * reach)
            edge = i in (0, m - 1) or j in (0, m - 1)
            y = hit[0] if hit[0] is not None else q
            vs.append(y - ray * (-0.003 if edge else lift + (0.0012 if b > 0.88 else 0)))
            uv.append((a * w * 9, b * h * 9))
    for j in range(m - 1):
        for i in range(m - 1):
            k = j * m + i
            fs.append((k, k + 1, k + m + 1, k + m))
    e = new_mesh(name, vs, fs, uv)
    nn = e.data.polygons[len(fs) // 2].normal
    if nn.dot(ray) > 0:
        e.data.flip_normals()
    copy_weights(o, e)
    return e


def id_card_img(name, band):
    """Plain staff card: neutral silhouette and unreadable print lines, no invented text."""
    H, W = 384, 256
    y, x = np.mgrid[0:H, 0:W]
    a = np.ones((H, W, 3), np.float32) * np.array([0.90, 0.90, 0.88], np.float32)
    a[H - 52:] = band
    f = (np.abs(x - 128) < 62) & (y > 150) & (y < 312)
    a[f] = (0.74, 0.77, 0.79)
    s = (((x - 128) / 27.0) ** 2 + ((y - 250) / 35.0) ** 2 < 1) | ((((x - 128) / 56.0) ** 2 + ((y - 150) / 58.0) ** 2 < 1) & (y > 150))
    a[s] = (0.36, 0.37, 0.39)
    for yy, ww in ((118, 150), (92, 110), (60, 170), (40, 130)):
        a[yy:yy + (12 if yy > 80 else 6), 128 - ww // 2:128 + ww // 2] = (0.33, 0.34, 0.37)
    return to_image(name, a, TEX, quality=88)


def badge(o, x, z, band, name, drop=0.030, gap=0.005, ray=(0, 1, 0)):
    """Retractable reel + hanging card on the front of a garment."""
    bvh = tree(o)
    r = Vector(ray)
    hit = lambda zz: bvh.ray_cast(Vector((x, 0, zz)) - r * 0.5, r, 1.0)
    p, n = hit(z)[:2]
    if n.dot(r) > 0:
        n = -n
    reel = disc(name + "_makara", p, n, 0.0155, 0.007, 20)
    set_mat(reel, pbr("makara", (0.03, 0.03, 0.032), rough=0.4))
    W, H = 0.054, 0.083
    top = z - drop
    ys = [hit(top - H * k / 6)[0] for k in range(7)]
    front = min((q.y for q in ys if q is not None), default=p.y) - gap
    strap = tube(name + "_ip", [p + n * 0.006, Vector((x, front, top - 0.004))], 0.0022, 6)
    set_mat(strap, pbr("askim", (0.55, 0.56, 0.57), rough=0.35, metal=1.0))
    vs, uv = [], []
    for dy in (-0.0009, 0.0009):
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vs.append((x + (a - 0.5) * W, front + dy, top - H + b * H))
            uv.append((a, b))
    c = new_mesh(name + "_kart", vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], uv)
    set_mat(c, pbr("yaka_karti", rough=0.25, img=id_card_img(ROLE + "_kart", band)))
    for q in (reel, strap, c):
        rigid(q, o, p)
        extra.append(q)


def v_neck(o, half, depth):
    """Cuts a V into the front; returns (x_top, z_top, 0, z_apex) for the edge bands."""
    zt = float(coords(o)[:, 2].max())
    za = B["neck_01"][0].z - depth
    front_opening(o, half, zt, 0.0, za)
    return half, zt, 0.0, za


def v_edges(o, V, width, thick, mat, name):
    for sx in (1, -1):
        ln = edge_line(o, sx, *V)
        ln = ln[ln[:, 2] > V[3] - 0.001]
        if ln[0, 2] > V[3] + 0.002:              # the band has to start at the very tip of the cut
            ln = np.concatenate([[[sx * 0.0005, ln[0, 1], V[3] - 0.004]], ln])
        bd = placket(o, ln, sx, width, thick, name + ("L" if sx > 0 else "R"))
        set_mat(bd, mat)
        extra.append(bd)


def new_skirt(o, inner, z_cut, hem, rings=24, gap=0.012, flare=1.03, bend=1.15):
    """Replaces everything below z_cut by a clean lofted skirt. The source hem (side vents, folded band) cannot be stretched:
    it ends up as torn flaps. Weights come from the original cloth, so it moves as before."""
    src = dup(o, "tmp_src")
    def cut(bm):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_inner=True, dist=1e-5)
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.z < z_cut + 0.001], dist=0.0015)
        # longest boundary loop on the cut = the shell; any other piece there is a folded leftover
        left = {e for e in bm.edges if e.is_boundary and all(v.co.z < z_cut + 0.001 for v in e.verts)}
        loops = []
        while left:
            e = left.pop()
            lp = [e.verts[0], e.verts[1]]
            while True:
                n = next((q for q in lp[-1].link_edges if q in left), None)
                if n is None:
                    break
                left.discard(n)
                lp.append(n.other_vert(lp[-1]))
            loops.append(lp)
        print("SKIRT loops", [len(q) for q in loops])
        lp = max(loops, key=len)
        assert lp[0] == lp[-1], "open cut loop"
        lp = lp[:-1]
        e0 = next(e for e in lp[0].link_edges if e.other_vert(lp[0]) is lp[1])
        if e0.link_loops[0].vert is lp[0]:                  # keep the winding of the shell (solidify goes inwards)
            lp.reverse()
        ax0, ax1 = float(body_axis(None, z_cut)), float(body_axis(None, hem))      # straight centre line: no kink at the pelvis
        ang = np.array([math.atan2(v.co.y - ax0, v.co.x) for v in lp])
        r0 = np.array([math.hypot(v.co.y - ax0, v.co.x) for v in lp])
        t = tree(inner)
        order = np.argsort(ang)
        k = np.exp(-0.5 * (np.arange(-60, 61) / 12.0) ** 2)
        grid = np.linspace(-math.pi, math.pi, 361)[:-1]
        prev = lp
        r = r0.copy()
        zs = np.linspace(z_cut, hem, rings + 1)[1:]
        need = []
        for z in zs:                                        # smooth outer envelope of the trousers
            ay = ax0 + (ax1 - ax0) * (z_cut - z) / (z_cut - hem)
            q = []
            for a in grid:
                d = Vector((math.cos(a), math.sin(a), 0))
                h = t.ray_cast(Vector((0, ay, z)) + d * 0.5, -d, 0.5)[0]
                q.append((h - Vector((0, ay, z))).length + gap if h else 0.0)
            q = np.array(q)
            q = np.max([np.roll(q, s) for s in range(-6, 7)], axis=0)
            q = np.convolve(np.concatenate([q[-60:], q, q[:60]]), k / k.sum(), "valid")
            q = np.interp(ang, grid, q, period=2 * math.pi)
            need.append(q * (z < hem + 0.10 or bend > 1.5))               # higher up the trousers are removed: hang straight
        end = np.max(need, axis=0)
        end = np.maximum(end, r0 * flare)
        for m, z in enumerate(zs):
            f = (m + 1) / rings
            r = np.maximum(r0 + (end - r0) * f ** bend, need[m])
            ay = ax0 + (ax1 - ax0) * (z_cut - z) / (z_cut - hem)
            row = [bm.verts.new((math.cos(a) * q, ay + math.sin(a) * q, z)) for a, q in zip(ang, r)]
            for i in range(len(row)):
                j = (i + 1) % len(row)
                fc = bm.faces.new((prev[i], prev[j], row[j], row[i]))
                fc.smooth = True
            prev = row
    edit(o, cut)
    smooth(o, 14, 0.5, mask=np.clip(1.4 - np.abs(coords(o)[:, 2] - z_cut) / 0.07, 0, 1) * (np.clip(weights(o, *ARM) * 3, 0, 1) < 0.5))
    c = coords(o)
    low = c[:, 2] < z_cut + 0.05
    old = {i: [(g.group, g.weight) for g in o.data.vertices[i].groups] for i in np.nonzero(~low)[0]}
    names = [g.name for g in o.vertex_groups]
    copy_weights(src, o)
    idx = {g.name: g.index for g in o.vertex_groups}
    for i, gs in old.items():                               # untouched part keeps its exact weights
        for g in list(o.data.vertices[i].groups):
            o.vertex_groups[g.group].remove([int(i)])
        for g, w in gs:
            if names[g] in idx:
                o.vertex_groups[names[g]].add([int(i)], w, "REPLACE")
    bpy.data.objects.remove(src, do_unlink=True)


def reweight_low(o, src, z):
    """Cloth below z takes the weights of the garment under it; the part above keeps its own."""
    c = coords(o)
    keep = {i: [(g.group, g.weight) for g in o.data.vertices[i].groups] for i in np.nonzero(c[:, 2] >= z)[0]}
    names = [g.name for g in o.vertex_groups]
    copy_weights(src, o)
    idx = {g.name: g.index for g in o.vertex_groups}
    for i, gs in keep.items():
        for g in list(o.data.vertices[i].groups):
            o.vertex_groups[g.group].remove([int(i)])
        for g, w in gs:
            if names[g] not in idx:
                idx[names[g]] = o.vertex_groups.new(name=names[g]).index
            o.vertex_groups[names[g]].add([int(i)], w, "REPLACE")


def cube_uvs(o, scale):
    """Box projection for plain cloth: even weave size on every panel."""
    me = o.data
    uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        ax = 0 if abs(n.x) > abs(n.y) and abs(n.x) > abs(n.z) else (1 if abs(n.y) >= abs(n.z) else 2)
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[a] * scale, co[b] * scale)



def glasses():
    """Wire-frame reading glasses."""
    steel = pbr("gozluk", (0.33, 0.32, 0.31), rough=0.28, metal=1.0)
    ew = coords(eyes)
    fr = []
    for sg in (1, -1):
        e = ew[ew[:, 0] * sg > 0]
        ce = Vector((float((e[:, 0].min() + e[:, 0].max()) / 2), float(e[:, 1].min()) - 0.0135, EYE_Z - 0.004))
        rim = [ce + Vector((math.cos(TAU_ * k / 40) * 0.0220, 0.0022 * (abs(math.cos(TAU_ * k / 40)) if math.cos(TAU_ * k / 40) * sg > 0 else 0), math.sin(TAU_ * k / 40) * 0.0195)) for k in range(40)]
        fr.append(tube("g", rim, 0.00085, 6, True))
        lens = new_mesh("c", [ce] + rim, [(0, k + 1, (k + 1) % 40 + 1) for k in range(40)], [(0.5, 0.5)] * 41)
        mc = pbr("gozluk_cam", (0.9, 0.95, 0.97), rough=0.03, double=True)
        mc.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.08
        mc.surface_render_method = "BLENDED"
        set_mat(lens, mc)
        to_bone(lens, "head")
        extra.append(lens)
        skin_x = lambda dy, dz: float(np.abs(bc[:BODY_N][(np.abs(bc[:BODY_N, 2] - EYE_Z - dz) < 0.008) & (np.abs(bc[:BODY_N, 1] - (ce.y + dy)) < 0.008)][:, 0]).max()) + 0.0022
        hx = float(np.abs(bc[:BODY_N][(np.abs(bc[:BODY_N, 2] - EYE_Z) < 0.012) & (np.abs(bc[:BODY_N, 1] - (ce.y + 0.085)) < 0.012)][:, 0]).max()) + 0.0022
        a = ce + Vector((sg * 0.0220, 0.0022, 0.003))
        fr.append(tube("s", [a, Vector((sg * max(hx - 0.001, abs(a.x) + 0.004), a.y + 0.012, EYE_Z)), Vector((sg * hx, ce.y + 0.060, EYE_Z)), Vector((sg * hx, ce.y + 0.100, EYE_Z - 0.002)), Vector((sg * (hx - 0.002), ce.y + 0.118, EYE_Z - 0.022))], 0.00095, 6))
        if NAME != ROLE:                        # temples that hug the head of this person
            old = fr.pop()
            bpy.data.objects.remove(old, do_unlink=True)
            x1, x2, x3 = (skin_x(d_, 0.006) for d_ in (0.035, 0.060, 0.082))
            pts = [a, Vector((a.x + sg * 0.004, a.y + 0.004, a.z))] + [Vector((sg * max(x_, abs(a.x) + 0.004), ce.y + d_, EYE_Z + 0.004)) for x_, d_ in ((x1, 0.035), (x2, 0.060), (x3, 0.082))]
            fr.append(tube("s", pts + [Vector((sg * (x3 + 0.001), ce.y + 0.100, EYE_Z - 0.004))], 0.00095, 6))
        if sg > 0:
            xi = abs(ce.x) - 0.0220
            fr.append(tube("b", [(xi, ce.y, ce.z + 0.004), (xi * 0.5, ce.y - 0.0015, ce.z + 0.0085), (-xi * 0.5, ce.y - 0.0015, ce.z + 0.0085), (-xi, ce.y, ce.z + 0.004)], 0.00085, 6))
    for q_ in fr:
        set_mat(q_, steel)
        to_bone(q_, "head")
        extra.append(q_)


def push_out(o, inner, gap, it=3, far=0.05):
    """Like keep_outside, but a pure push (no smoothing afterwards) with a wider search."""
    trees = [BVHTree.FromPolygons([v.co for v in g.data.vertices], [p.vertices for p in g.data.polygons]) for g in inner]
    c = coords(o)
    for _ in range(it):
        for i in range(len(c)):
            for t in trees:
                loc, n, idx, d = t.find_nearest(Vector(c[i]), far)
                if loc is not None and (Vector(c[i]) - loc).dot(n) < gap:
                    c[i] += np.array(n) * (gap - (Vector(c[i]) - loc).dot(n))
    set_coords(o, c)


def knit_mats(col, name):
    d, n = garment_tex("toigo_fisherman_sweater", col, name, detail=0.55)
    knit = pbr("hirka", rough=0.95, img=d, nrm=n, nrm_strength=1.0, spec=0.15, double=True)
    rib = np.tile((np.sin(np.arange(256) * 2 * np.pi / 16) * 0.5 + 0.5)[None, :], (256, 1)).astype(np.float32)
    ribc = 0.9 * np.array(col, np.float32) * (0.72 + 0.34 * rib + 0.12 * value_noise(256, 64, rng, 2))[..., None]
    return knit, pbr("hirka_lastik", rough=0.95, spec=0.15, double=True, img=to_image(name + "_lastik", ribc, TEX), nrm=to_image(name + "_lastik_n", normal_from_height(rib, 1.2), TEX, noncolor=True))


def cardigan(o, inner, col, cut=0.62, longer=0.035, xt=0.078, xb=0.060, gap=0.010, pockets=False, even=False, cuffs=False):
    """Open knitted cardigan from the sweater, same construction as Sila's."""
    zt, zb = float(coords(o)[:, 2].max()), float(coords(o)[:, 2].min())
    subdivide(o)
    loosen(o, 0.012, 0.97, zt - 0.16)
    c = coords(o)
    k = np.clip((zt - 0.20 - c[:, 2]) / (zt - 0.20 - zb), 0, 1) * (1 - np.clip(weights(o, *ARM) * 2, 0, 1))
    c[:, 2] -= k * longer
    set_coords(o, c)
    keep_outside(o, inner, gap)
    push_out(o, inner, gap * 0.8)
    if even:                                    # calm front panels: the edge bands need a smooth surface
        c = coords(o)
        smooth(o, 14, 0.5, mask=(1 - np.clip(weights(o, *ARM) * 3, 0, 1)) * (c[:, 1] < body_axis(c, c[:, 2])))
        push_out(o, inner, gap * 0.6, it=1)
    zb -= longer
    front_opening(o, xt, zt, xb, zb)
    if cut < 0.95:
        cut_sleeves(o, cut - (0.02 if cuffs else 0), cuff=0.20, flare=0.006, ripple=0.0 if cuffs else 0.004)
    knit, rib = knit_mats(col, NAME + "_hirka")
    if cuffs:
        rib_cuffs(o, rib, cut)
    M_btn = pbr("dugme", (0.035, 0.028, 0.025), rough=0.35)
    for sx in (1, -1):
        ln = edge_line(o, sx, xt, zt, xb, zb)
        band = placket(o, ln, sx, 0.027, 0.0045, "Hirka_Kenar%d" % sx)
        set_mat(band, rib)
        extra.append(band)
        for i in range(5 if sx > 0 else 0):
            p = ln[int(1 + i * 4.2)]
            b = disc("Hirka_Dugme%d" % i, (p[0] + 0.0125, p[1] - 0.0035, p[2]), (0.15, -1, 0), 0.0085, 0.003)
            copy_weights(band, b, 1)
            set_mat(b, M_btn)
            extra.append(b)
        if pockets:
            e = pocket(o, "Hirka_Cep%d" % sx, (sx * 0.125, 0, zb + 0.10), (1, 0, 0), (0, 0, 1), 0.105, 0.120, (0, 1, 0), lift=0.004, reach=0.45)
            set_mat(e, rib)
            extra.append(e)
    set_mat(o, knit)
    solidify(o, 0.0035)
    o.name = "Hirka"


def collar(o, mat, h=0.034, fold=0.026, lo=-50, hi=230, name="Yaka", ends=0.35):
    """Turned-down collar that follows the neckline of a garment (front left -> back -> front right)."""
    nk = B["neck_01"][0]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    pts = [tuple(v.co) for v in bm.verts if v.is_boundary and v.co.z > nk.z - 0.100 and math.hypot(v.co.x, v.co.y - nk.y) < 0.160]
    bm.free()
    if len(pts) < 8:                            # closed neckline: take the top rim of the garment instead
        pts = [tuple(v.co) for v in o.data.vertices if v.co.z > nk.z - 0.06 and math.hypot(v.co.x, v.co.y - nk.y) < 0.110]
    print("YAKA", len(pts))
    p = np.array(pts)
    an = np.degrees(np.arctan2(p[:, 1] - nk.y, p[:, 0]))
    an = np.where(an < -90, an + 360, an)
    od = np.argsort(an)
    an, p = an[od], p[od]
    lo, hi = max(lo, an[0]), min(hi, an[-1])
    N = 48
    g = np.linspace(lo, hi, N + 1)
    L = np.stack([np.interp(g, an, p[:, i]) for i in range(3)], 1)
    for _ in range(8):
        L[1:-1] = L[1:-1] * 0.5 + (L[:-2] + L[2:]) * 0.25
    vs, uv, fs = [], [], []
    prof = [(0.000, -0.004), (0.002, 0.55), (0.006, 1.0), (0.012, 0.98), (0.55, 0.45), (1.0, -0.25), (0.96, -0.32), (0.50, 0.30), (0.10, 0.80)]
    for i, q_ in enumerate(L):
        a = math.radians(g[i])
        out = Vector((math.cos(a), math.sin(a), 0))
        e = min(1.0, min(i, N - i) / (4.0 if ends > 0.3 else 9.0) + ends)
        for (ro, rz) in prof:
            vs.append(Vector(q_) + out * (ro * fold * (1.0 if ends > 0.3 else e)) + Vector((0, 0, rz * h * e)))
            uv.append((i / N * 1.2, ro * 0.2 + rz * 0.1))
    m = len(prof)
    for i in range(N):
        for k in range(m):
            j = (k + 1) % m
            fs.append((i * m + k, i * m + j, (i + 1) * m + j, (i + 1) * m + k))
    c = new_mesh(name, vs, fs, uv)
    copy_weights(o, c)
    set_mat(c, mat)
    extra.append(c)


def long_skirt(o, col):
    """Long flared skirt in place of the trousers; legs get dark tights."""
    legs = dup(body, "Corap")
    c = coords(legs)
    delete_verts(legs, (np.arange(len(c)) >= BODY_N) | (c[:, 2] > 0.50) | (c[:, 2] < 0.035) | (weights(legs, *ARM, *[g.name for g in legs.vertex_groups if g.name.startswith("hand")]) > 0.1))
    set_coords(legs, coords(legs) + vert_normals(legs) * 0.0022)
    set_mat(legs, pbr("corap", (0.028, 0.026, 0.030), rough=0.85, spec=0.2, double=True))
    garments.append(legs)
    hip = B["thigh_l"][0].z
    z0, hem = hip + 0.015, 0.285
    edit(o, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002))
    inner = dup(o, "tmp_ic")
    new_skirt(o, inner, z0, hem, rings=30, gap=0.026, flare=1.52, bend=1.7)
    bpy.data.objects.remove(inner, do_unlink=True)
    c = coords(o)
    a = np.arctan2(c[:, 1] - body_axis(c, np.full(len(c), z0)), c[:, 0])
    k = np.clip((z0 - c[:, 2]) / (z0 - hem), 0, 1)
    f = 1 + 0.040 * k * np.sin(a * 11 + 0.6 * np.sin(a * 2))          # soft folds
    c[:, 0] *= f
    ay = body_axis(c, np.full(len(c), z0))
    c[:, 1] = ay + (c[:, 1] - ay) * f
    set_coords(o, c)
    low = np.nonzero(c[:, 2] < z0 + 0.02)[0]                          # both thighs carry the cloth, the shins only its lower part
    kn = B["calf_l"][0].z
    G = {n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r")}
    for i in low:
        x, z = float(c[i, 0]), float(c[i, 2])
        for g in list(o.data.vertices[i].groups):
            o.vertex_groups[g.group].remove([int(i)])
        l = float(np.clip(0.5 + x / 0.16, 0, 1))
        l = l * l * (3 - 2 * l)
        p_ = float(np.clip((z - (hip - 0.16)) / 0.16, 0, 1))
        s_ = float(np.clip((kn + 0.05 - z) / 0.14, 0, 1)) * 0.55
        for n, w in (("pelvis", p_), ("thigh_l", (1 - p_) * l * (1 - s_)), ("thigh_r", (1 - p_) * (1 - l) * (1 - s_)), ("calf_l", (1 - p_) * l * s_), ("calf_r", (1 - p_) * (1 - l) * s_)):
            if w > 0.002:
                G[n].add([int(i)], w, "REPLACE")
    tone = np.array(col, np.float32) * (0.86 + 0.20 * value_noise(1024, 8, rng, 3) + 0.22 * (value_noise(1024, 300, rng, 2) - 0.5))[..., None]
    set_mat(o, pbr("etek", rough=0.94, spec=0.12, double=True, img=to_image("etek", tone, TEX), nrm=to_image("etek_n", normal_from_height(value_noise(1024, 256, rng, 2), 0.7), TEX, noncolor=True)))
    cube_uvs(o, 2.0)
    o.name = "Etek"


def suit_tex():
    """Recolours the suit atlas: cloth, shirt and tie keep only their local shading."""
    a = resize(load_rgba(os.path.join(MH, "clothes", "male_elegantsuit01", "male_elegantsuit01_diffuse.png"))[..., :3], 1024)
    L = lum(a)
    yy, xx = np.mgrid[0:1024, 0:1024] / 1024.0
    yy = 1 - yy
    shirt = (L > 0.42) & (yy < 0.48)
    tie = (xx > 0.355) & (xx < 0.418) & (yy > 0.082) & (yy < 0.190) & (L < 0.62) & (a[..., 2] > a[..., 0] * 1.05)
    box_ = blur(tie.astype(np.float32), 5) > 0.25
    out = np.array(SPEC["c1"], np.float32) * np.clip(L / 0.170, 0.62, 1.35)[..., None]
    grain = (value_noise(1024, 400, rng, 2) - 0.5)[..., None]
    out = out * (1 + 0.16 * grain)
    out = np.where(((yy > 0.472) & (xx < 0.738))[..., None], out / np.array(SPEC["c1"], np.float32) * np.array(SPEC.get("pantolon", SPEC["c1"]), np.float32), out)
    out[shirt] = (np.array(SPEC["c3"], np.float32) * np.clip(L / 0.86, 0.55, 1.08)[..., None])[shirt]
    sh = blur(np.where(box_, 0.9 + 0.2 * value_noise(1024, 40, rng, 2), 0), 1)[..., None]
    if "kravat" in SPEC:
        out[box_] = (np.array(SPEC["kravat"], np.float32) * sh)[box_]
    return to_image(NAME + "_takim", out, TEX, quality=90)


def turtleneck(mat):
    nk = B["neck_01"][0]
    t_ = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons if max(p.vertices) < BODY_N])
    rows = [(-0.045, 0.010), (-0.020, 0.008), (0.005, 0.0070), (0.030, 0.0080), (0.055, 0.0085), (0.062, 0.0065), (0.060, 0.0030)]
    vs, uv, fs, M_ = [], [], [], 40
    for j, (dz, off) in enumerate(rows):
        cy = nk.y + 0.008 - 0.20 * dz
        r_ = []
        for k in range(M_):
            a = TAU_ * k / M_
            d = Vector((math.cos(a), math.sin(a), 0))
            z_ = nk.z + dz - 0.030 * max(0.0, -math.sin(a)) + (0.012 if math.sin(a) > 0 else 0) * math.sin(a)
            hit = t_.ray_cast(Vector((0, cy, z_)), d, 0.2)[0]
            r_.append(((hit - Vector((0, cy, z_))).length if hit else 0.06, d, z_))
        q_ = np.array([x[0] for x in r_])
        q_ = np.minimum(q_, np.median(q_) * 1.45)
        for _ in range(4):
            q_ = q_ * 0.5 + (np.roll(q_, 1) + np.roll(q_, -1)) * 0.25
        for k in range(M_):
            vs.append(Vector((0, cy, r_[k][2])) + r_[k][1] * (q_[k] + off))
            uv.append((k / M_ * 2, dz * 6))
    for j in range(len(rows) - 1):
        for k in range(M_):
            n_ = (k + 1) % M_
            fs.append((j * M_ + k, j * M_ + n_, (j + 1) * M_ + n_, (j + 1) * M_ + k))
    o = new_mesh("Bogazli", vs, fs, uv)
    subdivide(o)
    copy_weights(body, o)
    set_mat(o, mat)
    extra.append(o)


def atlas_shirt(f, uvl, L_):
    """Face of the suit atlas that is not suit cloth: shirt, tie, cuffs."""
    u = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    px = L_[min(511, int(u.y * 512)), min(511, int(u.x * 512))]
    return px > 0.36 or (0.325 < u.x < 0.425 and u.y > 0.805) or (0.325 < u.x < 0.47 and u.y > 0.905)


def open_jacket(o, pants, D, L_):
    """Jacket worn open: trousers of the source suit go, the closed front is parted along the middle."""
    c = coords(o)
    low = np.zeros(len(c), bool)
    for p in split_loose(o):
        low[p] = c[p, 2].min() < 0.4
    delete_verts(o, low)
    def shirt(bm):
        uvl = bm.loops.layers.uv.active
        return {v.index for f in bm.faces if atlas_shirt(f, uvl, L_) for v in f.verts}, min((v.co.z for f in bm.faces if atlas_shirt(f, uvl, L_) and abs(f.calc_center_median().x) < 0.04 and f.calc_center_median().y < 0 for v in f.verts), default=B["spine_02"][0].z)
    _, apex = edit(o, shirt)
    print("CEKET apex", round(apex, 3))
    zk = 9.0 if "blazer" in SPEC else B["neck_01"][0].z - 0.088     # only collar and knot of the source shirt stay, the lapels must move freely
    def old_shirt(bm):
        uvl = bm.loops.layers.uv.active
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if atlas_shirt(f, uvl, L_) and f.calc_center_median().z < zk and abs(f.calc_center_median().x) < 0.15], context="FACES")
    edit(o, old_shirt)
    def part(bm):
        for sx in (1, -1):
            fs = [q for q in bm.faces if q.calc_center_median().y < 0 and abs(q.calc_center_median().x) < 0.12 and q.calc_center_median().z < apex + 0.10]
            bmesh.ops.bisect_plane(bm, geom=fs + list({e for q in fs for e in q.edges}) + list({v for q in fs for v in q.verts}), plane_co=(sx * 0.010, 0, 0), plane_no=(1, 0, 0))
        uvl = bm.loops.layers.uv.active
        bad = [q for q in bm.faces if q.calc_center_median().y < 0 and abs(q.calc_center_median().x) < 0.0099 and q.calc_center_median().z < apex + 0.10 and not atlas_shirt(q, uvl, L_)]
        bmesh.ops.delete(bm, geom=bad, context="FACES")
    edit(o, part)
    keep, _ = edit(o, shirt)
    c = coords(o)
    ax = np.abs(c[:, 0])
    k = np.clip((0.165 - ax) / 0.145, 0, 1)
    k = k * k * (3 - 2 * k) * np.clip((body_axis(c, c[:, 2]) - 0.01 - c[:, 1]) / 0.05, 0, 1) * (1 - np.clip(weights(o, *ARM) * 3, 0, 1))
    nz = B["neck_01"][0].z
    d = D * (1 - 0.80 * np.clip((c[:, 2] - apex) / (nz - apex), 0, 1))
    if zk < 9:                                                  # V of the lapels closes at the collar
        d = D * np.clip((zk + 0.012 - c[:, 2]) / (zk + 0.012 - apex + 0.05), 0, 1) ** 0.6
    if keep:
        k[np.array(sorted(keep))] = 0
    c[:, 0] += np.sign(c[:, 0]) * d * k
    c[:, 1] += 0.006 * k                                        # an open front falls back a little
    set_coords(o, c)
    push_out(o, [pants], 0.007)
    return apex


def front_shell(mat, zlo, half, off, name, top=0.01, behind=None):
    """Front of a shirt or knitted top seen in an open jacket: follows the body."""
    o = dup(body, name)
    delete_verts(o, np.arange(len(o.data.vertices)) >= BODY_N)
    set_coords(o, coords(o) + vert_normals(o) * off)
    subdivide(o)
    c = coords(o)
    delete_verts(o, (c[:, 2] > B["neck_01"][0].z + top) | (weights(o, *ARM) > 0.25) | (c[:, 1] > body_axis(c, c[:, 2])) | (np.abs(c[:, 0]) > half) | (c[:, 2] < zlo) | ((np.abs(c[:, 0]) > 0.052 + 0.9 * np.maximum(0, B["neck_01"][0].z + top - c[:, 2])) if behind else False))
    smooth(o, 5, 0.5)
    if behind:                                  # never in front of the jacket
        js = tree(behind)
        for _ in range(3):
            c = coords(o)
            for i in range(len(c)):
                h = js.ray_cast(Vector((c[i, 0], -0.6, c[i, 2])), Vector((0, 1, 0)), 1.0)[0]
                if h and h.y < c[i, 1] + 0.05 and c[i, 1] < h.y + 0.008:
                    c[i, 1] = h.y + 0.008
            set_coords(o, c)
            smooth(o, 1, 0.3)
    cube_uvs(o, 3.0)
    set_mat(o, mat)
    return o


def belt(o, z, col):
    t = tree(o)
    vs, uv, fs, M_ = [], [], [], 56
    rows = [(-0.017, 0.001), (-0.017, 0.0045), (0.017, 0.0045), (0.017, 0.001)]
    R = []
    ay = float(body_axis(None, z))
    for k in range(M_):
        d = Vector((math.cos(TAU_ * k / M_), math.sin(TAU_ * k / M_), 0))
        h = [t.ray_cast(Vector((0, ay, z + dz)) + d * 0.5, -d, 0.5)[0] for dz in (-0.015, 0.0, 0.012)]
        R.append(max([(q_ - Vector((0, ay, q_.z))).length for q_ in h if q_ is not None] or [0.15]))
    R = np.array(R)
    for _ in range(3):
        R = np.maximum(R, R * 0.5 + (np.roll(R, 1) + np.roll(R, -1)) * 0.25)
    for k in range(M_):
        d = Vector((math.cos(TAU_ * k / M_), math.sin(TAU_ * k / M_), 0))
        for dz, off in rows:
            vs.append(Vector((0, ay, z + dz)) + d * (R[k] + off))
            uv.append((k / M_ * 6, dz * 10))
    for k in range(M_):
        for j in range(3):
            n_ = (k + 1) % M_
            fs.append((k * 4 + j, n_ * 4 + j, n_ * 4 + j + 1, k * 4 + j + 1))
    b = new_mesh("Kemer", vs, fs, uv)
    copy_weights(o, b)
    set_mat(b, pbr("kemer", col, rough=0.45, double=True))
    extra.append(b)
    y = ay - float(R[int(M_ * 0.75)]) - 0.0055
    bk = tube("Kemer_Toka", [(-0.019, y, z - 0.014), (0.019, y, z - 0.014), (0.019, y, z + 0.014), (-0.019, y, z + 0.014)], 0.0022, 6, True)
    copy_weights(b, bk, 1)
    set_mat(bk, pbr("kemer_toka", (0.50, 0.49, 0.46), rough=0.3, metal=1.0))
    extra.append(bk)


def long_tie(o, z1, z0, col):
    """Blade of the tie from the existing knot down to the belt."""
    t = tree(o, *[q_ for q_ in garments if q_ is not o and q_.name.startswith("Gomlek_On")])
    vs, uv, fs, n = [], [], [], 22
    for i in range(n + 1):
        u = i / n
        z = z1 + (z0 - z1) * u
        w = 0.0200 + 0.0190 * min(1.0, u / 0.88)
        if u > 0.90:
            w *= max(0.03, (1 - u) / 0.10)
        ys = [h.y for x in (-w * 0.6, 0.0, w * 0.6) for h in [t.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)), 1.0)[0]] if h is not None]
        y = min(ys) if ys else vs[-1].y
        for a, dy in ((-1, 0.0), (-0.9, -0.0035), (0, -0.0055), (0.9, -0.0035), (1, 0.0)):
            vs.append(Vector((a * w, y + dy - 0.002, z)))
            uv.append((0.5 + a * 0.5 * w / 0.039, u * 4))
    Y_ = np.array([v.y for v in vs]).reshape(-1, 5)
    for _ in range(4):
        Y_[1:-1] = np.minimum(Y_[1:-1], Y_[1:-1] * 0.5 + (Y_[:-2] + Y_[2:]) * 0.25)
    for v, y in zip(vs, Y_.ravel()):
        v.y = y
    for i in range(n):
        for j in range(4):
            k = i * 5 + j
            fs.append((k, k + 5, k + 6, k + 1))
    b = new_mesh("Kravat", vs, fs, uv)
    copy_weights(o, b)
    tx = np.array(col, np.float32) * (0.9 + 0.2 * value_noise(256, 60, rng, 2))[..., None]
    set_mat(b, pbr("kravat", rough=0.55, spec=0.3, double=True, img=to_image("kravat", tx, TEX)))
    extra.append(b)


def polo_collar(mat, top, h=0.030, fold=0.019, gap=17):
    """Turned-down knitted collar close to the neck, open at the front, with a buttoned placket on the shirt front."""
    nk = B["neck_01"][0]
    t_ = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons if max(p.vertices) < BODY_N])
    N, vs, uv, fs = 52, [], [], []
    g = np.linspace(-90 + gap, 270 - gap, N + 1)
    L, D_ = [], []
    for a in np.radians(g):
        d = Vector((math.cos(a), math.sin(a), 0))
        z_ = nk.z - 0.006 - 0.046 * max(0.0, -math.sin(a)) ** 1.5 + 0.016 * max(0.0, math.sin(a))
        o_ = Vector((0, nk.y + 0.008 - 0.2 * (z_ - nk.z), z_))
        hit = t_.ray_cast(o_, d, 0.2)[0]
        L.append((hit - o_).length if hit else 0.065)
        D_.append((o_, d))
    L = np.minimum(np.array(L), np.median(L) * 1.12)
    for _ in range(6):
        L[1:-1] = L[1:-1] * 0.5 + (L[:-2] + L[2:]) * 0.25
    prof = [(0.000, -0.35), (0.002, 0.55), (0.006, 1.0), (0.012, 0.98), (0.60, 0.40), (1.0, -0.30), (0.96, -0.36), (0.50, 0.26), (0.10, 0.80)]
    for i in range(N + 1):
        o_, d = D_[i]
        for ro, rz in prof:
            vs.append(o_ + d * (L[i] + 0.007 + ro * fold) + Vector((0, 0, rz * h)))
            uv.append((i / N * 1.2, ro * 0.2 + rz * 0.1))
    m = len(prof)
    for i in range(N):
        if D_[i][1].y > -0.35 or D_[i + 1][1].y > -0.35:            # the rest is under the collar of the jacket
            continue
        for k in range(m):
            j = (k + 1) % m
            fs.append((i * m + k, i * m + j, (i + 1) * m + j, (i + 1) * m + k))
    c = new_mesh("Polo_Yaka", vs, fs, uv)
    copy_weights(body, c)
    set_mat(c, mat)
    extra.append(c)
    bv = tree(*top)
    top = top[0]
    zs = np.linspace(nk.z - 0.165, nk.z - 0.052, 14)
    ln = []
    for z in zs:
        q_ = bv.ray_cast(Vector((0, -0.6, z)), Vector((0, 1, 0)), 1.0)[0]
        if q_ is not None:
            ln.append((-0.014, q_.y, z))
    pl = placket(top, np.array(ln), 1, 0.028, 0.0020, "Polo_Pat")
    set_mat(pl, mat)
    extra.append(pl)
    for i in (4, 9):
        b = disc("Polo_Dugme%d" % i, (0.0, ln[i][1] - 0.0024, ln[i][2]), (0, -1, 0.1), 0.0055, 0.002, 12)
        copy_weights(pl, b, 1)
        set_mat(b, pbr("polo_dugme", (0.03, 0.05, 0.04), rough=0.4))
        extra.append(b)


def skirt_weights(o, z_hip, drop=0.14, split=0.10):
    """Coat below the hip follows the thighs only (no shin), so it lies on the lap when its owner sits."""
    c = coords(o)
    G = {n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in ("pelvis", "thigh_l", "thigh_r")}
    for i in np.nonzero(c[:, 2] < z_hip)[0]:
        for g in list(o.data.vertices[i].groups):
            o.vertex_groups[g.group].remove([int(i)])
        l = float(np.clip(0.5 + c[i, 0] / split, 0, 1))
        l = l * l * (3 - 2 * l)
        p_ = float(np.clip((c[i, 2] - (z_hip - drop)) / drop, 0, 1))
        for n, w in (("pelvis", p_), ("thigh_l", (1 - p_) * l), ("thigh_r", (1 - p_) * (1 - l))):
            if w > 0.002:
                G[n].add([int(i)], w, "REPLACE")


def denim(size=1024):
    """Washed denim on the seams of the jacket atlas: twill, lighter raised seams, ochre top stitching."""
    d = os.path.join(MH, "clothes", "male_casualsuit05")
    L = lum(resize(load_rgba(os.path.join(d, next(f for f in os.listdir(d) if "diffuse" in f.lower())))[..., :3], size))
    cloth = blur((L > 0.10).astype(np.float32), 3)
    seam = np.clip((0.93 - L / (blur(L, 9) / np.maximum(blur((L > 0.10).astype(np.float32), 9), 0.2) + 1e-3)) * 7, 0, 1) * (blur((L > 0.10).astype(np.float32), 5) > 0.97)
    rim = blur(seam, 3)
    yy, xx = np.mgrid[0:size, 0:size]
    twill = 0.5 + 0.5 * np.sin((xx + yy) * TAU_ / 5.0)
    wash = value_noise(size, 7, rng, 4)
    slub = value_noise(size, 300, rng, 2)
    col = np.array(SPEC["c3"], np.float32) * (0.72 + 0.30 * wash + 0.16 * twill + 0.20 * (slub - 0.5))[..., None]
    col = col * (1 + 0.45 * np.clip(rim * 2 - seam, 0, 1) - 0.35 * seam)[..., None]
    st = (np.clip(rim * 2.2, 0, 1) > 0.35) & (np.clip(rim * 2.2, 0, 1) < 0.62) & ((xx // 4 + yy // 4) % 2 == 0)
    col[st] = np.array((0.42, 0.30, 0.16), np.float32)
    n = normal_from_height(0.25 * twill + 0.3 * slub + 1.6 * rim, 1.0)
    return to_image("kot_ceket", col, TEX, quality=90), to_image("kot_ceket_n", n, TEX, quality=85, noncolor=True)


extra = []
if BUILD == "sila":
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
    d, n = garment_tex("female_elegantsuit01", SPEC.get("c1", (0.90, 0.875, 0.83)), "sila_gomlek", detail=0.0, ao=0.65)
    set_mat(g_blouse, pbr("gomlek", rough=0.85, img=d, nrm=n, spec=0.25, double=True))
    g_blouse.name = "Sila_Gomlek"

    if not NPC.get("etek"):
        straight_legs(g_pants, 0.088)
    d, n = garment_tex("toigo_wool_pants", SPEC.get("c2", (0.215, 0.205, 0.21)), "sila_pantolon", detail=0.5)
    weave = normal_from_height(value_noise(1024, 256, rng, 2) * 0.6 + value_noise(1024, 6, rng, 3) * 6.0, 0.8)
    n = to_image("sila_pantolon_n", weave, TEX, quality=85, noncolor=True)
    set_mat(g_pants, pbr("pantolon", rough=0.92, img=d, nrm=n, nrm_strength=0.7, spec=0.2, double=True))
    g_pants.name = "Sila_Pantolon"
    if NPC.get("etek"):
        long_skirt(g_pants, SPEC["c2"])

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
    d, n = garment_tex("toigo_fisherman_sweater", SPEC.get("c3", (0.30, 0.355, 0.435)), "sila_hirka", detail=0.55)
    M_knit = pbr("hirka", rough=0.95, img=d, nrm=n, nrm_strength=1.0, spec=0.15, double=True)
    rib = np.tile((np.sin(np.arange(256) * 2 * np.pi / 16) * 0.5 + 0.5)[None, :], (256, 1)).astype(np.float32)
    ribc = 0.9 * np.array(SPEC.get("c3", (0.30, 0.3556, 0.4389)), np.float32) * (0.72 + 0.34 * rib + 0.12 * value_noise(256, 64, rng, 2))[..., None]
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
    if NPC.get("kart"):
        badge(g_outer, 0.092, B["spine_03"][0].z + 0.085, (0.16, 0.24, 0.42), "Gul_Kart", gap=0.010)
    CUT = 0.62
elif BUILD == "alp":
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
    d, n = garment_tex("male_casualsuit02", SPEC.get("c1", (0.175, 0.18, 0.205)), "alp_kazak", detail=0.0, ao=0.6)
    fine = value_noise(1024, 256, rng, 2)
    set_mat(g_inner, pbr("kazak", rough=0.95, img=d, nrm=n, spec=0.15, double=True))
    d2, _ = garment_tex("male_casualsuit02", SPEC.get("c2", (0.095, 0.095, 0.105)), "alp_kot", detail=0.55, ao=0.7)
    set_mat(g_jean, pbr("kot", rough=0.85, img=d2, nrm=n, spec=0.25, double=True))
    g_inner.name = "Alp_Kazak"
    subdivide(g_jean)
    subdivide(g_outer)
    c = coords(g_outer)
    slim = 0.004 + 0.012 * np.clip(weights(g_outer, *ARM, "clavicle_l", "clavicle_r") * 1.3, 0, 1)
    set_coords(g_outer, c - vert_normals(g_outer) * slim[:, None])
    keep_outside(g_outer, [g_inner], 0.005 if "kot" not in SPEC else 0.009)
    cut_sleeves(g_outer, 0.55, cuff=0.17, flare=0.007, ripple=0.004)
    d, n = garment_tex("male_casualsuit05", SPEC.get("c3", (0.225, 0.215, 0.175)), "alp_gomlek", detail=0.45, ao=SPEC.get("ao", 0.7)) if "kot" not in SPEC else denim()
    set_mat(g_outer, pbr("gomlek_haki", rough=0.9, img=d, nrm=n, spec=0.2, double=True))
    solidify(g_outer, 0.003)
    g_outer.name = "Alp_Gomlek"
    CUT = 0.55
elif BUILD == "nuray":
    # --- pale sage nurse tunic (polo cut open to a V, lengthened to the hip) + matching straight trousers
    SAGE = SPEC.get("c1", (0.495, 0.565, 0.505))
    straight_legs(g_pants, 0.080)
    edit(g_outer, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0025))      # sewn seams, no gaps
    parts = split_loose(g_outer)
    c = coords(g_outer)
    print("POLO", [(len(p), round(float(c[p, 2].min()), 2), round(float(c[p, 2].max()), 2)) for p in parts])
    strip = np.zeros(len(c), bool)              # separate hem band: the shell itself becomes the hem
    for p in parts:
        strip[p] = c[p, 2].max() < B["spine_02"][0].z
    delete_verts(g_outer, strip)
    subdivide(g_outer)
    zt = float(coords(g_outer)[:, 2].max())
    loosen(g_outer, 0.008, 0.985, zt - 0.20)
    c = coords(g_outer) - vert_normals(g_outer) * (0.009 * np.clip(weights(g_outer, *ARM, "clavicle_l", "clavicle_r") * 1.2, 0, 1))[:, None]
    zb = float(c[:, 2].min())
    hem = B["thigh_l"][0].z - 0.075
    wz = B["spine_01"][0].z + 0.03
    k = np.clip((wz - c[:, 2]) / (wz - zb), 0, 1) * (np.clip(weights(g_outer, *ARM) * 2, 0, 1) < 0.5)
    c[:, 2] -= k * (zb - hem)
    ay = body_axis(c, c[:, 2])
    c[:, 0] *= 1 + 0.05 * k
    c[:, 1] = ay + (c[:, 1] - ay) * (1 + 0.02 * k)
    set_coords(g_outer, c)
    keep_outside(g_outer, [g_pants], 0.008)
    new_skirt(g_outer, g_pants, hem + 0.37, hem)
    delete_verts(g_pants, coords(g_pants)[:, 2] > hem + 0.075)      # hidden by the tunic
    V = v_neck(g_outer, 0.052, 0.105)
    weave = normal_from_height(value_noise(1024, 256, rng, 2) * 0.35 + value_noise(1024, 5, rng, 3) * 7.0, 0.7)
    n = to_image("nuray_kumas_n", weave, TEX, quality=85, noncolor=True)
    tone = np.array(SAGE, np.float32) * (0.93 + 0.12 * value_noise(1024, 6, rng, 3) + 0.05 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
    M_sage = pbr("forma", rough=0.88, img=to_image("nuray_forma", tone, TEX), nrm=n, nrm_strength=0.6, spec=0.2, double=True)
    M_seam = pbr("forma_kenar", tuple(0.93 * q for q in SAGE), rough=0.88, spec=0.2, double=True)
    v_edges(g_outer, V, 0.030, 0.0030, M_sage, "Nuray_Yaka")
    # fly front from the V to the hem
    bvh = tree(g_outer)
    zs = np.linspace(float(coords(g_outer)[:, 2].min()) + 0.004, V[3] + 0.004, 26)
    ln = []
    for z in zs:
        h = bvh.ray_cast(Vector((0.0, -0.5, z)), Vector((0, 1, 0)), 1.0)[0]
        if h or ln:
            ln.append((-0.013, h.y if h else ln[-1][1], z))
    fly = placket(g_outer, np.array(ln), 1, 0.028, 0.0022, "Nuray_Pat")
    set_mat(fly, M_sage)
    extra.append(fly)
    hz = hem + 0.105
    for sx in (1, -1):
        e = pocket(g_outer, "Nuray_Cep%d" % sx, (sx * (0.048 if HIRKA else 0.105), 0, hz), (1, 0, 0), (0, 0, 1), 0.070 if HIRKA else 0.115, 0.135, (0, 1, 0), reach=0.45)
        set_mat(e, M_sage)
        extra.append(e)
    e = pocket(g_outer, "Nuray_CepG", (0.082, 0, B["spine_03"][0].z + 0.085), (1, 0, 0), (0, 0, 1), 0.085, 0.095, (0, 1, 0))
    set_mat(e, M_sage)
    extra.append(e)
    if not HIRKA:
        badge(g_outer, 0.082, B["spine_03"][0].z + 0.128, (0.33, 0.45, 0.40), "Nuray_Kart")
    # keyring with the triangular tag, clipped on the left hip pocket
    bvh = tree(g_outer, extra[-6] if len(extra) > 6 else g_outer)
    kp = bvh.ray_cast(Vector((0.120, -0.6, hz + 0.062)), Vector((0, 1, 0)), 1.0)[0] + Vector((0, -0.007, 0))
    metal = pbr("anahtarlik", (0.60, 0.60, 0.59), rough=0.3, metal=1.0)
    ring = tube("r", [kp + Vector((math.cos(TAU_ * k / 20) * 0.009, 0, math.sin(TAU_ * k / 20) * 0.011)) for k in range(20)], 0.0009, 6, True)
    tz = kp + Vector((0, -0.001, -0.034))
    tri = [tz + Vector((math.cos(math.radians(a)) * 0.021, 0, math.sin(math.radians(a)) * 0.021)) for a in (90, 210, 330)]
    tag = new_mesh("t", [q + Vector((0, d, 0)) for d in (-0.0011, 0.0011) for q in tri], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], [(0, 0)] * 6)
    key = tube("k", [kp + Vector((0.004, 0.001, -0.010)), kp + Vector((0.007, 0.001, -0.075))], 0.0017, 6)
    bit = tube("k2", [kp + Vector((0.006, 0.001, -0.066)), kp + Vector((0.014, 0.001, -0.067))], 0.0024, 6, flat=0.5)
    for q_ in (ring, tag, key, bit):
        set_mat(q_, metal)
        rigid(q_, g_outer, kp)
        extra.append(q_)
    set_mat(g_outer, M_sage)
    cube_uvs(g_outer, 2.2)
    solidify(g_outer, 0.0022)
    if "c2" in SPEC:            # trousers in another colour than the tunic
        tone2 = np.array(SPEC["c2"], np.float32) * (0.93 + 0.12 * value_noise(1024, 6, rng, 3) + 0.05 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
        set_mat(g_pants, pbr("pantolon", rough=0.88, img=to_image("pantolon", tone2, TEX), nrm=n, nrm_strength=0.6, spec=0.2, double=True))
    else:
        set_mat(g_pants, M_sage)
    cube_uvs(g_pants, 2.2)
    g_outer.name, g_pants.name = "Nuray_Forma", "Nuray_Pantolon"
    CUT = 0.0
    if HIRKA:
        c = coords(g_outer)                     # the covered part of the tunic goes, only the front and the hem are seen
        delete_verts(g_outer, (c[:, 2] > hem + 0.10) & (c[:, 2] < B["neck_01"][0].z - 0.055) & ((np.abs(c[:, 0]) > 0.125) | (c[:, 1] > body_axis(c, c[:, 2]) + 0.01)) | (c[:, 2] > hem + 0.10) & (np.abs(c[:, 0]) > 0.112))
        c = coords(g_outer)                     # the tunic falls back towards the edges, so the open front lies cleanly on it
        e_ = np.clip((np.abs(c[:, 0]) - 0.055) / 0.05, 0, 1) * (c[:, 1] < body_axis(c, c[:, 2]))
        c[:, 1] += 0.014 * e_ * e_ * (3 - 2 * e_) * np.clip((c[:, 2] - hem) / 0.10, 0, 1)
        set_coords(g_outer, c)
        cardigan(g_hirka, [g_outer, g_pants], HIRKA, cut=0.66, xt=0.088, xb=0.100, longer=0.045, gap=0.014, even=True, cuffs=True)
        collar(g_hirka, knit_mats(HIRKA, NAME + "_yaka")[1], h=0.010, fold=0.018, name="Hirka_Yaka", ends=0.0)
        js = tree(g_hirka, *[o for o in extra if o.name.startswith("Hirka_Kenar")])
        c = coords(g_outer)
        for i in range(len(c)):                 # tunic stays behind the edges of the cardigan
            h = js.ray_cast(Vector((c[i, 0], -0.6, c[i, 2])), Vector((0, 1, 0)), 1.0)[0]
            if h and h.y < c[i, 1] + 0.035 and c[i, 1] < h.y + 0.012:
                c[i, 1] = h.y + 0.012
        set_coords(g_outer, c)
        ht = tree(g_hirka)
        ax = body_axis(c, c[:, 2])
        for i in range(len(c)):                 # sides and back: the tunic stays inside the hem of the cardigan
            d = Vector((c[i, 0], c[i, 1] - ax[i], 0))
            r = d.length
            if not hem + 0.015 < c[i, 2] < hem + 0.16 or r < 0.02 or (abs(c[i, 0]) < 0.092 and c[i, 1] < ax[i]):
                continue
            lim = r
            for dz in (0.0, 0.012, 0.024, 0.036):
                h = ht.ray_cast(Vector((0, ax[i], c[i, 2] + dz)), d / r, 0.4)[0]
                if h:
                    lim = min(lim, (h - Vector((0, ax[i], c[i, 2] + dz))).length - 0.009 + dz * 0.15)
            c[i, :2] = (d.x / r * lim, ax[i] + d.y / r * lim)
        set_coords(g_outer, c)
        delete_verts(g_pants, coords(g_pants)[:, 2] > hem + 0.016)      # the narrower tunic needs the room
        delete_verts(g_outer, (c[:, 2] > hem + 0.10) & (c[:, 1] > B["neck_01"][0].y - 0.004))      # back of the tunic collar: it came through the cardigan at the nape
        badge(g_hirka, 0.108, B["spine_03"][0].z + 0.070, (0.33, 0.45, 0.60), "Aysel_Kart", gap=0.010)
        CUT = 0.66
elif BUILD == "zeki":
    # --- striped shirt (suit03 without its jeans), knitted vest, dark brown trousers
    parts = split_loose(g_inner)
    c = coords(g_inner)
    low = np.zeros(len(c), bool)
    for p in parts:
        if c[p, 2].min() < 0.4:
            low[p] = True
    delete_verts(g_inner, low)
    straight_legs(g_pants, 0.079)
    waist = float(coords(g_pants)[:, 2].max())
    c = coords(g_inner)
    k = np.clip((waist + 0.05 - c[:, 2]) / 0.05, 0, 1) * (1 - np.clip(weights(g_inner, *ARM) * 2, 0, 1))
    set_coords(g_inner, c - vert_normals(g_inner) * (0.010 * k)[:, None])
    delete_verts(g_inner, (coords(g_inner)[:, 2] < waist - 0.03) & (weights(g_inner, *ARM) < 0.3))
    subdivide(g_inner)
    d0 = os.path.join(MH, "clothes", "male_casualsuit03")
    L = lum(resize(load_rgba(os.path.join(d0, "male_casualsuit03_diffuse.png"))[..., :3], 1024))
    lo = blur(L, 10)
    st = np.clip((L - lo) * 9 + 0.5, 0, 1)[..., None]
    A = resize(load_rgba(os.path.join(d0, "male_casualsuit03_ao.png"))[..., :1], 1024)
    shirt = ((1 - st) * np.array(SPEC.get("c3", (0.58, 0.64, 0.73)), np.float32) + st * np.array(SPEC.get("c3b", (0.80, 0.83, 0.87)), np.float32)) * (0.35 + 0.65 * A)
    if "ekose" in SPEC:                         # woven check instead of stripes
        yy = np.mgrid[0:1024, 0:1024][0] / 1024.0
        h1, h2 = (np.sin(yy * TAU_ * 34) > 0.45), (np.sin(yy * TAU_ * 17 + 1.0) > 0.93)
        shirt = shirt * np.where(h1[..., None], 0.62, 1.0)
        shirt = np.where(h2[..., None], np.array(SPEC["ekose"], np.float32) * (0.35 + 0.65 * A), shirt)
    n = to_image("zeki_gomlek_n", resize(load_rgba(os.path.join(d0, "male_casualsuit03_normal.png"))[..., :3], 1024), TEX, quality=88, noncolor=True)
    set_mat(g_inner, pbr("gomlek_cizgili", rough=0.85, img=to_image("zeki_gomlek", shirt, TEX), nrm=n, spec=0.25, double=True))
    if HIRKA:
        cardigan(g_outer, [g_pants, g_inner], HIRKA, cut=1.0, xt=0.074, xb=0.072, longer=0.05, pockets=True)
    else:
        subdivide(g_outer)
        zt = float(coords(g_outer)[:, 2].max())
        loosen(g_outer, 0.006, 0.985, zt - 0.18)
        delete_verts(g_outer, weights(g_outer, "upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r") > 0.42)
        even_edges(g_outer, 0.10)
        keep_outside(g_outer, [g_pants, g_inner], 0.0065)
        V = v_neck(g_outer, 0.066, 0.186)      # deep enough to swallow the keyhole of the source sweater
        d, n = garment_tex("toigo_fisherman_sweater", SPEC.get("c1", (0.60, 0.515, 0.415)), "zeki_yelek", detail=0.35)
        fine = normal_from_height(value_noise(1024, 256, rng, 2) + 0.4 * value_noise(1024, 128, rng, 2), 1.0)
        M_vest = pbr("yelek", rough=0.96, img=d, nrm=to_image("zeki_yelek_n", fine, TEX, noncolor=True), nrm_strength=0.7, spec=0.12, double=True)
        rib = np.tile((np.sin(np.arange(256) * 2 * np.pi / 16) * 0.5 + 0.5)[None, :], (256, 1)).astype(np.float32)
        M_rib = pbr("yelek_lastik", rough=0.96, spec=0.12, double=True, img=to_image("zeki_lastik", np.array(SPEC.get("c1b", (0.565, 0.48, 0.385)), np.float32) * (0.72 + 0.34 * rib)[..., None], TEX),
                    nrm=to_image("zeki_lastik_n", normal_from_height(rib, 1.2), TEX, noncolor=True))
        v_edges(g_outer, V, 0.021, 0.0035, M_rib, "Zeki_Yaka")
        c = coords(g_inner)                         # the shirt under the vest is never seen
        delete_verts(g_inner, (c[:, 2] < V[3] + 0.004) & (np.abs(c[:, 0]) < 0.125) & (weights(g_inner, *ARM) < 0.25))
        set_mat(g_outer, M_vest)
        solidify(g_outer, 0.0045)
    tw = np.array(SPEC.get("c2", (0.175, 0.132, 0.110)), np.float32) * (0.85 + 0.25 * value_noise(1024, 8, rng, 3) + 0.25 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
    nn = to_image("zeki_pantolon_n", normal_from_height(value_noise(1024, 256, rng, 2) * 0.6 + value_noise(1024, 6, rng, 3) * 6.0, 0.8), TEX, quality=85, noncolor=True)
    set_mat(g_pants, pbr("pantolon", rough=0.92, img=to_image("zeki_pantolon", tw, TEX), nrm=nn, nrm_strength=0.7, spec=0.2, double=True))
    glasses()
    badge(g_pants, 0.088, float(coords(g_outer)[:, 2].min()) + 0.012, (0.42, 0.36, 0.28), "Zeki_Kart", drop=0.022, gap=0.015)
    g_inner.name, g_pants.name, g_outer.name = "Zeki_Gomlek", "Zeki_Pantolon", "Zeki_Yelek"
    CUT = 1.0
elif BUILD == "suit":
    # --- suit with shirt and tie; optional white coat over it, or a blazer over a turtleneck
    M_suit = pbr("takim", rough=0.88, spec=0.2, double=True, img=suit_tex(), nrm=to_image("takim_n", normal_from_height(value_noise(1024, 300, rng, 2) * 0.5 + value_noise(1024, 6, rng, 3) * 4.0, 0.6), TEX, noncolor=True), nrm_strength=0.5)
    g_suit.name = "Takim"
    set_mat(g_suit, M_suit)
    L_ = lum(resize(load_rgba(os.path.join(MH, "clothes", "male_elegantsuit01", "male_elegantsuit01_diffuse.png"))[..., :3], 512))
    if "acik" in SPEC:
        straight_legs(g_pants, SPEC.get("paca", 0.088))
        tw = np.array(SPEC.get("pantolon", SPEC["c1"]), np.float32) * (0.85 + 0.25 * value_noise(1024, 8, rng, 3) + 0.25 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
        set_mat(g_pants, pbr("pantolon", rough=0.90, spec=0.2, double=True, img=to_image(NAME + "_pantolon", tw, TEX), nrm=to_image("pantolon_n", normal_from_height(value_noise(1024, 256, rng, 2) * 0.6 + value_noise(1024, 6, rng, 3) * 6.0, 0.8), TEX, noncolor=True), nrm_strength=0.7))
        g_pants.name = "Pantolon"
        apex = open_jacket(g_suit, g_pants, SPEC["acik"], L_)
        waist = float(coords(g_pants)[:, 2].max())
        if "blazer" not in SPEC:
            sh_ = np.array(SPEC["c3"], np.float32) * (0.95 + 0.08 * value_noise(512, 5, rng, 3))[..., None]
            g_on = front_shell(pbr("gomlek_on", rough=0.8, spec=0.25, double=True, img=to_image("gomlek_on", sh_, TEX)), waist - 0.05, 0.125, 0.008, "Gomlek_On", top=-0.036, behind=g_suit)
            garments.append(g_on)
            belt(g_pants, waist - 0.020, (0.018, 0.016, 0.015))
            if "kravat" in SPEC:
                long_tie(g_suit, B["neck_01"][0].z - 0.074, waist - 0.004, SPEC["kravat"])
    if "blazer" in SPEC:
        def cut_shirt(bm):
            uvl = bm.loops.layers.uv.active
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if atlas_shirt(f, uvl, L_)], context="FACES")
        edit(g_suit, cut_shirt)
        knit = np.array(SPEC["c3"], np.float32) * (0.80 + 0.22 * (np.sin(np.arange(512) * TAU_ / 9) * 0.5 + 0.5)[None, :, None] + 0.10 * value_noise(512, 128, rng, 2)[..., None])
        M_kn = pbr("bogazli", rough=0.95, spec=0.12, double=True, img=to_image("bogazli", knit, TEX))
        garments.remove(g_outer)
        bpy.data.objects.remove(g_outer, do_unlink=True)
        g_outer = dup(body, "Kazak")            # knitted front follows the body, no keyhole as in the sweater
        garments.append(g_outer)
        delete_verts(g_outer, np.arange(len(g_outer.data.vertices)) >= BODY_N)
        set_coords(g_outer, coords(g_outer) + vert_normals(g_outer) * 0.006)
        subdivide(g_outer)
        c = coords(g_outer)
        delete_verts(g_outer, (c[:, 2] > B["neck_01"][0].z + 0.01) | (weights(g_outer, *ARM) > 0.25) | (c[:, 1] > body_axis(c, c[:, 2])) | (np.abs(c[:, 0]) > (0.10 if "acik" not in SPEC else 0.14)) | (c[:, 2] < (B["spine_02"][0].z - 0.02 if "acik" not in SPEC else waist - 0.05)))
        js = tree(g_suit)
        c = coords(g_outer)
        for i in range(len(c)):                             # stays behind the lapels
            h = js.ray_cast(Vector((c[i, 0], -0.6, c[i, 2])), Vector((0, 1, 0)), 1.0)[0]
            if h and h.y < c[i, 1] + 0.03 and c[i, 1] < h.y + 0.004:
                c[i, 1] = h.y + 0.004
        set_coords(g_outer, c)
        cube_uvs(g_outer, 3.0)
        set_mat(g_outer, M_kn)
        g_outer.name = "Kazak"
        turtleneck(M_kn)
    if "coat" in SPEC:
        c = coords(g_suit)                      # the vent of the jacket would stick out of the back of the coat
        delete_verts(g_suit, (c[:, 2] > B["thigh_l"][0].z - 0.14) & (c[:, 2] < B["spine_02"][0].z) & (c[:, 1] > body_axis(c, c[:, 2]) - 0.02) & (weights(g_suit, *ARM) < 0.2))
        zt, zb = float(coords(g_outer)[:, 2].max()), float(coords(g_outer)[:, 2].min())
        edit(g_outer, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002))
        subdivide(g_outer)
        loosen(g_outer, 0.016, 1.0, zt - 0.16)
        keep_outside(g_outer, [g_suit], 0.011)
        hem = B["calf_l"][0].z + 0.045
        new_skirt(g_outer, g_suit, zb + 0.060, hem, rings=26, gap=0.011, flare=1.03)
        reweight_low(g_outer, g_suit, B["thigh_l"][0].z + 0.02)
        skirt_weights(g_outer, B["thigh_l"][0].z + 0.05)
        push_out(g_outer, [g_suit], 0.008)
        XT, XB = 0.060, 0.062
        front_opening(g_outer, XT, zt, XB, hem)
        co = np.array(SPEC["coat"], np.float32) * (0.95 + 0.07 * value_noise(1024, 6, rng, 3) + 0.04 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
        M_coat = pbr("onluk", rough=0.85, spec=0.2, double=True, img=to_image("onluk", co, TEX), nrm=to_image("onluk_n", normal_from_height(value_noise(1024, 256, rng, 2) * 0.3 + value_noise(1024, 5, rng, 3) * 6.0, 0.6), TEX, noncolor=True), nrm_strength=0.6)
        M_cs = pbr("onluk_kenar", tuple(0.93 * q_ for q_ in SPEC["coat"]), rough=0.85, spec=0.2, double=True)
        for sx in (1, -1):
            ln = edge_line(g_outer, sx, XT, zt, XB, hem)
            bd = placket(g_outer, ln, sx, 0.026, 0.0028, "Onluk_Kenar%d" % sx)
            set_mat(bd, M_coat)
            extra.append(bd)
            z1 = B["spine_02"][0].z + 0.03
            zs = np.linspace(z1, zt - 0.012, 20)
            lp = np.stack([np.interp(zs, ln[:, 2], ln[:, i]) for i in range(3)], 1)
            u_ = (zs - z1) / (zs[-1] - z1)
            wd = 0.006 + 0.066 * np.clip(u_ / 0.72, 0, 1) * (1 - 0.55 * np.clip((u_ - 0.74) / 0.06, 0, 1))
            lapel = placket(g_outer, lp, sx, list(wd), 0.0058, "Onluk_Klapa%d" % sx)
            set_mat(lapel, M_cs)
            extra.append(lapel)
            e = pocket(g_outer, "Onluk_Cep%d" % sx, (sx * 0.128, 0, B["thigh_l"][0].z + 0.01), (1, 0, 0), (0, 0, 1), 0.125, 0.155, (0, 1, 0), lift=0.0035, reach=0.45)
            set_mat(e, M_cs)
            extra.append(e)
            if sx > 0:
                for i in range(4):
                    p = ln[int(3 + i * 4)]
                    b = disc("Onluk_Dugme%d" % i, (p[0] + 0.013, p[1] - 0.002, p[2]), (0.1, -1, 0), 0.0085, 0.003)
                    copy_weights(bd, b, 1)
                    set_mat(b, pbr("onluk_dugme", (0.70, 0.70, 0.69), rough=0.4))
                    extra.append(b)
        e = pocket(g_outer, "Onluk_CepG", (0.108, 0, B["spine_03"][0].z + 0.050), (1, 0, 0), (0, 0, 1), 0.085, 0.100, (0, 1, 0), lift=0.0035)
        set_mat(e, M_cs)
        extra.append(e)
        collar(g_outer, M_cs, h=0.022, fold=0.036)
        px_, pz_ = 0.128, B["spine_03"][0].z + 0.095               # pen clipped in the breast pocket
        ph_ = tree(g_outer, e).ray_cast(Vector((px_, -0.6, pz_)), Vector((0, 1, 0)), 1.0)[0]
        if ph_:
            kl = tube("Onluk_Kalem", [ph_ + Vector((0, -0.003, -0.030)), ph_ + Vector((0, -0.004, 0.030))], 0.0036, 8)
            set_mat(kl, pbr("kalem", (0.03, 0.04, 0.09), rough=0.3))
            rigid(kl, g_outer, ph_)
            extra.append(kl)
        set_mat(g_outer, M_coat)
        cube_uvs(g_outer, 2.0)
        solidify(g_outer, 0.0026)
        g_outer.name = "Onluk"
    if "blazer" in SPEC:                        # lanyard with the card
        ts = tree(g_suit, g_outer)
        zc = B["spine_02"][0].z + 0.055
        M_ip = pbr("boyun_ipi", (0.03, 0.045, 0.10), rough=0.8)
        fy_ = lambda x, z: (ts.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)), 1.0)[0] or Vector((x, -0.1, z))).y
        for sx in (1, -1):
            p0, p1 = (sx * 0.060, B["neck_01"][0].z - 0.005), (0.0, zc)
            pts = []
            for i in range(13):
                u = i / 12
                x, z = p0[0] * (1 - u) ** 1.0, p0[1] + (p1[1] - p0[1]) * u
                pts.append((x, fy_(x, z) - 0.004, z))
            st = tube("Ip%d" % sx, pts, 0.0036, 6, flat=0.35)
            copy_weights(g_suit, st)
            set_mat(st, M_ip)
            extra.append(st)
        badge(g_outer if "acik" in SPEC else g_suit, 0.0, zc, (0.10, 0.25, 0.27), "Ece_Kart", drop=0.020, gap=0.006)
    if SPEC.get("gozluk"):
        glasses()
    CUT = 1.0
else:
    # --- navy scrub top under a charcoal zip hoodie, dark work trousers
    NAVY, COAL = SPEC.get("c1", (0.118, 0.142, 0.215)), SPEC.get("c2", (0.205, 0.207, 0.220))
    parts = split_loose(g_pants)
    c = coords(g_pants)
    top = np.zeros(len(c), bool)
    for p in parts:
        if c[p, 2].min() > 0.6:
            top[p] = True
    delete_verts(g_pants, top)
    subdivide(g_pants)
    set_coords(g_pants, coords(g_pants) + vert_normals(g_pants) * 0.005)
    d, n = garment_tex("male_casualsuit02", SPEC.get("c3", (0.155, 0.160, 0.185)), "baris_pantolon", detail=0.45, ao=0.6)
    M_work = pbr("is_pantolonu", rough=0.88, img=d, nrm=n, spec=0.2, double=True)
    set_mat(g_pants, M_work)
    M_pk = pbr("is_pantolonu_cep", (0.0195, 0.0205, 0.0275), rough=0.9, spec=0.2, double=True)      # linear value of the trousers
    # scrub top: deeper V, a little longer than the hoodie
    subdivide(g_inner)
    c = coords(g_inner)
    zi = float(c[:, 2].min())
    k = np.clip((B["spine_02"][0].z - c[:, 2]) / (B["spine_02"][0].z - zi), 0, 1) * (1 - np.clip(weights(g_inner, *ARM) * 2, 0, 1))
    c[:, 2] -= k * (zi - (B["thigh_l"][0].z - SPEC.get("etek", SPEC.get("boy", 0.055))))
    set_coords(g_inner, c + vert_normals(g_inner) * 0.004)
    keep_outside(g_inner, [g_pants], 0.005 if "etek" not in SPEC else 0.016)
    if "etek" in SPEC:                          # the long gown follows the thighs when the figure sits
        reweight_low(g_inner, g_pants, B["thigh_l"][0].z + 0.02)
    V = v_neck(g_inner, 0.098, 0.170) if "polo" not in SPEC else None
    tone = np.array(NAVY, np.float32) * (0.88 + 0.22 * value_noise(1024, 6, rng, 3) + 0.10 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
    nn = to_image("baris_kumas_n", normal_from_height(value_noise(1024, 256, rng, 2) * 0.35 + value_noise(1024, 5, rng, 3) * 7.0, 0.7), TEX, quality=85, noncolor=True)
    M_navy = pbr("scrub", rough=0.88, img=to_image("baris_scrub", tone, TEX), nrm=nn, nrm_strength=0.6, spec=0.2, double=True)
    if V:
        v_edges(g_inner, V, 0.020, 0.0022, M_navy, "Baris_ScrubYaka")
    set_mat(g_inner, M_navy)
    cube_uvs(g_inner, 2.2)
    if "polo" in SPEC:
        g_on = front_shell(M_navy, B["spine_03"][0].z - 0.02, 0.120, 0.0065, "Polo_On", top=-0.046)
        garments.append(g_on)
        polo_collar(M_navy, [g_on, g_inner])
    # hoodie from the sweater
    zt, zb = float(coords(g_outer)[:, 2].max()), float(coords(g_outer)[:, 2].min())
    subdivide(g_outer)
    loosen(g_outer, 0.007, 0.985, zt - 0.17)
    c = coords(g_outer)
    k = np.clip((zt - 0.20 - c[:, 2]) / (zt - 0.20 - zb), 0, 1) * (1 - np.clip(weights(g_outer, *ARM) * 2, 0, 1))
    dz = zb - (B["thigh_l"][0].z - 0.015)
    c -= vert_normals(g_outer) * (0.011 * np.clip(weights(g_outer, "upperarm_l", "upperarm_r", "clavicle_l", "clavicle_r") * 1.2, 0, 1))[:, None]
    c[:, 2] -= k * dz
    set_coords(g_outer, c)
    keep_outside(g_outer, [g_pants, g_inner], 0.009)
    zb -= dz
    XT, XB = 0.070, 0.066
    front_opening(g_outer, XT, zt, XB, zb)
    cut_sleeves(g_outer, 0.60, cuff=0.17, flare=0.006, ripple=0.0045)
    fl = np.array(COAL, np.float32) * (0.86 + 0.24 * value_noise(1024, 8, rng, 3) + 0.30 * (value_noise(1024, 256, rng, 2) - 0.5))[..., None]
    nf = to_image("baris_polar_n", normal_from_height(value_noise(1024, 200, rng, 2) * 0.8 + value_noise(1024, 6, rng, 3) * 7.0, 0.8), TEX, quality=85, noncolor=True)
    M_fleece = pbr("kapsonlu", rough=0.97, img=to_image("baris_polar", fl, TEX), nrm=nf, nrm_strength=0.7, spec=0.12, double=True)
    M_zip = pbr("fermuar", (0.30, 0.30, 0.31), rough=0.35, metal=1.0)
    for sx in (1, -1):
        ln = edge_line(g_outer, sx, XT, zt, XB, zb)
        bd = placket(g_outer, ln, sx, 0.013, 0.0030, "Baris_Kenar%d" % sx)
        set_mat(bd, M_fleece)
        z_ = placket(g_outer, ln, -sx, SPEC.get("fermuar", 0.0040), 0.0018, "Baris_Fermuar%d" % sx)
        set_mat(z_, M_zip)
        extra += [bd, z_]
        e = pocket(g_outer, "Baris_Cep%d" % sx, (sx * 0.125, 0, zb + 0.125), (1, 0, 0), (0, 0, 1), 0.095, 0.140, (0, 1, 0))
        set_mat(e, M_fleece)
        extra.append(e)
        t0 = Vector(ln[-5]) + Vector((sx * 0.018, -0.008, 0))       # draw string
        cs = tree(g_outer)
        pts = []
        for i in range(8):
            q_ = t0 + Vector((sx * 0.002 * i, 0, -0.020 * i))
            h = cs.ray_cast(Vector((q_.x, -0.5, q_.z)), Vector((0, 1, 0)), 1.0)[0]
            pts.append((q_.x, (h.y if h else q_.y) - 0.0035, q_.z))
        st = tube("Baris_Ip%d" % sx, pts, 0.0020, 6)
        set_mat(st, M_fleece)
        copy_weights(g_outer, st)
        extra.append(st)
        # cargo pocket on the outer thigh
        th, kn = B["thigh_l"][0], B["calf_l"][0]
        m_ = th.lerp(kn, 0.62)
        e = pocket(g_pants, "Baris_Kargo%d" % sx, (sx * m_.x, m_.y - 0.005, m_.z), (0, 1, 0), (0, 0, 1), 0.120, 0.165, (-sx, 0, 0), lift=0.0045)
        set_mat(e, M_pk)
        extra.append(e)
        e = pocket(g_pants, "Baris_Kapak%d" % sx, (sx * m_.x, m_.y - 0.005, m_.z + 0.075), (0, 1, 0), (0, 0, 1), 0.126, 0.045, (-sx, 0, 0), lift=0.0075)
        set_mat(e, M_pk)
        extra.append(e)
    # hood lying on the shoulders
    nk = Vector(B["neck_01"][0])
    vs, uv, fs = [], [], []
    NS, NP = 44, 16
    bv = tree(g_outer)
    for i in range(NS + 1):
        a = math.radians(-32 + 244 * i / NS)                       # front left -> back -> front right
        bk = max(0.0, math.sin(a)) ** 1.3                           # 1 at the back
        c0 = Vector((math.cos(a) * (0.083 + 0.004 * bk), nk.y + 0.004 + math.sin(a) * 0.074 + 0.022 * bk, nk.z + 0.022 - 0.030 * bk - 0.034 * max(0.0, -math.sin(a)) * 2))
        out = Vector((math.cos(a), math.sin(a), 0))
        ro, rz = 0.013 + 0.032 * bk, 0.019 + 0.068 * bk
        for k in range(NP):
            b_ = TAU_ * k / NP
            fold_ = 1 + 0.10 * math.sin(3 * b_ + 5 * a) * bk
            q_ = c0 + out * math.cos(b_) * ro * fold_ + Vector((0, 0, math.sin(b_) * rz * fold_ - 0.022 * bk * max(0.0, math.cos(b_))))
            loc, nn_, _, dd = bv.find_nearest(q_, 0.05)
            if loc is not None and (q_ - loc).dot(nn_) < 0.002 and math.cos(b_) > -0.4:
                q_ = loc + nn_ * 0.002
            vs.append(q_)
            uv.append((i / NS * 1.3, k / NP * 0.5))
    for i in range(NS):
        for k in range(NP):
            j = (k + 1) % NP
            fs.append((i * NP + k, i * NP + j, (i + 1) * NP + j, (i + 1) * NP + k))
    fs += [tuple(range(NP))[::-1], tuple(NS * NP + k for k in range(NP))]
    hood = new_mesh("Baris_Kapson", vs, fs, uv)
    subdivide(hood)
    copy_weights(g_outer, hood)
    set_mat(hood, M_fleece)
    extra.append(hood)
    set_mat(g_outer, M_fleece)
    cube_uvs(g_outer, 2.0)
    if NPC.get("yaka"):
        collar(g_outer, M_fleece, h=0.040, fold=0.022)
    solidify(g_outer, 0.0040)
    badge(g_outer, 0.092, B["spine_03"][0].z + 0.070, (0.20, 0.34, 0.52), "Baris_Kart", gap=0.010 if "polo" not in SPEC else 0.020)
    # disposable gloves tucked into the left trouser pocket
    M_gl = pbr("eldiven", (0.80, 0.80, 0.76), rough=0.55, double=True)
    gp = Vector((B["thigh_l"][0].x + 0.075, B["thigh_l"][0].y - 0.062, B["thigh_l"][0].z - 0.015))
    bp = tree(g_pants)
    for i, (dx, ln_) in enumerate(((-0.022, 0.062), (-0.010, 0.080), (0.002, 0.084), (0.014, 0.074), (0.0, 0.040))):
        pts = []
        for k in range(6):
            q_ = gp + Vector((dx * (0.5 + 0.5 * k / 5), 0, -0.010 - ln_ * k / 5))
            h = bp.ray_cast(Vector((q_.x, -0.6, q_.z)), Vector((0, 1, 0)), 1.0)[0]
            pts.append((q_.x, (h.y if h else q_.y) - 0.004 - 0.002 * (i % 2), q_.z))
        f_ = tube("Baris_Eldiven%d" % i, pts, [0.0085, 0.0085, 0.0078, 0.0075, 0.0070, 0.0030] if i < 4 else [0.017, 0.019, 0.018, 0.016, 0.013, 0.008], 8, flat=0.35)
        set_mat(f_, M_gl)
        rigid(f_, g_pants, gp)
        extra.append(f_)
    g_inner.name, g_pants.name, g_outer.name = "Baris_Scrub", "Baris_Pantolon", "Baris_Kapsonlu"
    if NPC.get("telsiz"):                       # radio on the belt, right hip
        hz = B["thigh_l"][0].z + 0.005
        h = tree(g_pants, g_outer).ray_cast(Vector((-0.6, B["thigh_l"][0].y + 0.02, hz)), Vector((1, 0, 0)), 1.0)[0]
        M_rd = pbr("telsiz", (0.022, 0.022, 0.024), rough=0.55)
        C_ = h + Vector((-0.021, 0, -0.010))
        for nm, cx, sz in (("g", Vector((0, 0, 0)), (0.034, 0.058, 0.120)), ("d", Vector((0.0, -0.016, 0.066)), (0.014, 0.014, 0.014))):
            v_ = [C_ + cx + Vector((a * sz[0] / 2, b_ * sz[1] / 2, d_ * sz[2] / 2)) for a in (-1, 1) for b_ in (-1, 1) for d_ in (-1, 1)]
            bx = new_mesh("Telsiz_" + nm, v_, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [(0, 0)] * 8)
            m_ = bx.modifiers.new("b", "BEVEL")
            m_.width, m_.segments = 0.004, 2
            select_only(bx)
            bpy.ops.object.modifier_apply(modifier="b")
            set_mat(bx, M_rd)
            rigid(bx, g_pants, h)
            extra.append(bx)
        an_ = tube("Telsiz_anten", [C_ + Vector((0, 0.016, 0.058)), C_ + Vector((0, 0.016, 0.150))], [0.0058, 0.0042], 10)
        set_mat(an_, M_rd)
        rigid(an_, g_pants, h)
        extra.append(an_)
    CUT = 0.60

if DROP:                                    # parts this person does not wear (matched by object or material name)
    for o in [o for o in extra if o.name.startswith(DROP) or (o.data.materials and o.data.materials[0].name.startswith(DROP))]:
        extra.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)

# shoes
sd = os.path.join(MH, os.path.dirname(SPEC["shoes"]))
sf = [f for f in os.listdir(sd) if f.endswith(".png")]
sdif = next(f for f in sf if "diff" in f.lower() or "norm" not in f.lower() and "ao" not in f.lower())
a = resize(load_rgba(os.path.join(sd, sdif))[..., :3], 1024)
L = lum(a)[..., None]
gain, col = SPEC["shoe"]
if gain is None:                            # white leather: keep only the local detail of the dark original
    loc = blur(blur(L[..., 0], 30), 30) + 0.04
    L = (1 + (np.clip(L[..., 0] / loc, 0.35, 1.35) - 1) * (0.45 if FEM else 0.24))[..., None]
    gain = 1.0
a = np.clip(L * gain, 0, 1 if gain != 1.0 else 1.3) * np.array(col, np.float32)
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
if BUILD in ("nuray", "baris"):             # open V neck: the skin under it stays
    fore |= (np.abs(bc[:, 0]) < 0.085) & (bc[:, 2] > B["neck_01"][0].z - 0.19) & (weights(body, *ARM) < 0.1)
if not PLAYER:                              # nothing of the body may show through pocket slits
    arm_w = weights(body, *ARM, *[g.name for g in body.vertex_groups if g.name in B and any(f in g.name for f in ("index", "middle", "ring", "pinky", "thumb"))])
    kill |= (bc[:, 2] > 0.16) & (bc[:, 2] < B["spine_02"][0].z) & (arm_w < 0.3)
if BUILD == "nuray":                        # shoulder and upper arm under the short sleeve
    for s in "lr":
        h, e = (np.array(x) for x in B["upperarm_" + s])
        u = (bc - h) @ (e - h) / ((e - h) @ (e - h))
        kill |= (weights(body, "upperarm_" + s, "clavicle_" + s) > 0.5) & (u < 0.52) & (np.abs(bc[:, 0]) > 0.10)
if NPC.get("etek"):                         # legs are replaced by the tights
    kill |= (bc[:, 2] > 0.05) & (bc[:, 2] < B["spine_01"][0].z) & (weights(body, "thigh_l", "thigh_r", "calf_l", "calf_r", "pelvis", "foot_l", "foot_r") > 0.5)
if HIRKA or BUILD == "suit":                # arms under long sleeves
    for s in "lr":
        u, _ = arm_t(bc, s)
        kill |= (weights(body, "upperarm_" + s, "lowerarm_" + s) > 0.5) & (u < CUT - 0.20)
if HIRKA and BUILD == "nuray":
    finger = weights(body, *[g.name for g in body.vertex_groups if any(f in g.name for f in ("index", "middle", "ring", "pinky", "thumb"))])      # the fingers have bones of their own
    # shoulders and sides of the chest under the cardigan
    kill |= (np.abs(bc[:, 0]) > 0.092) & (bc[:, 2] < B["neck_01"][0].z - 0.02) & (bc[:, 2] > B["spine_01"][0].z) & (weights(body, "lowerarm_l", "lowerarm_r", "hand_l", "hand_r") < 0.05) & (finger < 0.05)
    kill |= (bc[:, 1] > B["neck_01"][0].y + 0.010) & (bc[:, 2] < B["neck_01"][0].z - 0.004) & (bc[:, 2] > B["spine_02"][0].z) & (weights(body, *ARM) < 0.3)      # nape below the collar
kill |= hidden & ~fore
scalp_keep = scalp_w.copy()
hairbase = dup(body, "hairbase")            # untouched copy used for growing hair
delete_verts(body, kill)


# ================================================================== 5. hair cards
def hair_texture(name, strips=8, size=1024):
    rgb = np.zeros((size, size, 3), np.float32)
    alpha = np.zeros((size, size), np.float32)
    v = np.linspace(0, 1, size)                       # 0 tip .. 1 root
    base = np.array(SPEC["hair"], np.float32)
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
            if "silver" in SPEC and rng.random() < SPEC["silver"][s]:
                col = np.array(SPEC.get("silver_col", (0.50, 0.485, 0.47)), np.float32) * rng.uniform(0.7, 1.15)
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
    st = tris[sc]
    area = np.linalg.norm(np.cross(P[st[:, 1]] - P[st[:, 0]], P[st[:, 2]] - P[st[:, 0]]), axis=1)
    obst_v, obst_f = [Vector(p) for p in P[:BODY_N]], [tuple(int(i) for i in t) for t in tris]
    for g in (([g_outer] + ([g_blouse] if BUILD == "sila" else [g_suit] if BUILD == "suit" else [])) if HAIR == "sila" or "kuyruk" in SPEC else []):
        off = len(obst_v)
        obst_v += [v.co.copy() for v in g.data.vertices]
        obst_f += [tuple(i + off for i in p.vertices) for p in g.data.polygons]
    bvh = BVHTree.FromPolygons(obst_v, obst_f)
    n_cards = {"sila": 950, "alp": 1500, "nuray": 1500, "zeki": 1500, "baris": 1900}[HAIR]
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
        if (HAIR == "sila"):
            seg, steps = 0.0125, 30
            bk = np.clip((p[1] - HEAD_C[1] + 0.02) / 0.05, 0, 1)            # back of the head falls straight
            comb = np.array([sgn * (0.9 + 0.4 * front) * (1 - 0.92 * bk) + rng.normal(0, 0.18), 0.55 - 0.35 * front, -0.2 - 0.5 * bk])
            v = n * (0.22 + 0.16 * layer) + comb * 0.8
            zend = B["neck_01"][0].z - 0.005 + rng.uniform(-0.055, 0.035)
            if "kut" in SPEC:                       # blunt bob
                zend = EYE_Z - SPEC["kut"] + rng.uniform(-0.008, 0.008) + 0.012 * bk
            off = 0.004 + 0.014 * layer
            grav, amp, wl = 0.17, rng.uniform(0.005, 0.010), rng.uniform(0.055, 0.085)
            width = rng.uniform(0.013, 0.022)
            if "kut" in SPEC:
                amp *= SPEC.get("dalga", 0.45)
        elif HAIR == "nuray":                   # combed flat towards the bun
            if p[2] < EYE_Z + 0.004 and p[1] < HEAD_C[1] + 0.030:
                continue                            # nothing over the ears
            seg, steps, zend = 0.011, 26, -9
            v = BUN - p
            v -= n * (v @ n)
            off = 0.002 + 0.008 * layer * (0.45 + 0.55 * up)
            grav, amp, wl = 0.0, rng.uniform(0.0004, 0.0012), rng.uniform(0.06, 0.10)
            width = rng.uniform(0.011, 0.018)
        elif HAIR == "zeki":                    # receding and thin on top, parted on his left, combed over to the right
            if (front > 0.45 and abs(p[0] - 0.006) > 0.040 and p[2] > EYE_Z + 0.052) or (front > 0.45 and p[2] < EYE_Z + 0.072 and abs(p[0]) < 0.055) or (up > 0.5 and rng.random() < 0.22):
                continue
            sd = 1.0 if p[0] > 0.034 else -1.0
            steps = 10
            seg = (0.030 + 0.030 * up) * rng.uniform(0.8, 1.15) / steps
            v = n * 0.05 + np.array([sd * 0.9 * up, 0.70 + 0.55 * front * up, -0.95 * (1 - up)]) + rng.normal(0, 0.05, 3)
            zend, off = -9, 0.002 + 0.008 * layer * (0.55 + 0.45 * up)
            grav, amp, wl = 0.20 - 0.14 * up * front, rng.uniform(0.0008, 0.0022), rng.uniform(0.05, 0.08)
            width = rng.uniform(0.008, 0.013)
        elif HAIR == "baris":                   # short, messy, a few locks fall on the forehead
            ln = (0.026 + 0.034 * up + 0.018 * front * up) * rng.uniform(0.75, 1.25) * SPEC.get("sac_boy", 1.0)
            steps = 11
            seg = ln / steps
            mess = 0.9 * math.sin(p[0] * 55 + 1.3) + 0.7 * math.cos(p[1] * 48)
            sweep = np.array([0.45 * mess * up + 0.25 * np.sign(p[0]) * (1 - up), -0.75 * front * up + 0.50 * (1 - front), 0.20 * up - 0.9 * (1 - up)])
            v = n * (0.08 + 0.14 * up) + sweep * 0.95 + rng.normal(0, 0.12, 3)
            zend, off = -9, 0.003 + 0.016 * layer * (0.35 + 0.65 * up) * SPEC.get("sac_boy", 1.0)
            grav, amp, wl = 0.20, rng.uniform(0.0020, 0.0045) * min(1.0, SPEC.get("sac_boy", 1.0) * 1.3), rng.uniform(0.034, 0.052)
            width = rng.uniform(0.010, 0.017)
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
            if HAIR == "nuray":
                nn = np.array(bvh.find_nearest(Vector(path[-1]))[1])
                v = BUN - path[-1]
                if np.linalg.norm(v) < 0.022:
                    break
                v -= nn * (v @ nn)
            v = v * (1 - grav) + down * grav
            v /= np.linalg.norm(v)
            q = path[-1] + v * seg
            loc, nn, idx, dist = bvh.find_nearest(Vector(q))
            if loc is not None:
                sd = (Vector(q) - loc).dot(nn)
                want = off * min(1.0, (k + 1) / 3)
                cap = {"zeki": 0.002, "baris": 0.009 * SPEC.get("sac_boy", 1.0)}.get(HAIR)
                if "kut" in SPEC and q[2] > EYE_Z - 0.02:
                    cap = 0.006
                if cap is not None and sd > want + cap:             # hair lies on the head, no spikes
                    q = np.array(loc + nn * (want + cap))
                if sd < want and dist < 0.06:
                    if (HAIR == "sila") and q[2] < B["neck_01"][0].z + 0.02:
                        want = min(want, 0.008)                         # rests on the shoulder, then ends
                        left = min(left, 3)
                    q = np.array(loc + nn * want)
            if (HAIR == "sila") and q[1] < fy + 0.075 and chin_z - 0.06 < q[2] < EYE_Z + 0.055:
                lim = 0.066 + 0.012 * layer                             # keep the face free
                if abs(q[0]) < lim:
                    q[0] = lim * (1 if q[0] * sgn >= 0 else -1) * sgn if abs(q[0]) > 1e-4 else lim * sgn
                q[1] = max(q[1], fy + 0.028)
            if "kut" in SPEC and q[2] < EYE_Z:      # the bob hangs close to the head
                rr_ = math.hypot(q[0], q[1] - HEAD_C[1])
                lm_ = 0.093 + 0.011 * layer
                if rr_ > lm_:
                    q[0], q[1] = q[0] * lm_ / rr_, HEAD_C[1] + (q[1] - HEAD_C[1]) * lm_ / rr_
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
        if HAIR == "nuray":                     # silver strands only at the temples
            s = rng.integers(6, 8) if (front > 0.4 and abs(roots[i][0]) > 0.035 and rng.random() < 0.6) else rng.integers(0, 6)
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
    if "kuyruk" in SPEC:
        add_tail(V, F, U, NR, bvh)
        if "bukle" in SPEC:
            add_locks(V, F, U, NR, bvh)
    elif HAIR == "nuray":
        add_bun(V, F, U, NR)
    if "biyik" in SPEC or "sakal_boy" in SPEC:
        face_hair(V, F, U, NR, P, N, tris)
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
        k = float(np.clip((zc - vtx.co.z) / max(zc - z1, 1e-3), 0, 1)) * 0.45 if (HAIR == "sila") else 0.0
        g.add([vtx.index], 1 - k, "REPLACE")
        if k > 0:
            g2.add([vtx.index], k, "REPLACE")
    set_mat(o, pbr("sac", rough=0.72, spec=0.18, img=hair_texture(ROLE + "_sac"), alpha=True, double=True))
    return o


P0 = coords(hairbase)[:BODY_N]
_sel = P0[(np.abs(P0[:, 0]) < 0.02) & (np.abs(P0[:, 2] - (EYE_Z - 0.022)) < 0.012)]
if "kuyruk" in SPEC:
    _sel = P0[(np.abs(P0[:, 0]) < 0.02) & (np.abs(P0[:, 2] - (EYE_Z + SPEC["kuyruk"][0])) < 0.012)]
BUN = np.array([0.0, float(_sel[:, 1].max()), EYE_Z + SPEC.get("kuyruk", (-0.022,))[0]])       # where the low bun sits on the skull


def add_bun(V, F, U, NR):
    """Coiled bun: strand cards wound around a flattened ball."""
    ax = np.array([0, 0.985, -0.17])
    bx = np.array([1.0, 0, 0])
    cx = np.cross(ax, bx)
    C = BUN + ax * 0.024
    pt = lambda th, ph, k: C + ax * math.cos(th) * 0.033 * k + (bx * math.cos(ph) + cx * math.sin(ph)) * math.sin(th) * 0.047 * k
    for i in range(420):
        th, ph, ln, k = rng.uniform(0.12, 1.9), rng.uniform(0, TAU_), rng.uniform(1.0, 2.0), 1 + rng.uniform(-0.03, 0.07)
        s, w = rng.integers(0, 6), rng.uniform(0.10, 0.17)
        k += 0.045 * math.sin(th * 7.0 + ph * 0.9)                  # rope-like coils
        base, m = len(V), 10
        for j in range(m + 1):
            q, a = j / m, ph + ln * j / m
            t2 = th + 0.28 * q
            e = 0.35 + 0.65 * math.sin(math.pi * min(1, q * 0.9 + 0.08))
            for sg in (-1, 1):
                x = pt(t2 + sg * w * e, a, k)
                V.append(x)
                U.append(((s + (0.02 if sg < 0 else 0.98)) / 8, 0.995 - 0.7 * q))
                nn = x - C
                NR.append(nn / np.linalg.norm(nn))
            if j:
                b2 = base + 2 * j
                F.append((b2 - 2, b2 - 1, b2 + 1, b2))
    core = new_mesh("Nuray_Topuz", *ball(C, ax, bx, cx, 0.031, 0.044))
    core.vertex_groups.new(name="head").add(list(range(len(core.data.vertices))), 1.0, "REPLACE")
    set_mat(core, pbr("topuz", tuple(0.75 * c for c in SPEC["hair"]), rough=0.9, spec=0.1))
    extra.append(core)


def add_tail(V, F, U, NR, bvh):
    """Ponytail: strand cards that leave the tie, arch back and fall; (height, length, curl)."""
    _, length, curl = SPEC["kuyruk"]
    C = BUN + np.array([0, 0.016, 0])
    n, seg = (900 if curl > 0.5 else 480), 0.012
    thick = 0.030 + 0.062 * curl
    for i in range(n):
        an, rr = rng.uniform(0, TAU_), math.sqrt(rng.random())
        d = np.array([math.cos(an) * rr, 0, math.sin(an) * rr])
        L_ = length * rng.uniform(0.72, 1.05)
        m = int(L_ / seg)
        c_, v = C.copy(), np.array([0, 1.0, 0.30])
        pts = []
        wl, ph = rng.uniform(0.045, 0.062), 3 * math.sin(an * 2) + rng.normal(0, 0.8)
        for k in range(m + 1):
            q = k / m
            rad = 0.010 + (thick - 0.010) * min(1.0, q * 3.2) ** 0.8 * (1 - 0.62 * max(0.0, q - 0.35) / 0.65)
            sd = np.array([1.0, 0, 0])
            up_ = np.cross(sd, v)
            p = c_ + (sd * d[0] + up_ * d[2]) * rad
            w_ = curl * 0.011 * min(1.0, q * 3)
            p = p + sd * w_ * math.sin(TAU_ * k * seg / wl + ph) + up_ * w_ * math.cos(TAU_ * k * seg / wl + ph)
            if curl <= 0.5:
                p = p + sd * 0.006 * q * math.sin(TAU_ * k * seg / 0.10 + 2 * an)
            loc, nn, _, dist = bvh.find_nearest(Vector(p))
            if loc is not None and (Vector(p) - loc).dot(nn) < 0.006 and q > 0.05:
                p = np.array(loc + nn * 0.006)
            pts.append(p)
            v = v * 0.80 + np.array([0, 0.02, -1.0]) * 0.20
            v /= np.linalg.norm(v)
            c_ = c_ + v * seg
        pts = np.array(pts)
        tan = np.gradient(pts, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
        out = np.array([d[0], 0.35, d[2] * 0.3]) + 1e-3
        s, w = rng.integers(0, 6), rng.uniform(0.006, 0.011) * (1 + 0.3 * curl)
        base = len(V)
        for k in range(m + 1):
            o_ = out - tan[k] * (out @ tan[k])
            o_ /= max(np.linalg.norm(o_), 1e-6)
            sd = np.cross(tan[k], o_)
            for sg in (-1, 1):
                V.append(pts[k] + sd * sg * w)
                U.append(((s + (0.02 if sg < 0 else 0.98)) / 8, 0.995 - 0.97 * k / m))
                NR.append(o_ + np.array([0, 0, 0.2]))
            if k:
                b = base + 2 * k
                F.append((b - 2, b - 1, b + 1, b))
    tie = tube("Toka", [Vector(C) + Vector((math.cos(TAU_ * k / 20) * 0.0125, 0.004, math.sin(TAU_ * k / 20) * 0.0125)) for k in range(20)], 0.0042, 8, True)
    to_bone(tie, "head")
    set_mat(tie, pbr("toka", (0.02, 0.02, 0.022), rough=0.8))
    extra.append(tie)


def add_locks(V, F, U, NR, bvh):
    """Loose curls that escape the ponytail at the temples and the hairline."""
    fy = float(eye_c[:, 1].min())
    for sg, dy, dz, ln, nc in [(s_, *q_) for s_ in (1, -1) for q_ in ((0.050, 0.050, 0.120, 26), (0.060, 0.040, 0.145, 30), (0.072, 0.030, 0.130, 26), (0.034, 0.066, 0.070, 14))]:
        h = bvh.ray_cast(Vector((sg * 0.2, fy + dy, EYE_Z + dz)), Vector((-sg, 0, 0)), 0.3)[0]
        if h is None:
            continue
        ph0 = rng.uniform(0, TAU_)
        for i in range(nc):
            m, seg = int(ln * rng.uniform(0.75, 1.05) / 0.006), 0.006
            jit, ph = rng.normal(0, 0.0032, 3), ph0 + rng.normal(0, 0.45)
            pts = []
            for k in range(m + 1):
                q = k / m
                a = TAU_ * k * seg / 0.040 + ph
                r_ = 0.0095 * min(1.0, q * 4) * (1 - 0.3 * q)
                p = np.array(h) + jit + np.array([sg * (0.004 + 0.010 * math.sin(math.pi * min(1, q * 1.2))) + r_ * math.cos(a), -0.008 * q + r_ * math.sin(a), 0.004 - k * seg * 0.92])
                loc, nn, _, _ = bvh.find_nearest(Vector(p))
                if loc is not None and (Vector(p) - loc).dot(nn) < 0.003:
                    p = np.array(loc + nn * 0.003)
                pts.append(p)
            pts = np.array(pts)
            tan = np.gradient(pts, axis=0)
            tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
            out, s, w, base = np.array([sg * 0.8, -0.6, 0.1]), rng.integers(0, 6), rng.uniform(0.0028, 0.0045), len(V)
            for k in range(m + 1):
                o_ = out - tan[k] * (out @ tan[k])
                o_ /= max(np.linalg.norm(o_), 1e-6)
                sd = np.cross(tan[k], o_)
                for g_ in (-1, 1):
                    V.append(pts[k] + sd * g_ * w)
                    U.append(((s + (0.02 if g_ < 0 else 0.98)) / 8, 0.995 - 0.97 * k / m))
                    NR.append(o_ + np.array([0, 0, 0.2]))
                if k:
                    b = base + 2 * k
                    F.append((b - 2, b - 1, b + 1, b))


def face_hair(V, F, U, NR, P, N, tris):
    """Short cards for a real beard ("sakal_boy": length) or a moustache ("biyik": length)."""
    lw = weights(hairbase, "lips")[:BODY_N]
    L = P[:BODY_N][lw > 0.5]
    mid = L[np.abs(L[:, 0]) < 0.008]
    top, half = float(mid[:, 2].max()), float(np.abs(L[:, 0]).max())
    cen = P[tris].mean(1)
    fr = cen[:, 1] < float(eye_c[:, 1].min()) + 0.045
    jobs = []
    if "biyik" in SPEC:
        arch = top + 0.0005 - 0.010 * np.clip(np.abs(cen[:, 0]) / (half + 0.006), 0, 1.3) ** 2
        jobs.append((fr & (np.abs(cen[:, 0]) < half + 0.002) & (cen[:, 2] > arch + 0.002) & (cen[:, 2] < arch + 0.0105), 460, SPEC["biyik"]))
    if "sakal_boy" in SPEC:
        full = np.zeros(len(P), np.float32)
        full[:len(beard)] = beard
        jobs.append((full[tris].min(1) > 0.45, 2600, SPEC["sakal_boy"]))
    for mask, n, ln in jobs:
        st = tris[mask]
        if not len(st):
            print("FACE HAIR: empty mask")
            continue
        area = np.linalg.norm(np.cross(P[st[:, 1]] - P[st[:, 0]], P[st[:, 2]] - P[st[:, 0]]), axis=1)
        for i in rng.choice(len(st), n, p=area / area.sum()):
            s1, r2 = math.sqrt(rng.random()), rng.random()
            bar = np.array([1 - s1, s1 * (1 - r2), s1 * r2])
            p, nn = bar @ P[st[i]], bar @ N[st[i]]
            nn = nn / np.linalg.norm(nn)
            v = np.array([0.45 * np.clip(p[0] / 0.03, -1, 1), 0, -1.0]) + nn * 0.35 + rng.normal(0, 0.08, 3)
            l_ = ln * rng.uniform(0.7, 1.15)
            sd = np.cross(v, nn)
            sd /= np.linalg.norm(sd)
            s, w, base = rng.integers(0, 8), rng.uniform(0.0022, 0.0040), len(V)
            for k in range(4):
                q = k / 3
                x = p - nn * 0.001 + v / np.linalg.norm(v) * l_ * q + nn * (0.0012 + 0.0022 * math.sin(math.pi * q * 0.7))
                for sg in (-1, 1):
                    V.append(x + sd * sg * w)
                    U.append(((s + (0.05 if sg < 0 else 0.95)) / 8, 0.95 - 0.80 * q))
                    NR.append(nn + np.array([0, 0, 0.1]))
                if k:
                    b = base + 2 * k
                    F.append((b - 2, b - 1, b + 1, b))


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


if SILA and "bileklik" not in DROP or NPC.get("bileklik"):
    band, _, _ = wrist_ring("Sila_Bileklik", "l", 0.90, 0.0008, 0.019)
    set_mat(band, pbr("bileklik", (0.90, 0.90, 0.87), rough=0.45, double=True))
    extra.append(band)
elif ROLE in ("alp", "nuray") and "saat" not in DROP:
    NM = ROLE.capitalize()
    strap, c0, d = wrist_ring(NM + "_SaatKayis", "l", 0.86, 0.0022, 0.017 if ROLE == "alp" else 0.012)
    if ROLE == "alp":
        set_mat(strap, pbr("saat_kayis", (0.075, 0.045, 0.03), rough=0.65, double=True))
    else:
        set_mat(strap, pbr("saat_kayis", (0.48, 0.48, 0.47), rough=0.32, metal=1.0, double=True))
    extra.append(strap)
    # outer side of the wrist = away from the body
    hd = Vector(B["hand_l"][1]) - Vector(B["hand_l"][0])
    pn = (Vector(B["index_01_l"][0]) - Vector(B["hand_l"][0])).cross(Vector(B["pinky_01_l"][0]) - Vector(B["hand_l"][0])).normalized()
    if pn.x < 0:
        pn = -pn
    pn = (pn - d * pn.dot(d)).normalized()
    far = max(((v.co - c0) - d * (v.co - c0).dot(d)).dot(pn) for v in strap.data.vertices)
    case = disc(NM + "_SaatKasa", c0 + pn * (far - 0.002), pn, 0.0195 if ROLE == "alp" else 0.0135, 0.0085 if ROLE == "alp" else 0.0065, 28)
    set_mat(case, pbr("saat_kasa", (0.45, 0.45, 0.46), rough=0.3, metal=1.0))
    dial = disc(NM + "_SaatKadran", c0 + pn * (far + (0.0052 if ROLE == "alp" else 0.0033)), pn, 0.0165 if ROLE == "alp" else 0.0112, 0.0012, 28)
    set_mat(dial, pbr("saat_kadran", (0.02, 0.02, 0.025) if ROLE == "alp" else (0.80, 0.80, 0.76), rough=0.12))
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
if not PLAYER and extra:
    join(extra, ROLE.capitalize() + "_Aksesuar")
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
        out = 0.30 if NPC.get("etek") else 0.17 if FEM else 0.21      # the arms clear a wide skirt
        up = Vector((sg * out, 0.05, -1)).normalized()
        up = q(X, -sw) @ up
        p.aim("upperarm_" + s, up, "lowerarm_" + s)
        lo = q(X, -sw * 1.15 - 13) @ Vector((sg * (0.20 if NPC.get("etek") else 0.05), 0.0, -1)).normalized()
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
        p.ik("thigh_" + s, "calf_" + s, "foot_" + s, Vector((sg * (0.088 if FEM else 0.10), ank.y, ank.z)), (sg * 0.12, -1, 0))
        r = p.acc("calf_" + s)
        p.d["foot_" + s] = r.inverted() @ q(Z, sg * 6)


def hand_to(p, s, tgt, pole, hd, want, fingers, thumb=6):
    """Puts one wrist at tgt; the hand points along hd and the palm faces want. Half of the twist goes to the forearm."""
    p.d["upperarm_" + s] = I
    p.d["lowerarm_" + s] = I
    p.ik("upperarm_" + s, "lowerarm_" + s, "hand_" + s, tgt, pole)
    hd, want = Vector(hd).normalized(), Vector(want)
    rest = (Vector(B["middle_01_" + s][0]) - Vector(B["hand_" + s][0])).normalized()
    for half in (True, False):
        pr = p.acc("lowerarm_" + s)
        r0 = (pr @ rest).rotation_difference(hd)
        cur = r0 @ pr @ PALM_IN[s]
        c1 = (cur - hd * cur.dot(hd)).normalized()
        c2 = (want - hd * want.dot(hd)).normalized()
        ang = math.atan2(hd.dot(c1.cross(c2)), c1.dot(c2))
        if half:
            lo = (p.head("hand_" + s) - p.head("lowerarm_" + s)).normalized()
            pu = p.acc("upperarm_" + s)
            p.d["lowerarm_" + s] = pu.inverted() @ Quaternion(lo, ang * 0.5) @ pu @ p.d["lowerarm_" + s]
        else:
            p.d["hand_" + s] = pr.inverted() @ Quaternion(hd, ang) @ r0 @ pr
    for f in FINGERS + ["thumb"]:
        for k in (1, 2, 3):
            p.d.pop("%s_0%d_%s" % (f, k, s), None)
    curl(p, s, fingers, thumb)


def posture(p):
    """Role-specific spine: Nuray upright, Zeki bent from years among the shelves, Baris drawn in."""
    if ROLE == "nuray":
        p.rot("spine_03", q(X, -1.5))
    elif ROLE == "zeki":
        p.rot("spine_01", q(X, 1.5))
        p.rot("spine_02", q(X, 3))
        p.rot("spine_03", q(X, 5))
        p.rot("neck_01", q(X, 4))
        p.rot("head", q(X, -11))
    elif ROLE == "baris":
        p.rot("spine_02", q(X, 2))
        p.rot("spine_03", q(X, 6))
        p.rot("neck_01", q(X, 4))
        p.rot("head", q(X, -8))
        for s, sg in (("l", 1), ("r", -1)):
            p.rot("clavicle_" + s, q(Z, -7 * sg))


def belly_y(z):
    c = np.concatenate([coords(o) for o in garments])
    m = (np.abs(c[:, 0]) < 0.06) & (np.abs(c[:, 2] - z) < 0.03)
    return float(c[m, 1].min())


CLASP_Z = B["spine_01"][0].z + 0.015
CLASP_Y = belly_y(CLASP_Z) if not PLAYER or NAME != ROLE else 0.0


def clasp(p, dz=0.0):
    """Hands folded in front of the body: left hand below, right hand over it."""
    hand_to(p, "l", (0.062, CLASP_Y - 0.040, CLASP_Z + dz), (1, 0.5, -0.6), (-0.86, -0.12, -0.50), (0.1, 1, 0.1), [16, 20, 22, 24])
    hand_to(p, "r", (-0.060, CLASP_Y - 0.078, CLASP_Z + 0.012 + dz), (-1, 0.5, -0.6), (0.86, -0.10, -0.50), (-0.1, 1, 0.1), [22, 24, 26, 28])


def staff_idle(p, t, br, sway):
    posture(p)
    legs_neutral(p)
    stance(p, (0.6 * sway, -0.6 * sway), br)
    if ROLE == "nuray":
        clasp(p, 0.002 * br)
        p.rot("head", q(Z, 2.0 * math.sin(TAU * t + 0.8)))
    elif ROLE == "zeki":                        # alert to a distant sound: short looks to the side
        look = math.sin(TAU * t) ** 3
        p.rot("head", q(Z, 9 * look), q(X, 0.8 * br))
    else:
        p.rot("head", q(Z, 2.5 * math.sin(TAU * t + 0.8)), q(X, 4 + 0.8 * br))
    return p


def a_talk(t):
    """Conversation loop used where the character stands at an interaction point."""
    p = Pose()
    br, sway = math.sin(TAU * t * 2), math.sin(TAU * t)
    p.loc = Vector((0.005 * sway, 0, -0.004))
    posture(p)
    legs_neutral(p)
    stance(p, (0.6 * sway, -0.6 * sway), br)
    lift = 0.5 - 0.5 * math.cos(TAU * t)         # 0 -> 1 -> 0
    beat = math.sin(TAU * t * 4) * lift
    if ROLE == "nuray":                          # calm: the hands stay folded, one short opening of the right hand
        clasp(p, 0.002 * br)
        a, b = Vector((-0.060, CLASP_Y - 0.078, CLASP_Z + 0.012)), Vector((-0.150, CLASP_Y - 0.150, CLASP_Z + 0.060 + 0.008 * beat))
        k = lift ** 1.5
        hand_to(p, "r", a.lerp(b, k), (-1, 0.5, -0.6), Vector((0.86, -0.10, -0.50)).lerp(Vector((0.35, -0.90, 0.10)), k), Vector((-0.1, 1, 0.1)).lerp(Vector((0.75, 0.1, 0.55)), k), [22, 24, 26, 28])
        p.rot("head", q(Z, 2 * sway), q(Y, 2.5 * lift), q(X, 1.5 * math.sin(TAU * t * 3)))
    elif ROLE == "zeki":                         # both hands close to the chest, small nervous movements
        z = B["spine_03"][0].z + 0.02
        for s, sg in (("l", 1), ("r", -1)):
            hand_to(p, s, (sg * (0.075 + 0.010 * lift), CLASP_Y - 0.085, z + 0.012 * beat * sg + 0.02 * lift), (sg, 0.4, -0.9), (-sg * 0.62, -0.30, 0.55), (-sg * 0.35, 1, 0.1), [30, 34, 38, 40], 10)
        p.rot("head", q(Z, 7 * math.sin(TAU * t) ** 3), q(X, 2.0 * math.sin(TAU * t * 3)))
    else:                                        # open palms, low, then dropping again
        for s, sg in (("l", 1), ("r", -1)):
            k = 0.35 + 0.65 * lift
            tgt = Vector((sg * (0.20 + 0.03 * lift), CLASP_Y - 0.06 - 0.07 * k, CLASP_Z - 0.02 + 0.09 * k + 0.008 * beat))
            hand_to(p, s, tgt, (sg, 0.6, -0.7), (-sg * 0.10, -1, -0.15 + 0.15 * k), (-sg * 0.75, 0.1, 0.65 * k), [14, 18, 22, 26])
        p.rot("head", q(Z, 5 * math.sin(TAU * t * 2) * lift), q(X, 5 - 4 * lift))
    return p



def a_idle(t):
    p = Pose()
    br = math.sin(TAU * t * 2)
    sway = math.sin(TAU * t)
    p.loc = Vector((0.006 * sway, 0, -0.004))
    p.rot("spine_01", q(Y, -0.6 * sway))
    if not PLAYER:
        return staff_idle(p, t, br, sway)
    if SILA:                                    # guarded: shoulders slightly drawn in, head a little low
        p.rot("spine_03", q(X, 2.5))
    else:                                       # weight slightly forward
        p.rot("spine_01", q(X, 2.0))
    legs_neutral(p)
    stance(p, (0.8 * sway, -0.8 * sway), br)
    p.rot("head", q(Z, 3.0 * math.sin(TAU * t + 0.8)), q(X, (3.0 if SILA else 1.0) + 0.8 * math.sin(TAU * t * 2 + 1)))
    return p


STRIDE = {"sila": 0.72, "alp": 0.80, "nuray": 0.70, "zeki": 0.62, "baris": 0.74}[ROLE]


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
    sw = {"zeki": 8, "nuray": 10, "baris": 9}.get(ROLE, 13) * math.cos(TAU * t)
    posture(p)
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


def a_situp(t):
    return a_sit(t, 1.0)


def a_sit(t, up=0.0):
    """up = 1: the same seat with the head raised (Final: he slowly looks up)."""
    p = Pose()
    br = math.sin(TAU * t * 2)
    p.rot("spine_01", q(X, 7))
    p.rot("spine_03", q(X, 8 - 4 * up + 0.8 * br))
    p.rot("neck_01", q(X, 6 - 10 * up))
    p.rot("head", q(X, 4 - 14 * up), q(Z, 1.5 * math.sin(TAU * t)))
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


def a_bend(t):
    """Leans down to the eye level of a seated person, hands resting above the knees."""
    p = Pose()
    br = math.sin(TAU * t * 2)
    p.loc = Vector((0, 0.13, -0.13))
    p.rot("pelvis", q(X, 24))
    p.rot("spine_01", q(X, 12))
    p.rot("spine_02", q(X, 8))
    p.rot("spine_03", q(X, 6 + 0.6 * br))
    p.rot("neck_01", q(X, -14))
    p.rot("head", q(X, -22 + 0.6 * br), q(Z, 1.5 * math.sin(TAU * t)))
    legs_neutral(p)
    for s, sg in (("l", 1), ("r", -1)):
        hip, knee = p.head("thigh_" + s), p.head("calf_" + s)
        hand_to(p, s, hip.lerp(knee, 0.62) + Vector((sg * 0.02, -0.085, 0.045)), (sg * 0.8, 0.6, 0.1), (-sg * 0.25, -0.55, -0.8), (0, 0.8, -0.6), [12, 14, 16, 18])
    return p


def a_reach(t):
    """Right hand moves something on a table in front of him, then returns: one pass of the loop."""
    p = a_idle(t)
    k = max(0.0, math.sin(math.pi * t)) ** 1.4
    a = p.head("hand_r")
    p.rot("spine_01", q(X, 9 * k))
    p.rot("spine_03", q(X, 7 * k))
    p.rot("head", q(X, 8 * k))
    hand_to(p, "r", a.lerp(Vector((-0.10 + 0.05 * math.sin(TAU * t), -0.56, 0.83)), k), (-0.6, 0.6, -0.6), Vector((0, 0, -1)).lerp(Vector((0.15, -1, -0.10)), k), Vector((1, 0.2, 0)), [20, 24, 28, 32])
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
CLIPS = [("idle", 150, a_idle, 5), ("walk", 36, a_walk, 1)]
CLIPS += [("phone", 150, a_phone, 5), ("sit", 150, a_sit, 5)] if PLAYER else [("talk", 150, a_talk, 5)]
if NAME != ROLE:
    CLIPS = CLIPS[:2] + [("talk", 150, a_talk, 5), ("sit", 150, a_sit, 5)] + ([("situp", 150, a_situp, 5)] if NPC.get("situp") else []) + [(n, 150, {"bend": a_bend, "reach": a_reach}[n], 5) for n in NPC.get("clips", ())]
for name, frames, fn, step in CLIPS:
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
    shot(PREV + "/%s_front.png" % NAME, (0, 0, HEIGHT * 0.5), (0, -4.2, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_side.png" % NAME, (0, 0, HEIGHT * 0.5), (4.2, 0, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_back.png" % NAME, (0, 0, HEIGHT * 0.5), (0.6, 4.2, HEIGHT * 0.55), 62, (480, 860))
    shot(PREV + "/%s_face.png" % NAME, (0, 0, ez - 0.03), (0.22, -0.95, ez), 75, (620, 860))
    show("walk", 4)
    shot(PREV + "/%s_walk.png" % NAME, (0, 0, HEIGHT * 0.5), (3.2, -2.7, HEIGHT * 0.55), 62, (480, 860))
    if not PLAYER or NAME != ROLE:
        shot(PREV + "/%s_chest.png" % NAME, (0, 0, B["spine_03"][0].z + 0.08), (0.1, -1.0, B["spine_03"][0].z + 0.15), 60, (620, 620))
        shot(PREV + "/%s_walk2.png" % NAME, (0, 0, HEIGHT * 0.5), (-3.2, -2.7, HEIGHT * 0.55), 62, (480, 860))
        show("talk", 40)
        shot(PREV + "/%s_talk.png" % NAME, (0, 0, HEIGHT * 0.66), (-1.2, -2.6, ez), 60, (620, 860))
if PREV and NAME != ROLE:
    show("sit", 0)
    shot(PREV + "/%s_sit.png" % NAME, (0, -0.2, HEIGHT * 0.5), (2.2, -3.2, HEIGHT * 0.6), 58, (480, 860))
    for n in NPC.get("clips", ()):
        show(n, 75)
        shot(PREV + "/%s_%s.png" % (NAME, n), (0, -0.2, HEIGHT * 0.5), (2.2, -3.2, HEIGHT * 0.6), 58, (480, 860))
if PREV and PLAYER and NAME == ROLE:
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
    shot(PREV + "/%s_phone.png" % NAME, (0, 0, HEIGHT * 0.8), (-1.3, -1.7, ez), 62, (620, 860))
    for o in [o for o in bpy.data.objects if o.name.startswith("prev_Ahize")]:
        bpy.data.objects.remove(o, do_unlink=True)
    show("sit", 0)
    shot(PREV + "/%s_sit.png" % NAME, (0, -0.2, HEIGHT * 0.5), (2.2, -3.2, HEIGHT * 0.6), 58, (480, 860))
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
if PREV and NAME == ROLE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PREV, ROLE + ".blend"))
