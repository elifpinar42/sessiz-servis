"""Adds the morph target "uyan" (eyes open) to a sleeping patient GLB.

python add_wake_morph.py <closed.glb> <open.glb> <out.glb>

Both inputs come from build_character.py with the same arguments; <open> is built with SS_AWAKE=1, which leaves out the
blink targets. Topology is identical, so the morph is the vertex difference of skin and lashes around the eyes.
"""
import json
import struct
import sys

import numpy as np

MESHES = ("base", "eyelashes01")
EPS = 1e-5


def load(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def vec3(j, b, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and a["type"] == "VEC3" and "byteStride" not in v
    return np.frombuffer(bytes(b), "<f4", a["count"] * 3, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)


def put(j, b, arr):
    while len(b) % 4:
        b.append(0)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": arr.nbytes})
    b.extend(arr.astype("<f4").tobytes())
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(arr), "type": "VEC3",
                           "min": arr.min(0).tolist(), "max": arr.max(0).tolist()})
    return len(j["accessors"]) - 1


jc, bc = load(sys.argv[1])
jo, bo = load(sys.argv[2])
for name in MESHES:
    mc, mo = (next(m for m in j["meshes"] if m["name"] == name) for j in (jc, jo))
    for pc, po in zip(mc["primitives"], mo["primitives"], strict=True):
        assert not pc.get("targets"), "already has a morph target"
        ac, ao = pc["attributes"], po["attributes"]
        P, Q = vec3(jc, bc, ac["POSITION"]), vec3(jo, bo, ao["POSITION"])
        assert P.shape == Q.shape, (name, P.shape, Q.shape)
        d = Q - P
        move = np.linalg.norm(d, axis=1) > EPS
        dn = np.where(move[:, None], vec3(jo, bo, ao["NORMAL"]) - vec3(jc, bc, ac["NORMAL"]), 0)
        d = np.where(move[:, None], d, 0)
        y = P[move, 1]
        print(name, "verts", len(P), "moved", int(move.sum()), "max mm", round(float(np.abs(d).max() * 1000), 1),
              "height", round(float(y.min()), 3), round(float(y.max()), 3))
        assert move.any() and np.abs(d).max() < 0.03 and y.min() > P[:, 1].max() - 0.35, "difference is not limited to the eyes"
        pc["targets"] = [{"POSITION": put(jc, bc, d), "NORMAL": put(jc, bc, dn)}]
    mc["weights"] = [0.0]
    mc.setdefault("extras", {})["targetNames"] = ["uyan"]
while len(bc) % 4:
    bc.append(0)
jc["buffers"][0]["byteLength"] = len(bc)
js = json.dumps(jc, separators=(",", ":"), ensure_ascii=False).encode()
js += b" " * (-len(js) % 4)
with open(sys.argv[3], "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(bc)))
    f.write(struct.pack("<I4s", len(js), b"JSON") + js)
    f.write(struct.pack("<I4s", len(bc), b"BIN\0") + bytes(bc))
print("wrote", sys.argv[3])
