"""View behind every ward window: a tree on the left, the water tower far on the right (C1 0.1: the same view in 214, 212 and the final room).
Original scene, no outside asset.   blender -b --python tools/3d/render_manzara.py -- <out.jpg>
"""
import bpy, math, sys
import numpy as np
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
r = np.random.default_rng(900)


def mat(name, c, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def mesh(name, vs, fs, m, idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    for x in (m if isinstance(m, list) else [m]):
        me.materials.append(x)
    if idx is not None:
        me.polygons.foreach_set("material_index", idx)
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    return o


def tube(pts, rad, m, seg=10):
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q, a in zip(sp.points, pts, rad):
        p.co = (*q, 1)
        p.radius = a
    cu.materials.append(m)
    o = bpy.data.objects.new("t", cu)
    S.collection.objects.link(o)


bark = mat("bark", (0.090, 0.070, 0.055))
leaf = [mat("l%d" % k, c, 0.7) for k, c in enumerate([(0.075, 0.115, 0.040), (0.105, 0.140, 0.045), (0.160, 0.145, 0.045), (0.055, 0.090, 0.038)])]
# tree, 16 m from the glass
T = Vector((-3.6, 16, -5.5))
tube([T, T + Vector((0.1, 0, 2.2)), T + Vector((0.0, 0, 4.2)), T + Vector((0.2, 0, 6.2)), T + Vector((0.1, 0, 7.8))], [0.30, 0.24, 0.19, 0.11, 0.04], bark)
V, F, I = [], [], []
for k in range(26):
    a, h = r.uniform(0, 6.28), r.uniform(3.2, 6.8)
    L = r.uniform(1.3, 2.7) * (1 - (h - 3.2) * 0.09)
    b0 = T + Vector((0.05, 0, h))
    b1 = b0 + Vector((math.cos(a) * L * 0.55, math.sin(a) * L * 0.55, 0.45))
    b2 = b0 + Vector((math.cos(a) * L, math.sin(a) * L, r.uniform(0.7, 1.5)))
    tube([b0, b1, b2], [0.085, 0.05, 0.012], bark)
    for c, n, sp in ((b1, 260, 0.50), (b2, 620, 0.68)):
        for p in r.normal(0, sp, (n, 3)) * (1, 1, 0.72) + np.array(c):
            u = Vector(r.normal(0, 1, 3)).normalized()
            w = u.orthogonal().normalized()
            q = r.uniform(0.05, 0.095)
            i = len(V)
            P = Vector(p)
            V += [P - u * q, P + w * q * 0.5, P + u * q, P - w * q * 0.5]
            F.append((i, i + 1, i + 2, i + 3))
            I.append(int(r.choice(4, p=[0.4, 0.3, 0.1, 0.2])))
mesh("leaves", V, F, leaf, I)
# ground and a far tree line
mesh("ground", [(-400, 5, -6), (400, 5, -6), (400, 600, -6), (-400, 600, -6)], [(0, 1, 2, 3)], mat("g", (0.13, 0.145, 0.085)))
far = mat("far", (0.115, 0.135, 0.120))
n = 500
xs = np.linspace(-130, 130, n)
for d, h0, amp, sd in ((150, 4.5, 1.6, 1), (105, 1.2, 1.3, 2)):
    g = np.random.default_rng(sd)
    hs = h0 + amp * (np.interp(xs, np.linspace(-130, 130, 40), g.uniform(-1, 1, 40)) + 0.45 * np.interp(xs, np.linspace(-130, 130, 160), g.uniform(-1, 1, 160)) + 0.25 * g.uniform(-1, 1, n))
    mesh("line", [(x, d, -6) for x in xs] + [(x, d, z) for x, z in zip(xs, hs)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], far)
# water tower, 70 m away
st = mat("steel", (0.23, 0.25, 0.27), 0.6)
W = Vector((21.5, 70, -6))
for sx in (-1, 1):
    for sy in (-1, 1):
        tube([W + Vector((sx * 2.3, sy * 2.3, 0)), W + Vector((sx * 1.7, sy * 1.7, 11.5))], [0.17, 0.15], st)
for z0, z1 in ((0.5, 4.2), (4.2, 7.9), (7.9, 11.3)):
    w0, w1 = 2.3 - 0.052 * z0, 2.3 - 0.052 * z1
    for sy in (-1, 1):
        tube([W + Vector((-w0, sy * w0, z0)), W + Vector((w1, sy * w1, z1))], [0.05, 0.05], st)
        tube([W + Vector((w0, sy * w0, z0)), W + Vector((-w1, sy * w1, z1))], [0.05, 0.05], st)
        tube([W + Vector((-w1, sy * w1, z1)), W + Vector((w1, sy * w1, z1))], [0.07, 0.07], st)
m, pr = 40, [(0.3, 10.9), (2.9, 11.5), (3.0, 11.8), (3.0, 15.4), (3.15, 15.5), (0.05, 17.0)]
V = [(W.x + math.cos(2 * math.pi * k / m) * a, W.y + math.sin(2 * math.pi * k / m) * a, W.z + z) for a, z in pr for k in range(m)]
mesh("tank", V, [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(pr) - 1) for k in range(m)], mat("tank", (0.30, 0.33, 0.35), 0.5))
# overcast sky and a weak sun
wd = bpy.data.worlds.new("w")
S.world = wd
wd.use_nodes = True
N, K = wd.node_tree.nodes, wd.node_tree.links
tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
K.new(tc.outputs["Generated"], sep.inputs[0])
K.new(sep.outputs["Z"], ramp.inputs[0])
e = ramp.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.74, 0.78, 0.80, 1)
e[1].position, e[1].color = 0.45, (0.36, 0.49, 0.64, 1)
K.new(ramp.outputs[0], N["Background"].inputs[0])
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 1.8, 0.1
sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
S.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
S.collection.objects.link(cam)
S.camera = cam
cam.location = (0, 0, 0)
cam.rotation_euler = (math.radians(91.5), 0, 0)
cam.data.lens, cam.data.clip_end = 36, 900
S.render.engine = "CYCLES"
S.cycles.samples = 40
S.cycles.use_denoising = False
S.render.resolution_x, S.render.resolution_y = 1152, 832
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format = "JPEG"
S.render.image_settings.quality = 88
S.render.filepath = out
bpy.ops.render.render(write_still=True)
print("EXPORTED", out)