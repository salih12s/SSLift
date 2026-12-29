"""The finished model, kept on disk so the checks do not have to rebuild it every time. Rebuilt when one of its files changes.
parca.py            also writes model.bin for the viewer and data/mass.json"""
import hashlib
import json
import pickle
import sys
from pathlib import Path

import numba
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FILES = ("spec.py", "cizim.py", "model.py", "civata.py", "cihaz.py", "yol.py", "baglanti.py", "kablo.py", "yumusat.py")


def wiring():
    """Only what is drawn or written on a cable counts, not the remarks."""
    import baglanti as b
    return repr([[c["ad"], c["tür"], c["çap"], c["damar"], c["ana"], [b.PIN[k]["ad"] for q in c["damar"] for k in q[1:3]]] for c in b.CABLES] + b.BRIDGE).encode()


def stage(name, files, make):
    key = hashlib.sha1(b"".join((HERE / f).read_bytes() if f != "baglanti.py" else wiring() for f in files)).hexdigest()
    f = HERE / f"is/{name}.pickle"
    if f.exists():
        k, data = pickle.loads(f.read_bytes())
        if k == key:
            return data
    data = make()
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(pickle.dumps((key, data)))
    return data


def body():
    import cizim
    import model  # noqa: F401, building it fills the lists
    return {"parts": [dict(p) for p in cizim.parts], "faces": list(cizim.faces), "ports": dict(cizim.ports)}


def wired():
    """The body with its bolts first, then the cables find their way through it."""
    import cizim
    data = stage("govde", FILES[:5], body)
    cizim.parts[:], cizim.faces[:] = data["parts"], data["faces"]
    cizim.ports.clear()
    cizim.ports.update(data["ports"])
    import kablo
    kablo.build()
    return {"parts": cizim.parts, "faces": cizim.faces, "ports": cizim.ports}


def everything():
    return stage("model", FILES, wired)


def load():
    return everything()["parts"]


def mass(parts):
    own = [p for p in parts if p["g"] != "pallet"]

    def lump(sel):
        kg = sum(p["kg"] for p in sel)
        c = [sum(p["kg"] * getattr(p["s"].Center(), k) for p in sel) / kg for k in "xyz"]
        return {"m": kg, "x": c[0], "y": c[1], "z": c[2]}
    by = {}
    for p in own:
        by[p["n"]] = by.get(p["n"], 0) + p["kg"]
    up = ("Lift", "LevF", "LevR", "Rod")
    return {"robot": lump(own), "up": lump([p for p in own if p["g"] in up]), "body": lump([p for p in own if p["g"] not in (*up, "Pair")]),
            "parts": {k: round(v, 2) for k, v in sorted(by.items(), key=lambda t: -t[1])}}


def write():
    import etiket
    data = everything()
    q = mass(data["parts"])
    (HERE / "data/mass.json").write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
    uv, _ = etiket.pack()
    try:
        from montaj import step
    except ImportError:
        step = lambda p: 0
    from urunler import product
    head, blobs, count = [], [], 0
    for p in data["parts"]:
        b = p["s"].BoundingBox()
        small = b.DiagonalLength < 32 and "c" not in p  # screws and pins need fewer facets
        tol, ang = (0.3, 0.5) if small else (p["tol"], p["ang"])
        v, t = p["s"].tessellate(tol, ang)
        v = np.array([a.toTuple() for a in v])
        extra = np.array([a.toTuple() for a in p["w"].tessellate(tol, ang)[0]]) if "w" in p else None
        if extra is not None and len(extra) != len(v):
            raise SystemExit("two shapes of one cable differ in their points: " + p["n"])
        blob, nv, ni = pack_mesh(v, np.array(t), extra)
        head.append(dress({"n": p["n"], "m": p["m"], "g": p["g"], "v": nv, "i": ni, **({"w": 1} if extra is not None else {})}, p, step, product))
        blobs.append(blob)
        count += ni // 3
    for f in data["faces"]:
        a, b, c, d = uv[f["key"]]
        q_ = np.array(f["q"])
        way = np.cross(q_[1] - q_[0], q_[3] - q_[0])
        way = np.repeat([way / np.linalg.norm(way) * 127], 4, 0).round().astype(np.int8)
        head.append(dress({"n": f["n"], "m": "etiket", "g": f["g"], "v": 4, "i": 6, "t": [round(k, 5) for k in (a, b, c, b, c, d, a, d)]}, f, step, product))
        blobs.append(b"".join((np.round(q_ / UNIT).astype("<i2").tobytes(), pad(way.tobytes()), pad(np.array([0, 1, 2, 0, 2, 3], "<u2").tobytes()))))
    text = json.dumps(head, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    (HERE / "model.bin").write_bytes(len(text).to_bytes(4, "little") + text + b"".join(blobs))
    print(len(head), "parts", count, "triangles", round((HERE / "model.bin").stat().st_size / 1e6, 1), "MB", {k: {a: round(b, 1) for a, b in q[k].items()} for k in ("robot", "up", "body")})


UNIT = 0.05  # mm per step in the file
pad = lambda b: b + b"\0" * (-len(b) % 4)


@numba.njit(cache=True)
def smooth(first, order, start, n):
    """Normal of every corner: faces that meet at its point and turn away by less than 35 degrees are blended."""
    out = np.zeros_like(n)
    for c in range(len(first)):
        g = first[c]
        for k in range(start[g], start[g + 1]):
            o = order[k]
            if n[c, 0] * n[o, 0] + n[c, 1] * n[o, 1] + n[c, 2] * n[o, 2] > 0.82:
                out[c] += n[o]
        out[c] /= max(1e-9, np.sqrt((out[c] ** 2).sum()))
    return out


def pack_mesh(v, t, extra):
    """Positions, second positions, normals and indices of one part, points shared where their normals agree."""
    if np.abs(v).max() > 32000 * UNIT:
        raise SystemExit("part outside the range of the file")
    p = np.round(v / UNIT).astype(np.int64)
    corner = t.reshape(-1)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    size = np.linalg.norm(n, axis=1)
    keep = size > 1e-6
    t, n = t[keep], n[keep] / size[keep, None]
    corner = t.reshape(-1)
    n = np.repeat(n, 3, 0)
    key = (p[corner, 0] + 40000) * (1 << 34) + (p[corner, 1] + 40000) * (1 << 17) + p[corner, 2] + 40000
    _, first = np.unique(key, return_inverse=True)
    order = np.argsort(first, kind="stable")
    start = np.concatenate(([0], np.cumsum(np.bincount(first))))
    m = np.round(smooth(first, order, start, n) * 127).astype(np.int64)
    # a flexible cable keeps its points apart, both shapes must stay in step
    one = np.column_stack((first if extra is None else corner, m))
    _, pick, idx = np.unique(one, axis=0, return_index=True, return_inverse=True)
    out = [p[corner[pick]].astype("<i2").tobytes()]
    if extra is not None:
        out.append(np.round(extra[corner[pick]] / UNIT).astype("<i2").tobytes())
    out = [pad(b"".join(out)), pad(m[pick].astype(np.int8).tobytes()), pad(idx.reshape(-1).astype("<u2" if len(pick) < 65536 else "<u4").tobytes())]
    return b"".join(out), len(pick), len(corner)


def dress(one, p, step, product):
    u = product(p)
    if u:
        one["u"] = u
    if p.get("u") and p["u"] != u:
        one["un"] = p["u"]
    if p.get("e"):
        one["e"] = 1
    if p.get("c"):
        one["c"] = p["c"]
    if p.get("h"):
        one["h"] = p["h"]
    k = step(p)
    if k:
        one["k"] = k
    return one


if __name__ == "__main__":
    write()
