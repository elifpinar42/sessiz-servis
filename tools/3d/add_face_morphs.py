"""Adds the morph targets "kirp" (blink), "gulumse" (smile), "kaygi" (worry), "agiz" (open mouth) and "yuvar" (round lips) to finished character GLBs.
With the mouth shapes the file also gets a dark mouth cavity (the same skin faces, own material) and the upper teeth of the CC0 MakeHuman teeth_base.
Targets a file already has are kept; the K2 patients, who sleep with closed eyes, only get the two mouth shapes.

blender -b --python tools/3d/add_face_morphs.py -- <mh_assets_dir> <in_dir> <out_dir> <name,name,...>

The rig has no face bones. Every character uses the MakeHuman base head, so the head section of build_character.py is run once per
expression with the CC0 face units of MPFB added; the vertex differences go into the GLB, matched by UV. Nothing else in the file changes.
"""
import json, os, struct, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = {"kirp": {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0},
         "gulumse": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.55, "cheekSquintLeft": 0.35, "cheekSquintRight": 0.35},
         "kaygi": {"browInnerUp": 0.75, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
         "agiz": {"jawOpen": 0.25, "mouthLowerDownLeft": 0.15, "mouthLowerDownRight": 0.15, "mouthUpperUpLeft": 0.14, "mouthUpperUpRight": 0.14},
         "yuvar": {"jawOpen": 0.10, "mouthFunnel": 0.45, "mouthPucker": 0.45}}
MOUTH = ("agiz", "yuvar")
a = sys.argv[sys.argv.index("--") + 1:]
MHD, IN, OUTD, NAMES = a[0], a[1], a[2], a[3].split(",")
SRC = open(os.path.join(HERE, "build_character.py"), encoding="utf-8").read().split('\nshoes = add(SPEC["shoes"])')[0]


def mouth_inside(g):
    """-> body vertices of the mouth cavity; (positions, normals, triangles) of the 16 upper teeth."""
    b = g["body"]
    co = np.array([(b.matrix_world @ v.co)[:] for v in b.data.vertices])
    gi = b.vertex_groups["lips"].index
    lips = {v.index for v in b.data.vertices if any(w.group == gi and w.weight > 0.3 for w in v.groups)}
    L = co[sorted(lips)]
    adj = {}
    for e in b.data.edges:
        adj.setdefault(e.vertices[0], []).append(e.vertices[1])
        adj.setdefault(e.vertices[1], []).append(e.vertices[0])
    c = L.mean(0)
    start = [i for i in range(13380) if i not in lips and abs(co[i, 0]) < 0.012 and -0.025 < co[i, 2] - c[2] < 0.042 and L[:, 1].max() < co[i, 1] < c[1] + 0.06]
    inside, todo = set(start), list(start)
    while todo:
        for k in adj[todo.pop()]:
            if k not in inside and k not in lips:
                inside.add(k)
                todo.append(k)
    d = co[sorted(inside)]
    assert 30 < len(inside) < 900 and np.abs(d[:, 0]).max() < 0.045, ("mouth cavity not closed", len(inside))
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    t = g["add"](os.path.join(LocationService.get_user_data("teeth"), "teeth_base", "teeth_base.mhclo"), "Teeth")
    me = t.data
    tc = np.array([(t.matrix_world @ v.co)[:] for v in me.vertices])
    tn = np.array([v.normal[:] for v in me.vertices])
    lab = np.arange(len(tc))
    ev = np.array([e.vertices[:] for e in me.edges])
    while True:
        m = np.minimum(lab[ev[:, 0]], lab[ev[:, 1]])
        old = lab.copy()
        np.minimum.at(lab, ev[:, 0], m)
        np.minimum.at(lab, ev[:, 1], m)
        if (lab == old).all():
            break
    teeth = [k for k in np.unique(lab) if (lab == k).sum() < 200]
    assert len(teeth) == 32
    up = sorted(teeth, key=lambda k: tc[lab == k][:, 2].mean() - 0.25 * tc[lab == k][:, 1].mean())[16:]
    keep = np.isin(lab, up)
    new = np.cumsum(keep) - 1
    me.calc_loop_triangles()
    tri = np.array([[new[i] for i in q.vertices] for q in me.loop_triangles if keep[q.vertices[0]]])
    return inside, (tc[keep], tn[keep], tri)


def heads(name, units):
    """{'': base, expression: ...} -> mesh -> (loop uv, loop position, loop normal)"""
    out = {}
    for ex in [""] + units:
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
            r[key] = (uv, co[vi], no[vi], vi)
        out[ex] = r
        if ex == "" and set(units) & set(MOUTH):
            r["ic"], r["dis"] = mouth_inside(g)
    return out


def put(j, b, arr):
    while len(b) % 4:
        b.append(0)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": arr.nbytes})
    b.extend(arr.astype("<f4").tobytes())
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(arr), "type": "VEC3", "min": arr.min(0).tolist(), "max": arr.max(0).tolist()})
    return len(j["accessors"]) - 1


def raw(j, b, arr, ctype, kind):
    while len(b) % 4:
        b.append(0)
    a_ = arr.astype({5121: "<u1", 5125: "<u4", 5126: "<f4"}[ctype])
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": a_.nbytes})
    b.extend(a_.tobytes())
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": a_.size if kind == "SCALAR" else len(a_), "type": kind})
    return len(j["accessors"]) - 1


def mat(j, name, col, rough):
    j["materials"].append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [*col, 1.0], "metallicFactor": 0.0, "roughnessFactor": rough}})
    return len(j["materials"]) - 1


def inside_mouth(j, b, body, H, maps, off):
    """Cavity faces get their own dark material; upper teeth become a mesh that follows the head bone."""
    ic, (tc, tn, tri) = H[""]["ic"], H[""]["dis"]
    vi = H[""]["base"][3]
    dark = mat(j, "agiz_ici", (0.060, 0.014, 0.013), 0.75)
    n = 0
    for p, idx in list(maps):
        a_ = j["accessors"][p["indices"]]
        v = j["bufferViews"][a_["bufferView"]]
        t = np.frombuffer(bytes(b), {5123: "<u2", 5125: "<u4"}[a_["componentType"]], a_["count"], v.get("byteOffset", 0) + a_.get("byteOffset", 0)).reshape(-1, 3)
        is_in = np.array([i >= 0 and vi[i] in ic for i in idx])[t].any(1)
        if not is_in.any():
            continue
        n += int(is_in.sum())
        q = dict(p, indices=raw(j, b, t[is_in].ravel(), 5125, "SCALAR"), material=dark)
        p["indices"] = raw(j, b, t[~is_in].ravel(), 5125, "SCALAR")
        body["primitives"].append(q)
    yup = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
    bn = next(k for k, x in enumerate(j["nodes"]) if "mesh" in x and j["meshes"][x["mesh"]] is body)
    sk = j["nodes"][bn]["skin"]
    head = [j["nodes"][k]["name"] for k in j["skins"][sk]["joints"]].index("head")
    jo, we = np.zeros((len(tc), 4)), np.zeros((len(tc), 4))
    jo[:, 0], we[:, 0] = head, 1
    j["meshes"].append({"name": "Disler", "primitives": [{"attributes": {"POSITION": put(j, b, (yup(tc) + off).astype(np.float32)), "NORMAL": put(j, b, yup(tn).astype(np.float32)),
                       "JOINTS_0": raw(j, b, jo, 5121, "VEC4"), "WEIGHTS_0": raw(j, b, we, 5126, "VEC4")}, "indices": raw(j, b, tri.ravel(), 5125, "SCALAR"), "material": mat(j, "dis", (0.72, 0.68, 0.58), 0.35)}]})
    j["nodes"].append({"name": "Disler", "mesh": len(j["meshes"]) - 1, "skin": sk})
    par = next((x for x in j["nodes"] if bn in x.get("children", [])), None)
    (par["children"] if par else j["scenes"][j.get("scene", 0)]["nodes"]).append(len(j["nodes"]) - 1)
    print("mouth cavity: %d triangles, teeth: %d" % (n, len(tri)))


def read(j, b, i, n):
    c = j["accessors"][i]
    v = j["bufferViews"][c["bufferView"]]
    assert c["componentType"] == 5126 and "byteStride" not in v
    return np.frombuffer(bytes(b), "<f4", c["count"] * n, v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, n)


for name in NAMES:
    b = open(os.path.join(IN, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, b = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    have = next(m for m in j["meshes"] if m["name"] == "base").get("extras", {}).get("targetNames", [])
    new = [u for u in (MOUTH if name.startswith("hasta_") else UNITS) if u not in have]
    H = heads(name, new)
    body, body_off = None, None
    field, maps = {}, []
    key = lambda u: (round(float(u[0]) * 8192), round(float(u[1]) * 8192))
    for m in j["meshes"]:
        part = next((k for k in ("eyelashes", "eyebrow") if m["name"].startswith(k)), "base" if m["name"] == "base" else None)
        if not part:
            continue
        uv0, p0, _, _ = H[""][part]
        look = {}
        for i, u in enumerate(uv0):
            look.setdefault(key(u), []).append(i)
        for p in m["primitives"]:
            at = p["attributes"]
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
            if part == "base":
                maps.append((p, idx))
                body_off = off
            for ex in new:
                _, p1, n1, _ = H[ex][part]
                d = (p1 - p0)[idx]
                dn = (n1 - H[""][part][2])[idx]
                mv = ok & (np.linalg.norm(d, axis=1) > 2e-5) & (err < 0.012)
                d, dn = (np.where(mv[:, None], np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1), 0).astype(np.float32) for q in (d, dn))
                print("%-10s %-10s %-8s verts %5d matched %5d moved %4d max %.1f mm | rest error of moved %.2f mm" % (
                    name, part, ex, len(P), ok.sum(), mv.sum(), np.abs(d).max() * 1000, 1000 * (err[mv].max() if mv.any() else 0)))
                assert np.abs(d).max() < 0.03 and (not mv.any() or P[mv, 1].min() > P[:, 1].max() - 0.35), "movement outside the face"
                T.append({"POSITION": put(j, b, d), "NORMAL": put(j, b, dn)})
                if part == "base" and ex in MOUTH and mv.any():
                    field.setdefault(ex, []).append((P[mv], d[mv]))
            p["targets"] = p.get("targets", []) + T
        m["weights"] = [0.0] * len(m["primitives"][0]["targets"])
        m.setdefault("extras", {})["targetNames"] = m.get("extras", {}).get("targetNames", []) + new
        body = m if part == "base" else body
    for m in j["meshes"]:                                  # beard, moustache and collars that touch the jaw follow the skin under them
        if m["name"].startswith(("eyelashes", "eyebrow", "high-poly")) or m["name"] == "base" or "targetNames" in m.get("extras", {}):
            continue
        D = []
        for p in m["primitives"]:
            P = read(j, b, p["attributes"]["POSITION"], 3)
            for ex in new:
                d = np.zeros((len(P), 3), np.float32)
                if ex in field:
                    S, V = (np.concatenate(q) for q in zip(*field[ex]))
                    near = np.nonzero(((P > S.min(0) - 0.012) & (P < S.max(0) + 0.012)).all(1))[0]
                    for i in near:
                        r = np.linalg.norm(S - P[i], axis=1)
                        w = np.exp(-(r / 0.005) ** 2)
                        if r.min() < 0.014:
                            d[i] = (w[:, None] * V).sum(0) / max(w.sum(), 1e-9) * min(1.0, (0.014 - r.min()) / 0.005)
                D.append(d)
        if not D or max(np.abs(d).max() for d in D) < 0.0008:
            continue
        for k, p in enumerate(m["primitives"]):
            p["targets"] = [{"POSITION": put(j, b, d)} for d in D[k * len(new):(k + 1) * len(new)]]
        m["weights"] = [0.0] * len(new)
        m.setdefault("extras", {})["targetNames"] = list(new)
        print("%-10s follows the jaw: %s, max %.1f mm" % (name, m["name"], max(np.abs(d).max() for d in D) * 1000))
    if "ic" in H[""]:
        inside_mouth(j, b, body, H, maps, body_off)
    while len(b) % 4:
        b.append(0)
    j["buffers"][0]["byteLength"] = len(b)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    with open(os.path.join(OUTD, name + ".glb"), "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + bytes(b))
    print("WROTE", name)