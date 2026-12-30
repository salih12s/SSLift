"""Does any part cut into another? Every part against every other and against the pallet, at four lift heights, with the drive wheel 5 mm up and down, with the drive steered and with the castors swung round.
cakisma.py [heights]     two processes"""
import math
import sys
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cadquery as cq
import numba
import numpy as np
import parca
import spec as s
from cizim import Rope, moved
from scipy.spatial import cKDTree

IGNORE = ("koliler", "bant", "yazı")
MOVES = {"Lift", "LevF", "LevR", "Rod", "Pair", "Slot"}


def box(x):
    b = x.BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax


def hit(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3] and a[4] < b[5] and b[4] < a[5]


def state(rise, drive=0.0, turned=0.0):
    """Every part in its place. drive: the drive wheel stands this much higher than the others, mm. turned: steering and castors, degrees."""
    turn = math.degrees(math.atan2(drive, s.DRIVE["x"] - s.PRESS["pivot"]))
    out = []
    for p in PARTS:
        x = moved(p, rise)
        if isinstance(x, Rope):
            continue  # looked at in cables()
        if turned and p["g"] in ROUND:
            cx, cy = ROUND[p["g"]]
            x = x.rotate(cq.Vector(cx, cy, 0), cq.Vector(cx, cy, 1), turned)
        if drive and p["g"] in ("Arm", "Steer"):
            x = x.rotate(cq.Vector(s.PRESS["pivot"], 0, 283), cq.Vector(s.PRESS["pivot"], 1, 283), -turn)
        out.append((p["n"], p["g"], box(x), [(q, box(q)) for q in x.Solids()], p.get("u")))
    return out


ROUND = {"Steer": (s.DRIVE["x"], 0), "CasL": (s.CASTOR["x"], s.CASTOR["y"]), "CasR": (s.CASTOR["x"], -s.CASTOR["y"])}


def init():
    global PARTS
    PARTS = [p for p in parca.load() if p["n"] not in IGNORE]


@numba.njit(cache=True)
def closest(p, T, far):
    """Smallest distance from each point to a set of triangles, only as far as `far`."""
    out = np.full(len(p), far)
    for t in range(len(T)):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]
        lo0, hi0 = min(a[0], b[0], c[0]) - far, max(a[0], b[0], c[0]) + far
        lo1, hi1 = min(a[1], b[1], c[1]) - far, max(a[1], b[1], c[1]) + far
        lo2, hi2 = min(a[2], b[2], c[2]) - far, max(a[2], b[2], c[2]) + far
        ab, ac = b - a, c - a
        for i in range(len(p)):
            q = p[i]
            if not (lo0 < q[0] < hi0 and lo1 < q[1] < hi1 and lo2 < q[2] < hi2):
                continue
            ap = q - a
            d1, d2 = ab @ ap, ac @ ap
            bp = q - b
            d3, d4 = ab @ bp, ac @ bp
            cp = q - c
            d5, d6 = ab @ cp, ac @ cp
            va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
            if d1 <= 0 and d2 <= 0:
                w = a
            elif d3 >= 0 and d4 <= d3:
                w = b
            elif d6 >= 0 and d5 <= d6:
                w = c
            elif vc <= 0 and d1 >= 0 and d3 <= 0:
                w = a + ab * (d1 / (d1 - d3))
            elif vb <= 0 and d2 >= 0 and d6 <= 0:
                w = a + ac * (d2 / (d2 - d6))
            elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
                w = b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))
            else:
                s_ = va + vb + vc
                if abs(s_) < 1e-12:
                    continue
                w = a + ab * (vb / s_) + ac * (vc / s_)
            e = np.sqrt(((q - w) ** 2).sum())
            if e < out[i]:
                out[i] = e
    return out


def cables(rise, drive=0.0, turned=0.0):
    """How deep each cable presses into a part or into another cable, mm. The ends inside their own plugs do not count."""
    ropes, rest, bad = [], [], {}
    turn = math.degrees(math.atan2(drive, s.DRIVE["x"] - s.PRESS["pivot"]))
    for p in PARTS:
        x = moved(p, rise)
        if isinstance(x, Rope):
            if (turned or drive) and p["g"] == "Steer":
                continue  # the cables twist with the wheel; the space is checked with the wheel straight
            ropes.append((p["n"], p["g"], x, p.get("h")))
            continue
        if turned and p["g"] in ROUND:
            x = x.rotate(cq.Vector(*ROUND[p["g"]], 0), cq.Vector(*ROUND[p["g"]], 1), turned)
        if drive and p["g"] in ("Arm", "Steer"):
            x = x.rotate(cq.Vector(s.PRESS["pivot"], 0, 283), cq.Vector(s.PRESS["pivot"], 1, 283), -turn)
        rest.append((p["n"], p["g"], x, box(x), p.get("h")))
    mesh = {}
    for name, g, x, h in ropes:
        line, r = x.line[4:-4], x.d / 2
        a = box(x)
        for k, (other, og, y, b, oh) in enumerate(rest):
            if other == "kablo ucu" and name == "damar" and h == oh and h:
                continue  # a core and the ferrules of its own cable
            if turned and og not in ROUND or drive and og not in ("Arm", "Steer"):
                continue  # the rest stands as in the first look
            if (rise or drive or turned) and og in ("Base", "Skin") and g not in ("Flex", "Lift") or not hit(a, b):
                continue
            if k not in mesh:
                v, f = y.tessellate(0.3, 0.4)
                mesh[k] = np.array([q.toTuple() for q in v])[np.array(f)] if f else np.zeros((0, 3, 3))
            d = closest(line, mesh[k], r)
            if r - d.min() > 1.5:  # less than this is a cable that leans on something
                bad[f"{name} / {other}"] = f"{r - d.min():.1f} mm {line[d.argmin()].round().astype(int).tolist()}"
    if not (drive or turned):
        for i, (n1, _, x, _h) in enumerate(ropes):
            tree = cKDTree(x.line)
            for n2, _, y, _h in ropes[i + 1:]:
                if n1.split(",")[0] == n2.split(",")[0] or not hit(box(x), box(y)):
                    continue
                d, _ = tree.query(y.line[4:-4], distance_upper_bound=20)
                deep = (x.d + y.d) / 2 - d.min()
                if deep > 2:  # soft on soft, two cables may lean on each other
                    bad[f"{n1} / {n2}"] = f"{deep:.1f} mm {y.line[4:-4][d.argmin()].round().astype(int).tolist()}"
    return bad


def job(a):
    if a[3] == "kablo":
        return *a[:3], cables(*a[:3])

    rise, drive, turned, k, n = a
    now, bad = state(rise, drive, turned), {}
    for i in range(k, len(now), n):
        a = now[i]
        if a[2][4] < -0.8 and not drive:
            bad[a[0] + " / zemin"] = round(a[2][4], 1)
        for b in now[i + 1:]:
            if {a[1], b[1]} == {"Skin"} and bool(a[4]) == bool(b[4]) or a[4] and a[4] == b[4] or not hit(a[2], b[2]):  # inside one device overlaps mean nothing
                continue
            if (rise or drive or turned) and a[1] == b[1] and a[1] != "Rod":
                continue
            if drive > 0 and a[0] == "kol kulağı" and b[0] in ("baskı silindiri", "baskı yayı"):
                continue  # the spring gets shorter as the wheel rises, it is drawn at its usual length
            if rise and not {a[1], b[1]} & MOVES or drive and not {a[1], b[1]} & {"Arm", "Steer"}:
                continue
            if turned and not {a[1], b[1]} & set(ROUND):
                continue
            v = sum(p.intersect(q).Volume() for p, bp in a[3] for q, bq in b[3] if hit(bp, bq))
            if v > 60:
                name = f"{a[0]} / {b[0]}"
                bad[name] = round(max(bad.get(name, 0), v / 1000), 2)
    return rise, drive, turned, bad


if __name__ == "__main__":
    parca.load()
    rises = [float(v) for v in sys.argv[1:]] or [0, 15, 60, s.RISE]
    jobs = [(r, 0.0, 0.0, k, 4) for r in rises for k in range(4)]
    if not sys.argv[1:]:
        jobs += [(0, d, 0.0, 0, 1) for d in (-5.0, 5.0)] + [(0, 0.0, a, 0, 1) for a in (-110.0, -75.0, -40.0, 40.0, 75.0, 110.0, 180.0)]
        jobs += [(r, d, a, 0, 1) for r, d, a in ((s.RISE, 0.0, 110.0), (s.RISE, 0.0, -110.0), (s.RISE, 5.0, 0.0), (s.RISE, -5.0, 0.0), (0, 5.0, 110.0), (0, -5.0, -110.0))]  # two movements at once: only the pairs that both move
    jobs = [(*q, "kablo", 0) for q in sorted({j[:3] for j in jobs})] + jobs
    found = {}
    with get_context("spawn").Pool(2, initializer=init) as pool:
        for rise, drive, turned, bad in pool.imap(job, jobs):
            found.setdefault((rise, drive, turned), {}).update(bad)
    for (rise, drive, turned), bad in found.items():
        print("kalkış", rise, f"tahrik tekeri {drive:+.0f} mm" if drive else "", f"direksiyon ve tekerler {turned:+.0f} derece" if turned else "", bad or "çakışma yok")
    sys.exit(any(found.values()))
