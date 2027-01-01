"""Old photo for Nuray's room (C4 16.4): young Nuray between two patients, all three from the game's own character models.

blender -b --python tools/3d/render_foto.py -- <out.png>
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
CH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Oyun_Projesi", "assets", "characters")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def person(fn, x, y, yaw, smile):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CH, fn + ".glb"))
    new = [o for o in bpy.data.objects if o not in old]
    arm = next(o for o in new if o.type == "ARMATURE")
    for a in bpy.data.actions:
        if a.name.startswith("idle") and arm.animation_data:
            arm.animation_data.action = a
    root = bpy.data.objects.new("kok", None)
    sc.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location, root.rotation_euler = (x, y, 0), (0, 0, math.radians(yaw))
    for o in new:                                                             # the patient models sleep by default; "uyan" opens the eyes
        if o.type == "MESH" and o.data.shape_keys and "uyan" in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks["uyan"].value = 1.0
    for o in new:                                                             # raise the mouth corners (rest pose, head-local)
        if o.type != "MESH" or not smile:
            continue
        g = o.vertex_groups.get("head")
        hb = arm.data.bones.get("head")
        if g is None or hb is None:
            continue
        M = arm.matrix_world.inverted() @ o.matrix_world
        c = hb.head_local
        for v in o.data.vertices:
            p = M @ v.co
            d = p - c
            for s in (-1, 1):
                q = (Vector((d.x - s * 0.026, d.z + 0.022 - 0.0, 0))).length
                if d.y < -0.06 and q < 0.030:
                    k = math.exp(-(q / 0.013) ** 2)
                    p2 = p + Vector((s * 0.0035, 0.0015, 0.0055)) * k
                    v.co = M.inverted() @ p2
    return arm


sc.frame_set(8)
n = person("nuray", 0.0, 0.0, 0, True)
person("hasta_k", -0.47, 0.10, 14, False)
person("hasta_e", 0.50, 0.12, -14, False)
bpy.context.view_layer.update()
hb = n.matrix_world @ n.pose.bones["head"].head


def mat(c):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m


bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.1, 1.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat((0.55, 0.58, 0.48)))
bpy.ops.mesh.primitive_cube_add(size=1, location=(1.02, 1.05, 1.75), scale=(0.55, 0.05, 0.8))
bpy.context.object.data.materials.append(mat((0.85, 0.90, 0.92)))
for loc, e, sz in (((-1.4, -2.2, 2.6), 90, 1.4), ((1.8, -1.6, 2.2), 45, 1.6)):
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.size, l.color = e, sz, (1.0, 0.93, 0.82)
    o = bpy.data.objects.new("l", l)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.48, 0.44, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
cam = bpy.data.cameras.new("c")
cam.lens = 52
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
co.location = (0.02, hb.y - 2.1, hb.z + 0.02)
co.rotation_euler = (Vector((0.02, 0.1, hb.z - 0.13)) - co.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = co
sc.render.engine = "CYCLES"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 760
sc.view_settings.view_transform = "Standard"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(OUT)
a = np.array(im.pixels[:], np.float32).reshape(760, 1080, 4)
g = a[..., :3] @ np.array([0.30, 0.59, 0.11], np.float32)
c = a[..., :3] * 0.62 + g[..., None] * np.array([0.42, 0.38, 0.31], np.float32)     # faded colour print
c = 0.09 + c * 0.86 + np.random.default_rng(3).normal(0, 0.012, g.shape)[..., None]
y, x = np.mgrid[-1:1:760j, -1:1:1080j]
c *= (1 - 0.16 * (x * x + y * y))[..., None]
a[..., :3] = np.clip(c, 0, 1)
im.pixels = a.ravel()
im.filepath_raw = OUT
im.file_format = "PNG"
im.save()
print("EXPORTED", OUT)