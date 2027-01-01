"""Kitchen apron for the cook (Hatice Abla, C2 8.2) as an extra skinned mesh in the finished GLB. The story gives only her job, no look: production choice.
Run after add_face_morphs.py. Needs numpy.   python tools/3d/add_apron.py Oyun_Projesi/assets/characters/hatice.glb
"""
import json, struct, sys
import numpy as np

fn = sys.argv[1]
raw = open(fn, "rb").read()
n = struct.unpack("<I", raw[12:16])[0]
j = json.loads(raw[20:20 + n])
b = bytearray(raw[28 + n:])
assert not any(x.get("name") == "Onluk" for x in j["nodes"]), "apron is already there"
CT = {5121: "<u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def read(i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    t = np.dtype(CT[a["componentType"]])
    st = v.get("byteStride") or t.itemsize * w
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    q = np.frombuffer(bytes(b[o:o + st * (a["count"] - 1) + t.itemsize * w]), np.uint8)
    idx = (np.arange(a["count"])[:, None] * st + np.arange(t.itemsize * w)[None]).ravel()
    return np.frombuffer(q[idx].tobytes(), t).reshape(-1, w)


def put(arr, ct, kind, mm=False):
    while len(b) % 4:
        b.append(0)
    a = arr.astype(CT[ct])
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": a.nbytes})
    b.extend(a.tobytes())
    d = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ct, "count": a.size if kind == "SCALAR" else len(a), "type": kind}
    if mm:
        d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
    j["accessors"].append(d)
    return len(j["accessors"]) - 1


node = lambda nm: next(x for x in j["nodes"] if x.get("name", "").endswith(nm))
NJ = len(j["skins"][node("_Forma")["skin"]]["joints"])
P, W = [], []
for nm in ("_Forma", "_Pantolon"):
    p = j["meshes"][node(nm)["mesh"]]["primitives"][0]
    P.append(read(p["attributes"]["POSITION"]))
    jo, we = read(p["attributes"]["JOINTS_0"]).astype(int), read(p["attributes"]["WEIGHTS_0"]).astype(np.float64)
    m = np.zeros((len(jo), NJ))
    for k in range(4):
        np.add.at(m, (np.arange(len(jo)), jo[:, k]), we[:, k])
    W.append(m / m.sum(1, keepdims=True))
P, W = np.concatenate(P), np.concatenate(W)
body = np.abs(P[:, 0]) < 0.20


def front(x, y):
    for r in (0.012, 0.022, 0.04):
        k = body & (np.abs(P[:, 0] - x) < r) & (np.abs(P[:, 1] - y) < r)
        if k.any():
            return P[k, 2].max()
    return 0.0


V, F, off = [], [], 0


def patch(ys, half, x0=lambda y: 0.0, nx=18, gap=0.008, hang=None):
    """Grid that lies on the front of the body."""
    global off
    G = np.zeros((len(ys), nx + 1, 3))
    for a, y in enumerate(ys):
        for c in range(nx + 1):
            x = x0(y) + half(y) * (2 * c / nx - 1)
            G[a, c] = x, y, front(x, max(y, hang or -9)) + gap
    if hang:                                                 # below the hem of the tunic the cloth hangs, slightly flared, with soft folds
        for a, y in enumerate(ys):
            if y < hang:
                for c in range(nx + 1):
                    G[a, c, 2] = max(G[a, c, 2], front(G[a, c, 0], y) + gap) + (hang - y) * 0.05 + 0.006 * np.sin(c * 1.3) * (hang - y) / 0.25
    for _ in range(3):
        G[1:-1, 1:-1, 2] = (G[1:-1, 1:-1, 2] * 2 + G[:-2, 1:-1, 2] + G[2:, 1:-1, 2] + G[1:-1, :-2, 2] + G[1:-1, 2:, 2]) / 6
    V.append(G.reshape(-1, 3))
    for a in range(len(ys) - 1):
        for c in range(nx):
            q = off + a * (nx + 1) + c
            F.extend([(q, q + 1, q + nx + 2), (q, q + nx + 2, q + nx + 1)])
    off += G.shape[0] * G.shape[1]


patch(np.linspace(0.50, 1.015, 30), lambda y: 0.165 if y > 0.7 else 0.165 + (0.7 - y) * 0.06, hang=0.75)
patch(np.linspace(1.005, 1.235, 14), lambda y: 0.115 - 0.02 * (y - 1.005) / 0.23, gap=0.0085)
for s in (-1, 1):
    patch(np.linspace(1.225, 1.335, 9), lambda y: 0.011, lambda y, s=s: s * (0.083 - 0.012 * (y - 1.225) / 0.11), nx=3, gap=0.0075)
ring = []                                                     # waist tie
for a in np.linspace(0, 2 * np.pi, 49):
    d = np.array((np.sin(a), np.cos(a)))
    for y in (0.995, 1.022):
        k = body & (np.abs(P[:, 1] - y) < 0.02)
        ring.append((*(d * 0), y))
        c = P[k][:, [0, 2]].mean(0)
        ang = (P[k][:, [0, 2]] - c)
        ray = ang @ d
        lat = np.abs(ang @ np.array((d[1], -d[0])))
        e = c + d * (ray[lat < 0.02].max() + 0.011)
        ring[-1] = (e[0], y, e[1])
V.append(np.array(ring))
for k in range(48):
    q = off + k * 2
    F.extend([(q, q + 2, q + 3), (q, q + 3, q + 1)])
V, F = np.concatenate(V), np.array(F)
N = np.zeros_like(V)
fnm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
out = fnm[:, 2] * 1.0
F[out < 0] = F[out < 0][:, [0, 2, 1]]
back = V[F].mean(1)[:, 2] < 0.0
fnm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
F[back & (fnm[:, 2] > 0)] = F[back & (fnm[:, 2] > 0)][:, [0, 2, 1]]
fnm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
for k in range(3):
    np.add.at(N, F[:, k], fnm)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
M = np.zeros((len(V), NJ))
for i, v in enumerate(V):                                     # skin weights: wide average, so that the skirt does not split between the legs
    r = 0.11 if v[1] < 0.80 else 0.03
    d2 = ((P - v) ** 2).sum(1)
    k = np.nonzero(d2 < (d2.min() ** 0.5 + 2.2 * r) ** 2)[0]
    M[i] = (np.exp(-d2[k] / r ** 2 + d2.min() / r ** 2)[:, None] * W[k]).sum(0)
top = np.argsort(-M, 1)[:, :4]
w4 = np.take_along_axis(M, top, 1)
w4 /= w4.sum(1, keepdims=True)
j["materials"].append({"name": "onluk", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.085, 0.125, 0.150, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.92}})
j["meshes"].append({"name": "Onluk", "primitives": [{"attributes": {"POSITION": put(V, 5126, "VEC3", True), "NORMAL": put(N, 5126, "VEC3"), "JOINTS_0": put(top, 5121, "VEC4"), "WEIGHTS_0": put(w4, 5126, "VEC4")},
                                                     "indices": put(F.ravel(), 5125, "SCALAR"), "material": len(j["materials"]) - 1}]})
j["nodes"].append({"name": "Onluk", "mesh": len(j["meshes"]) - 1, "skin": node("_Forma")["skin"]})
fi = j["nodes"].index(node("_Forma"))
par = next((x for x in j["nodes"] if fi in x.get("children", [])), None)
(par["children"] if par else j["scenes"][j.get("scene", 0)]["nodes"]).append(len(j["nodes"]) - 1)
while len(b) % 4:
    b.append(0)
j["buffers"][0]["byteLength"] = len(b)
js = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
open(fn, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(b)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(b), 0x004E4942) + bytes(b))
print("apron:", len(V), "vertices,", len(F), "triangles")