"""Shared helpers for the Sessiz Servis asset builders (Blender 4.5, metres, -Y forward / Z up)."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def select_only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


# ------------------------------------------------------------------ images
def load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)          # row 0 = bottom (v=0)


def resize(a, size):
    """Box/bilinear resize of a HxWxC array to size x size."""
    if a.ndim == 2:
        return resize(a[..., None], size)[..., 0]
    h, w = a.shape[:2]
    if h == size and w == size:
        return a
    if h % size == 0 and w % size == 0:
        fy, fx = h // size, w // size
        return a.reshape(size, fy, size, fx, -1).mean(axis=(1, 3))
    y = np.clip((np.arange(size) + 0.5) * h / size - 0.5, 0, h - 1)
    x = np.clip((np.arange(size) + 0.5) * w / size - 0.5, 0, w - 1)
    y0, x0 = y.astype(int), x.astype(int)
    y1, x1 = np.minimum(y0 + 1, h - 1), np.minimum(x0 + 1, w - 1)
    fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    return ((a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy)
            + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy)


def to_image(name, rgb, out_dir, fmt="JPEG", quality=90, noncolor=False):
    """Write array (HxWx3/4, 0..1, display-referred) to disk and return a packed-by-path image."""
    h, w = rgb.shape[:2]
    if rgb.shape[2] == 3:
        rgb = np.concatenate([rgb, np.ones((h, w, 1), rgb.dtype)], axis=2)
    img = bpy.data.images.new(name + "_tmp", w, h, alpha=(fmt == "PNG"))
    img.colorspace_settings.name = "Non-Color" if noncolor else "sRGB"
    img.pixels.foreach_set(np.clip(rgb, 0, 1).astype(np.float32).ravel())
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, name + (".jpg" if fmt == "JPEG" else ".png"))
    img.file_format = fmt
    img.save(filepath=p, quality=quality)
    bpy.data.images.remove(img)
    out = bpy.data.images.load(p)
    out.name = name
    if noncolor:
        out.colorspace_settings.name = "Non-Color"
    return out


def value_noise(size, cells, rng, octaves=4):
    """Tileable fractal value noise, 0..1."""
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > size:
            break
        g = rng.random((c, c)).astype(np.float32)
        t = np.arange(size) * c / size
        i = t.astype(int)
        f = t - i
        f = f * f * (3 - 2 * f)
        j = (i + 1) % c
        a = g[i][:, i] * (1 - f)[None, :] + g[i][:, j] * f[None, :]
        b = g[j][:, i] * (1 - f)[None, :] + g[j][:, j] * f[None, :]
        out += amp * (a * (1 - f)[:, None] + b * f[:, None])
        tot += amp
        amp *= 0.5
    return out / tot


def normal_from_height(hm, strength):
    dx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) * strength
    dy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) * strength
    n = np.stack([-dx, -dy, np.ones_like(hm)], axis=2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


# ------------------------------------------------------------------ materials
def pbr(name, base=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, img=None, nrm=None, nrm_strength=1.0,
        orm=None, alpha=False, double=False, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha == "blend":
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "BLENDED"
        elif alpha:
            mt = nt.nodes.new("ShaderNodeMath")
            mt.operation = "GREATER_THAN"
            mt.inputs[1].default_value = 0.42
            nt.links.new(t.outputs["Alpha"], mt.inputs[0])
            nt.links.new(mt.outputs[0], b.inputs["Alpha"])
    if nrm:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = nrm
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nrm_strength
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if orm:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = orm
        s = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs["Color"], s.inputs["Color"])
        nt.links.new(s.outputs["Green"], b.inputs["Roughness"])
        nt.links.new(s.outputs["Blue"], b.inputs["Metallic"])
    m.use_backface_culling = not double
    return m


def set_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0


# ------------------------------------------------------------------ preview
def studio(sky=(0.55, 0.57, 0.6), strength=0.55):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength
    sc.world = w
    for loc, en, size in (((2.0, -3.0, 3.0), 160, 1.5), ((-3.0, -2.0, 2.0), 60, 2.0), ((0.5, 3.0, 3.0), 90, 1.5)):
        l = bpy.data.lights.new("prev_l", "AREA")
        l.energy = en
        l.size = size
        o = bpy.data.objects.new("prev_l", l)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)


def shot(path, target, cam_from, lens=60, res=(600, 900)):
    sc = bpy.context.scene
    co = sc.camera
    if co is None:
        co = bpy.data.objects.new("prev_cam", bpy.data.cameras.new("prev_cam"))
        sc.collection.objects.link(co)
        sc.camera = co
    co.data.lens = lens
    co.data.clip_start = 0.01
    co.location = cam_from
    co.rotation_euler = (Vector(target) - Vector(cam_from)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
