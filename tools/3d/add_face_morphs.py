"""Adds the morph targets "kirp" (blink), "gulumse" (smile) and "kaygi" (worry) to finished character GLBs.

blender -b --python tools/3d/add_face_morphs.py -- <mh_assets_dir> <in_dir> <out_dir> <name,name,...>

The rig has no face bones. Every character uses the MakeHuman base head, so the head section of build_character.py is run once per
expression with the CC0 face units of MPFB added; the vertex differences go into the GLB, matched by UV. Nothing else in the file changes.
"""
import json, os, struct, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = {"kirp": {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0},
         "gulumse": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.55, "cheekSquintLeft": 0.35, "cheekSquintRight": 0.35},
         "kaygi": {"browInnerUp": 0.75, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35}}
a = sys.argv[sys.argv.index("--") + 1:]
MHD, IN, OUTD, NAMES = a[0], a[1], a[2], a[3].split(",")
SRC = open(os.path.join(HERE, "build_character.py"), encoding="utf-8").read().split('\nshoes = add(SPEC["shoes"])')[0]


def heads(name):
    """{'': base, expression: ...} -> mesh -> (loop uv, loop position, loop normal)"""
    out = {}
    for ex in [""] + list(UNITS):
        sys.argv = ["x", "--", name, MHD, os.path.join(OUTD, "_.glb")]
        g = {"__file__": os.path.join(HERE, "build_character.py"), "__name__": "head"}
        code = SRC.replace("# ================================================================== 1. body + rig",
                           'SPEC["face"] = {**SPEC["face"], **%r}' % UNITS.get(ex, {}))
        exec(compile(code, "build_character.py", "exec"), g)
        r = {}
        for key, o in (("base", g["body"]), ("eyelashes", g["lashes"]), ("eyebrow", g["brows"])):
            me = o.data
            mw = np.array(o.matrix_world)
            co = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
            no = np.array([v.normal[:] for v in me.vertices])
            vi = np.array([l.vertex_index for l in me.loops])
            uv = np.array([d.uv[:] for d in me.uv_layers[0].data])
            r[key] = (uv, co[vi], no[vi])
        out[ex] = r
    return out


def put(j, b, arr):
    while len(b) % 4:
        b.append(0)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": arr.nbytes})
    b.extend(arr.astype("<f4").tobytes())
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(arr), "type": "VEC3", "min": arr.min(0).tolist(), "max": arr.max(0).tolist()})
    return len(j["accessors"]) - 1


def read(j, b, i, n):
    c = j["accessors"][i]
    v = j["bufferViews"][c["bufferView"]]
    assert c["componentType"] == 5126 and "byteStride" not in v
    return np.frombuffer(bytes(b), "<f4", c["count"] * n, v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, n)


for name in NAMES:
    H = heads(name)
    b = open(os.path.join(IN, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, b = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    key = lambda u: (round(float(u[0]) * 8192), round(float(u[1]) * 8192))
    for m in j["meshes"]:
        part = next((k for k in ("eyelashes", "eyebrow") if m["name"].startswith(k)), "base" if m["name"] == "base" else None)
        if not part:
            continue
        uv0, p0, _ = H[""][part]
        look = {}
        for i, u in enumerate(uv0):
            look.setdefault(key(u), []).append(i)
        for p in m["primitives"]:
            at = p["attributes"]
            assert not p.get("targets"), "already has morph targets"
            P, U = read(j, b, at["POSITION"], 3), read(j, b, at["TEXCOORD_0"], 2)
            idx = np.full(len(P), -1)
            dz = []
            for i, u in enumerate(U):
                kx, ky = key((u[0], 1 - u[1]))
                c = [q for dx in (0, -1, 1) for dy in (0, -1, 1) for q in look.get((kx + dx, ky + dy), ())]
                if c:
                    idx[i] = c[0]
            ok = idx >= 0
            g = np.stack([p0[idx][:, 0], p0[idx][:, 2], -p0[idx][:, 1]], 1)          # Blender z-up -> glTF y-up
            head = ok & (P[:, 1] > P[:, 1].max() - 0.30) & (np.abs(P[:, 0]) < 0.12)
            off = np.median((P - g)[head], 0)
            err = np.linalg.norm(P - g - off, axis=1)
            T = []
            for ex in UNITS:
                _, p1, n1 = H[ex][part]
                d = (p1 - p0)[idx]
                dn = (n1 - H[""][part][2])[idx]
                mv = ok & (np.linalg.norm(d, axis=1) > 2e-5) & (err < 0.012)
                d, dn = (np.where(mv[:, None], np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1), 0).astype(np.float32) for q in (d, dn))
                print("%-10s %-10s %-8s verts %5d matched %5d moved %4d max %.1f mm | rest error of moved %.2f mm" % (
                    name, part, ex, len(P), ok.sum(), mv.sum(), np.abs(d).max() * 1000, 1000 * (err[mv].max() if mv.any() else 0)))
                assert np.abs(d).max() < 0.03 and (not mv.any() or P[mv, 1].min() > P[:, 1].max() - 0.35), "movement outside the face"
                T.append({"POSITION": put(j, b, d), "NORMAL": put(j, b, dn)})
            p["targets"] = T
        m["weights"] = [0.0] * len(UNITS)
        m.setdefault("extras", {})["targetNames"] = list(UNITS)
    while len(b) % 4:
        b.append(0)
    j["buffers"][0]["byteLength"] = len(b)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    with open(os.path.join(OUTD, name + ".glb"), "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + bytes(b))
    print("WROTE", name)