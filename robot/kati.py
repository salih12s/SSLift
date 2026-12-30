"""Solid model check of the welded lift frame, the levers and the pull bars. Linear statics, ten node tetrahedra.
kati.py parca        writes the solids once (model.py is slow to load)
kati.py ag           meshes them with Gmsh, one after the other
kati.py coz NAME     çatal, kol or cubuk: loads, solution, data/kati-NAME.json
Loads are the ones of hesap.py: 1500 kg, 50 mm to the side, bumps 1.25. Welds are modelled as grown together, calculation only."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

WORK = HERE / "is"
GMSH = os.environ.get("GMSH", "gmsh")
SOLVER = os.environ.get("SOLVER", sys.executable)  # a Python with pypardiso
SIZE = {"catal": (10.4, [(560, 720, -280, 280, 25, 250, 4.4), (-490, -450, -280, 280, 25, 90, 4), (480, 520, -280, 280, 25, 90, 4)]), "kol": (3, []), "cubuk": (4, [(-500, -455, 0, 300, 0, 120, 1.2)])}
MIX = ((0.3, 0.4, 0.3), (0.5, 0.0, 0.5), (0.15, 0.7, 0.15))
SIDE = {1: 0.5 + 50 / (2 * s.MID), -1: 0.5 - 50 / (2 * s.MID)}


def parts():
    import cadquery as cq
    s.NO_BOLTS = True
    import model as m
    WORK.mkdir(exist_ok=True)
    pick = lambda *n: [v for p in m.parts if p["n"] in n for v in p["s"].Solids()]
    def fuse(v):
        a = v[0].fuse(*v[1:]).clean() if len(v) > 1 else v[0]
        print(len(a.Solids()), "solid", round(a.Volume()))
        assert len(a.Solids()) == 1 and a.isValid()
        return a
    right = lambda v: [x for x in v if x.Center().y > 0]
    front = [p for p in m.parts if p["n"] == "kaldırma kolu" and p["g"] == "LevF" and p["s"].Center().y > 0][0]
    bar = [p for p in m.parts if p["n"] == "çekme çubuğu"]
    out = {"catal": fuse(pick("çatal", "kaldırma kızağı", "makara plakası", "makara mili")), "kol": fuse(front["s"].Solids()), "cubuk": max((p["s"] for p in bar), key=lambda x: x.Center().y)}
    for k, v in out.items():
        cq.exporters.export(cq.Workplane(v), str(WORK / f"{k}.step"))


def mesh(name):
    size, fine = SIZE[name]
    k = float(os.environ.get("INCE", 1))  # below 1: finer mesh, to see that the result stays
    size, fine = size * k, [(*b[:6], b[6] * k) for b in fine]
    f = "".join(f"Field[{k}] = Box; Field[{k}].VIn = {b[6]}; Field[{k}].VOut = {size}; Field[{k}].Thickness = 25;\n" + "".join(f"Field[{k}].{n} = {v};\n" for n, v in zip(("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax"), b)) for k, b in enumerate(fine, 1))
    if fine:
        f += f"Field[99] = Min; Field[99].FieldsList = {{{', '.join(str(k + 1) for k in range(len(fine)))}}};\nBackground Field = 99;\n"
    (WORK / f"{name}.geo").write_text(f"""SetFactory("OpenCASCADE");
Merge "{name}.step";
Mesh.MeshSizeMax = {size};
Mesh.MeshSizeMin = 1;
Mesh.MeshSizeFromCurvature = 10;
Mesh.Algorithm3D = 1;
Mesh.ElementOrder = 2;
Mesh.HighOrderOptimize = 1;
Mesh.SaveAll = 1;
Mesh.MshFileVersion = 2.2;
General.NumThreads = 2;
{f}""")
    with open(WORK / f"{name}.log", "w") as log:
        subprocess.run([GMSH, f"{name}.geo", "-3", "-o", f"{name}.msh"], cwd=WORK, stdout=log, stderr=log, check=True)


def read(name):
    lines, ids, xyz, tri, tet = iter((WORK / f"{name}.msh").read_text().splitlines()), [], [], [], []
    for line in lines:
        if line == "$Nodes":
            for _ in range(int(next(lines))):
                a = next(lines).split()
                ids.append(int(a[0])), xyz.append([float(v) for v in a[1:4]])
        elif line == "$Elements":
            for _ in range(int(next(lines))):
                a = [int(v) for v in next(lines).split()]
                if a[1] in (9, 11):
                    (tri if a[1] == 9 else tet).append(a[3 + a[2]:])
    index = np.zeros(max(ids) + 1, int)
    index[ids] = np.arange(len(ids))
    xyz, tri, tet = np.array(xyz), index[np.array(tri)], index[np.array(tet)]
    used = np.zeros(len(xyz), bool)
    used[tet] = True
    new = np.cumsum(used) - 1
    return xyz[used], new[tri[used[tri].all(axis=1)]], new[tet]


class Part:
    def __init__(self, name):
        self.name, (self.x, self.tri, self.tet) = name, read(name)
        p = self.x[self.tri[:, :3]]
        self.c = p.mean(axis=1)
        self.area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2

    def weights(self, on, scale=None):
        assert on.any(), "no faces"
        w, a = np.zeros(len(self.x)), self.area[on] * (1 if scale is None else scale[on])
        for k in (3, 4, 5):
            np.add.at(w, self.tri[on][:, k], a / 3)
        return w / w.sum()

    def push(self, f, on, force):
        f += self.weights(on)[:, None] * np.asarray(force, float)

    def bore(self, f, x, z, r, y0, y1, force, stub=False):
        """Pin load on the half of a hole that the pin presses on (cosine). stub: load on the outside of a pin."""
        d = np.asarray(force, float)
        d = d / np.linalg.norm(d)
        n = self.x[self.tri]
        on = (np.abs(np.hypot(n[..., 0] - x, n[..., 2] - z) - r) < 0.06).all(axis=1) & (self.c[:, 1] > y0) & (self.c[:, 1] < y1)
        cosine = ((self.c[:, 0] - x) * d[0] + (self.c[:, 2] - z) * d[2]) / r * (-1 if stub else 1)
        self.push_scaled(f, on & (cosine > 0), cosine, force)

    def push_scaled(self, f, on, scale, force):
        f += self.weights(on, scale)[:, None] * np.asarray(force, float)

    def solve(self, loads, fixed):
        job, out = WORK / f"{self.name}.job.npz", WORK / f"{self.name}.out.npz"
        task = dict(xyz=self.x, tet=self.tet, loads=np.array(loads), gravity=np.zeros((len(loads), 3)), fixed=np.array(sorted(fixed)), young=210000.0, nu=0.3, rho=7.85e-9)
        if job.exists() and out.exists() and out.stat().st_mtime > job.stat().st_mtime:  # the same task was solved before
            with np.load(job) as old:
                if all(k in old and old[k].shape == np.shape(v) and np.allclose(old[k], v, rtol=1e-7, atol=1e-6) for k, v in task.items()):
                    print("aynı iş, eski çözüm okunuyor")
                    q = np.load(out)
                    return q["DISP"], q["STRESS"], q["FORC"]
        np.savez(job, **task)
        env = os.environ | {"OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2"}
        subprocess.run([SOLVER, "-B", str(HERE / "cozucu.py"), str(job), str(out)], check=True, env=env)
        q = np.load(out)
        return q["DISP"], q["STRESS"], q["FORC"]


def mises(t):
    x, y, z, a, b, c = np.moveaxis(t, -1, 0)
    return np.sqrt(((x - y) ** 2 + (y - z) ** 2 + (z - x) ** 2) / 2 + 3 * (a * a + b * b + c * c))


def linkage(rise, factor):
    """Pin forces of the whole robot at this height: wheel load and pull of the bars, N."""
    import contextlib, io
    s.NO_SOLID = True  # the calculation must not read old results of this file
    with contextlib.redirect_stdout(io.StringIO()):
        import hesap as h
    n = h.supports(s.LOAD, rise)["front"] * factor
    a = s.lever(rise)[0]
    return n, n * s.LEVER * math.cos(a) / s.bar_arm(rise)[0], h


def peaks(p, m, n=8, apart=25):
    """Highest places that lie apart from each other."""
    out, left = [], np.argsort(-m)
    for i in left[:40000]:
        if all(np.linalg.norm(p.x[i] - o[0]) > apart for o in out):
            out.append((p.x[i], m[i]))
            if len(out) == n:
                break
    return [{"yer": [round(float(v)) for v in a], "MPa": round(float(b))} for a, b in out]


def toe(p, m, spot, thick):
    """Stress at a weld toe without the notch of the weld itself: straight line through 0.4 and 1.0 plate thicknesses (IIW way).
    Both points lie in the same direction from the toe, the highest direction counts. The line uses the true distances of the nodes and cannot pass the highest value of the model at the toe itself, which already holds the notch. Where no second point lies in that direction, the stress at the near point is taken as it is."""
    face = np.zeros(len(p.x), bool)
    face[p.tri] = True
    here = np.nonzero(face & (np.linalg.norm(p.x - spot, axis=1) < 3))[0]
    top = here[m[here].argmax()]
    spot = p.x[top]  # the place came rounded to millimetres
    d = np.linalg.norm(p.x - spot, axis=1)
    near, far = np.nonzero(face & (np.abs(d - 0.4 * thick) < 1.5))[0], np.nonzero(face & (np.abs(d - thick) < 2.0))[0]
    want = spot + (p.x[near] - spot) * (thick / d[near])[:, None]
    gap = np.linalg.norm(want[:, None] - p.x[far][None], axis=2)
    k = gap.argmin(axis=1)
    pair = gap[np.arange(len(near)), k] < 2.5
    line = np.where(pair, m[near] + (m[near] - m[far[k]]) * d[near] / (d[far[k]] - d[near]), m[near])
    return min(line.max(), m[top])


def catal():
    p, cases, names = Part("catal"), [], []
    X, c = p.x[p.tri], p.c
    x = p.x
    ram = np.nonzero((np.abs(x[:, 2] - 226) < 1e-3) & (np.hypot(x[:, 0] - s.RAM["x"], x[:, 1]) < 25))[0]
    top = (np.abs(X[..., 2] - s.SKIN) < 1e-3).all(axis=1)
    for rise, factor, mixes in ((s.RISE, 1.25, MIX), (15, 1.1, MIX[:1])):
        n, t, h = linkage(rise, factor)
        for mix in mixes:
            f = np.zeros_like(p.x)
            for q in (1, -1):
                for share, (a, b) in zip(mix, ((-550, -455), (-72, 72), (455, 600))):
                    if share:
                        p.push(f, top & (c[:, 0] > a) & (c[:, 0] < b) & (np.abs(c[:, 1] - q * s.MID) < 80), (0, 0, -s.LOAD * s.G * factor * SIDE[q] * share))
                for xp, k in ((s.PIV_X, 1), (s.REAR_X, -1)):
                    webs = [(-80, -71, 0.5), (71, 80, 0.5)] if k > 0 else [(-80, -71, 0.325), (71, 80, 0.325), (-37, -17, 0.175), (17, 37, 0.175)]  # the pin is a beam, the levers press on it at 58 mm
                    for y0, y1, part in webs:
                        p.bore(f, xp, s.PIV_Z, s.PIN, q * s.MID + y0, q * s.MID + y1, (k * t * SIDE[q] * part, 0, k * n * SIDE[q] * part))
            f[ram] += -f[:, 2].sum() / len(ram) * np.array([0, 0, 1])
            cases.append(f), names.append({"kalkış mm": rise, "paylaşım": mix})
    fix = [(ram[np.argmin(np.hypot(x[ram, 0] - s.RAM["x"], x[ram, 1]))], 2)]  # the ram pushes evenly and cannot hold the frame against tilting
    pads = {}
    for z in s.RAIL["z"]:
        for q in (1, -1):
            on = (np.abs(np.hypot(x[:, 0] - 677, x[:, 2] - z) - 9) < 0.06) & (q * x[:, 1] > 213)
            fix += [(i, 0) for i in np.nonzero(on)[0]]
            end = np.nonzero((np.hypot(x[:, 0] - 677, x[:, 2] - z) < 9.1) & (np.abs(q * x[:, 1] - 224) < 1e-3))[0]
            pads[z, q] = (np.nonzero(on)[0], end)
    for z, q in ((180, 1), (70, -1)):  # the load lies to +y: the frame leans on the upper left and the lower right pad
        fix += [(i, 1) for i in pads[z, q][1]]
    disp, stress, force = p.solve(cases, set(fix))
    # the other spreads of the load at the low height follow from the solved ones, the model is linear: only the share of the load on the fork changes
    for k in (1, 2):
        more = [v[3] + 1.1 / 1.25 * (v[k] - v[0]) for v in (cases, disp, stress, force)]
        cases.append(more[0]), names.append({"kalkış mm": 15, "paylaşım": MIX[k]})
        disp, stress, force = (np.concatenate([a, b[None]]) for a, b in zip((disp, stress, force), more[1:]))
    out = {"düğüm": len(x), "eleman": len(p.tet), "durumlar": []}
    m = mises(stress)
    zones = {"çatal gövdesi": (x[:, 0] < 440), "çatal arkası": (x[:, 0] >= 440) & (x[:, 0] < 612), "çatal kökü ve kızak": x[:, 0] >= 612}
    for k, name in enumerate(names):
        row = name | {"silindir N": round(float(cases[k][ram, 2].sum())), "silindirde kalan N": round(float(force[k][fix[0][0], 2])), "en çok sehim mm": round(float(np.abs(disp[k][:, 2]).max()), 2)}
        row["makara N"] = {f"{z}/{q}": [round(float(force[k][a, 0].sum())), round(float(force[k][b, 1].sum()))] for (z, q), (a, b) in pads.items()}
        row["bölge"] = {z: {"en yüksek MPa": round(float(m[k][on].max())), "binde 999 MPa": round(float(np.percentile(m[k][on], 99.9)))} for z, on in zones.items()}
        row["yerler"] = {z: peaks(p, np.where(on, m[k], 0), 4) for z, on in zones.items()}
        # weld lines: everything but the edges of the pin holes, which are drilled in plain plate
        hole = np.zeros(len(x), bool)
        for a in (s.PIV_X, s.REAR_X):
            hole |= (np.hypot(x[:, 0] - a, x[:, 2] - s.PIV_Z) < 13)
        row["delik kenarı MPa"] = round(float(m[k][hole].max()))
        for z in s.RAIL["z"]:  # roller pins: turned from S700, pressed in, welded at the back
            pin = (np.hypot(x[:, 0] - 677, x[:, 2] - z) < 13) & (np.abs(x[:, 1]) > 211)
            row["makara mili kökü MPa"] = max(row.get("makara mili kökü MPa", 0), round(float(m[k][pin].max())))
            hole |= pin
        welds = peaks(p, np.where(hole, 0, m[k]), 24)
        slot = lambda a: a[2] >= 80 and any(-35 <= a[0] - v <= 36 for v in (s.PIV_X, s.REAR_X)) and 41 <= abs(abs(a[1]) - s.MID) <= 74  # the 1 mm skin that stays over the milled pockets of the lever eyes, no weld there
        kind = lambda a: "cep sacı" if slot(a) else "kesim kenarı" if a[2] <= 31 or (a[0] > 600 and abs(a[1]) < 70) or (a[0] < 623 and -90 < a[1] < -58 and 90 < a[2] < 124) or (590 < a[0] < 625 and a[2] < 56) else "kaynak"  # edges cut from one plate, no weld there: the third is the notch for the camera plug, the rib behind it starts at z 130
        row["kaynak"] = sorted(({"yer": w["yer"], "tür": kind(w["yer"]), "tepe MPa": w["MPa"], "dikiş MPa": w["MPa"] if kind(w["yer"]) != "kaynak" else round(float(toe(p, np.where(hole, 0, m[k]), np.array(w["yer"], float), 8 if w["yer"][0] < 600 else 12)))} for w in welds), key=lambda w: -w["dikiş MPa"])
        out["durumlar"].append(row)
    return out


def held(p):
    """Three corners that only stop the free movement, the loads are in balance."""
    x = p.x
    a, b = np.argmin(x[:, 0] + x[:, 1]), np.argmax(x[:, 0] - 0.01 * x[:, 1])
    c = np.argmax(x[:, 1] + 0.01 * x[:, 0])
    return [(a, 0), (a, 1), (a, 2), (b, 1), (b, 2), (c, 2)], (a, b, c)


def kol():
    p, cases, names = Part("kol"), [], []
    a0 = s.lever(0)[0]
    th = math.radians(90) + (a0 + s.lever(s.RISE)[0]) / 2 - a0
    wheel = (s.PIV_X + s.LEVER * math.cos(a0), s.PIV_Z - s.LEVER * math.sin(a0))
    bar = (s.PIV_X + s.ARM * math.cos(th), s.PIV_Z + s.ARM * math.sin(th))
    for rise, factor in ((15, 1.1), (60, 1.1), (s.RISE, 1.25)):
        n, t, _ = linkage(rise, factor)
        n, t = n * SIDE[1], t * SIDE[1]
        g = s.lever(rise)[0] - a0  # the lever has turned by this, so the forces turn back
        turn = lambda fx, fz: (fx * math.cos(g) - fz * math.sin(g), 0, fx * math.sin(g) + fz * math.cos(g))
        f = np.zeros_like(p.x)
        for q in (1, -1):
            for lo, hi, part in ((44.5, 53.5, 1.47), (62.5, 71.5, -0.47)):  # the wheel hangs on the inner end of a loose pin, so the bore holds it at two places
                lo, hi = sorted((s.MID + q * lo, s.MID + q * hi))
                p.bore(f, *wheel, 8, lo, hi, turn(0, n / 2 * part))
            for lo, hi in ((44.5, 51.5), (65.5, 71.5)):  # both ears hold the pin
                lo, hi = sorted((s.MID + q * lo, s.MID + q * hi))
                p.bore(f, *bar, s.BOLT, lo, hi, turn(t / 4, 0))
        p.bore(f, s.PIV_X, s.PIV_Z, s.HUB, s.MID - 72, s.MID + 72, turn(-t, -n))
        left = np.cross(p.x - [s.PIV_X, s.MID, s.PIV_Z], f).sum(axis=0)
        cases.append(f), names.append({"kalkış mm": rise, "çubuklar N": round(t), "teker N": round(n), "kalan moment %": round(100 * abs(left[1]) / (n * s.LEVER), 1)})
    fix, nodes = held(p)
    disp, stress, force = p.solve(cases, fix)
    m = mises(stress)
    return {"düğüm": len(p.x), "eleman": len(p.tet), "durumlar": [r | {"tutma N": round(float(np.abs(force[k][list(nodes)]).max())), "yerler": peaks(p, m[k], 6, 12)} for k, r in enumerate(names)]}


def cubuk():
    p = Part("cubuk")
    x0, x1, z = p.x[:, 0].min() + s.EYE, p.x[:, 0].max() - s.EYE, p.x[:, 2].max() - s.EYE
    t = linkage(15, 1.1)[1] * SIDE[1] / 2
    f = np.zeros_like(p.x)
    p.bore(f, x0, z, s.HOLE, 0, 400, (-t, 0, 0))
    p.bore(f, x1, z, s.HOLE, 0, 400, (t, 0, 0))
    fix, nodes = held(p)
    disp, stress, force = p.solve([f], fix)
    return {"düğüm": len(p.x), "eleman": len(p.tet), "durumlar": [{"çekme N": round(t), "uzama mm": round(float(np.ptp(disp[0][:, 0])), 2), "tutma N": round(float(np.abs(force[0][list(nodes)]).max())), "yerler": peaks(p, mises(stress)[0], 5, 10)}]}


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "parca":
        parts()
    elif what == "ag":
        for k in sys.argv[2:] or SIZE:
            mesh(k)
    else:
        for k in sys.argv[2:]:
            r = {"catal": catal, "kol": kol, "cubuk": cubuk}[k]()
            (HERE / f"data/kati-{k}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
            print(json.dumps(r, ensure_ascii=False))
