"""Bolts of SSLift: one table for the drawing, the joint checks, the assembly check and the cost list.
civata.py           checks the loaded joints by hand formulas, writes data/civata.json
model.py calls fit(), which drills every part a bolt passes through and adds the bolts.
Each bolt: joint, size, middle of the head seat, direction of the shank, clamped length, length in the thread, group it moves with.
Small screws inside bought devices are not drawn. Calculation only, nothing was built."""
import json
import math
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

CLEAR = {3: 3.4, 4: 4.5, 5: 5.5, 6: 6.6, 8: 9, 10: 11, 12: 13.5}
# across flats or diameter, height. ISO 4017, 4762, 7380, 10642, 4032, 7089
HEAD = {
    "hex": {6: (10, 4), 8: (13, 5.3), 10: (16, 6.4), 12: (18, 7.5)},
    "cap": {3: (5.5, 3), 4: (7, 4), 5: (8.5, 5), 6: (10, 6), 8: (13, 8), 10: (16, 10), 12: (18, 12)},
    "button": {3: (5.7, 1.65), 4: (7.6, 2.2), 5: (9.5, 2.75), 6: (10.5, 3.3), 8: (14, 4.4)},
    "flat": {4: (8, 2), 5: (10, 2.5), 6: (12, 3), 8: (16, 4), 10: (20, 5)},
}
WASHER = {3: (7, 0.5), 4: (9, 0.8), 5: (10, 1), 6: (12, 1.6), 8: (16, 1.6), 10: (20, 2), 12: (24, 2.5)}
NUT = {3: (5.5, 2.4), 4: (7, 3.2), 5: (8, 4.7), 6: (10, 5.2), 8: (13, 6.8), 10: (16, 8.4), 12: (18, 10.8)}
KEY = {"cap": {3: 2.5, 4: 3, 5: 4, 6: 5, 8: 6, 10: 8, 12: 10}, "button": {3: 2, 4: 2.5, 5: 3, 6: 4, 8: 5}, "flat": {4: 2.5, 5: 3, 6: 4, 8: 5, 10: 6}, "set": {4: 2, 5: 2.5, 6: 3, 8: 4}}


class Bolt(NamedTuple):
    joint: str
    d: int
    seat: tuple
    way: tuple
    grip: float
    thread: float  # 0: nut
    group: str = "Base"
    head: str = "cap"
    washer: bool = True


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
less = lambda v: tuple(-a for a in v)
PARTS = {}  # joint: names of the parts its bolts go through
rows = []


def bolt(joint, through, d, places, way, grip, thread, group="Base", head="cap", washer=None):
    PARTS.setdefault(joint, set()).update(through)
    for p in places:
        rows.append(Bolt(joint, d, tuple(p), way, grip, thread, group, head, head in ("cap", "hex") if washer is None else washer))


a0 = s.lever(0)[0]
th = math.radians(90) + (a0 + s.lever(s.RISE)[0]) / 2 - a0
px = s.PRESS["pivot"]
RAIL_Z = (50, 104, 150, 196, 246, 296)
bolt("kaldırma mili", ("kaldırma kızağı", "kaldırma mili"), 10, [(s.RAM["x"], 0, 246)], less(Z), 20, 18, "Lift", "flat")
bolt("tahrik ünitesi", ("tahrik kolu", "yön dişlisi"), 8, [(s.DRIVE["x"] + 105 * math.cos(a), 105 * math.sin(a), 289) for a in (math.radians(22.5 + 45 * k) for k in range(8))], less(Z), 12, 12, "Arm")
for q in (1, -1):
    out, inn = (0, q, 0), (0, -q, 0)
    bolt("kızak rayı", ("ön duvar", "kızak rayı"), 8, [(717, q * 231, z) for z in RAIL_Z], less(X), 12, 9, washer=False)  # no washer: M8 x 20 then holds 8 mm in the 10 mm wall of the rail
    # fitted pins carry the side load of the rail, the bolts only clamp. ISO 8734, 10 x 20
    bolt("kızak rayı pimi", ("ön duvar", "kızak rayı"), 10, [(717, q * 231, z) for z in (77, 173, 271)], less(X), 12, 8, head="pin")
    bolt("kol kulağı", ("kol kulağı", "tahrik kolu"), 8, [(x, q * 182, 229) for x in (1008, 1052)], inn, 10, 12, "Arm")
    bolt("yay üstü", ("yay üstü", "şasi yan sacı"), 8, [(x, q * 196, z) for x in (986, 1063) for z in (268, 290)], inn, 8, 10)
    bolt("tahrik kolu mili", ("tahrik kolu mili", "şasi yan sacı"), 6, [(px + k, q * 193, 283) for k in (-16, 16)], inn, 5, 10, "Base", "flat")
    bolt("yan teker", ("yan teker tablası", "yan teker takozu"), 8, [(s.CASTOR["x"] + a, q * (s.CASTOR["y"] + b), s.CASTOR["h"] - 5) for a in (-40, 40) for b in (-30, 30)], Z, 5, 14, "Base", "hex")
    if q > 0:  # on the right the bars hook into the wall
        bolt("akü tutucu", ("akü tutucu", "akü yan sacı"), 8, [(x, 277, 290) for x in s.HOLD_X], less(Z), 6, 8, "Base", "hex")
    bolt("ön köşe kapağı", ("ön köşe sacı", "ön köşe kapağı"), 5, [(729, q * y, 77) for y in (274, 300)], less(X), 12, 5, "Base", "button")
    bolt("kızak kapağı", ("kızak kapağı", "kaldırma kızağı"), 5, [(612, q * 190, z) for z in (118, 236)], X, 8, 10, "Lift", "flat")
    c = q * s.MID
    for g, x in (("LevF", s.PIV_X), ("LevR", s.REAR_X)):
        e = (x + s.LEVER * math.cos(a0), s.PIV_Z - s.LEVER * math.sin(a0))
        for t in (1, -1):
            bolt("pim kilidi", ("pim kilidi", "kaldırma kolu"), 5, [(x + 47, c + t * 41.4, s.PIV_Z)], (0, t, 0), 3, 10, g, "button", False)
            low = g == "LevR"  # the rail stands behind the rear one, so its screw comes from below
            bolt("mil tespiti", ("kaldırma kolu", "teker mafsal mili", "arka makara mili"), 5, [(e[0], c + t * 58, e[1] - 14) if low else (e[0] + 14, c + t * 58, e[1])], Z if low else less(X), 0, 7.5, g, "set")
    bolt("kol mili tespiti", ("kaldırma kolu", "kol mili"), 6, [(s.PIV_X, c, s.PIV_Z - 15.5)], Z, 0, 9, "LevF", "set")
    bolt("kol mili tespiti", ("çatal", "kol mili"), 6, [(s.REAR_X, c + t * 27, 17) for t in (1, -1)], Z, 0, 13.5, "Lift", "set")
    ex = s.lever(0)[1]
    for t in (1, -1):
        bolt("yük tekeri aksı", ("teker yan sacı", "teker aksı"), 8, [(ex + k * s.PAIR / 2, c + t * 44, s.WHEEL_R) for k in (1, -1)], (0, -t, 0), 7.1, 16, "Pair", "flat")

bolt("üst kapak", ("üst kapak", "kapak ayağı"), 6, [(x, y, 322) for x, y in ((731, 237), (731, -237), (1098, 355), (1098, -355), (1454, 150), (1454, -150))], less(Z), 5, 7, "Base", "flat")
bolt("arka alt kapak", ("arka alt kapak", "akü tabanı"), 5, [(x, q * 361, 46) for x, q in ((1150, 1), (1420, 1), (1300, -1))] + [(1461, y, 46) for y in (-150, 128)], less(Z), 4, 8, "Base", "button")


def solid(b):
    """Bolt along +Z with its seat at zero. Threads are not drawn."""
    import cadquery as cq
    V = cq.Vector
    rod = lambda d, h, z: cq.Solid.makeCylinder(d / 2, h, V(0, 0, z))
    hexa = lambda w, h, z: cq.Workplane("XY", origin=(0, 0, z)).polygon(6, w / math.cos(math.pi / 6)).extrude(h).val()
    if b.head == "pin":
        return rod(b.d, b.grip + b.thread, 0)
    if b.head == "set":
        return rod(b.d, b.grip + b.thread, 0).cut(hexa(KEY["set"][b.d], 2.5, 0))
    wide, high = HEAD[b.head][b.d]
    lift = WASHER[b.d][1] if b.washer else 0
    nut = 0 if b.thread else NUT[b.d][1] + 1 + lift
    parts = [rod(b.d, b.grip + b.thread + nut + lift, -lift)]
    if b.head == "hex":
        parts.append(hexa(wide, high, -lift - high))
    elif b.head == "flat":
        parts.append(cq.Solid.makeCone(wide / 2, b.d / 2, (wide - b.d) / 2))
    else:
        parts.append(rod(wide, high, -lift - high))
    if lift:
        parts.append(rod(WASHER[b.d][0], lift, -lift))
    if not b.thread:
        if lift:
            parts.append(rod(WASHER[b.d][0], lift, b.grip))
        parts.append(hexa(NUT[b.d][0], NUT[b.d][1], b.grip + lift))
    out = parts[0].fuse(*parts[1:])
    if b.head != "hex":
        k = KEY[b.head][b.d]
        out = out.cut(hexa(k, b.d * 0.45, 0 if b.head == "flat" else -lift - high))
    return out


def hole(b):
    import cadquery as cq
    V = cq.Vector
    if b.head == "pin":
        return cq.Solid.makeCylinder(b.d / 2, b.grip + b.thread + 0.5, V(0, 0, 0))
    parts = [cq.Solid.makeCylinder(CLEAR[b.d] / 2, b.grip, V(0, 0, 0))] if b.grip else []
    if b.head == "flat":
        w = HEAD["flat"][b.d][0]
        parts.append(cq.Solid.makeCone(w / 2, b.d / 2, (w - b.d) / 2))
    if b.thread:
        parts.append(cq.Solid.makeCylinder(b.d / 2, b.thread + 0.5, V(0, 0, b.grip)))
    return parts[0].fuse(*parts[1:]) if len(parts) > 1 else parts[0]


def place(shape, b):
    import cadquery as cq
    side = (0, 0, 1) if abs(b.way[2]) < 0.9 else (1, 0, 0)
    return shape.moved(cq.Location(cq.Plane(origin=b.seat, xDir=side, normal=b.way)))


def fit(parts, put):
    """Drill the parts, then add the bolts. Every named part must really be hit by a bolt."""
    memo, hit = {}, set()
    boxes = {}
    for b in rows:
        key = (b.d, b.grip, b.thread, b.head, b.washer)
        if key not in memo:
            memo[key] = solid(b), hole(b)
        tool = place(memo[key][1], b)
        tb = tool.BoundingBox()
        for p in parts:
            if p["n"] not in PARTS[b.joint]:
                continue
            bb = p["s"].BoundingBox()
            if any(getattr(bb, k + "max") < getattr(tb, k + "min") or getattr(bb, k + "min") > getattr(tb, k + "max") for k in "xyz"):
                continue
            new = p["s"].cut(tool)
            v0, v1 = p["s"].Volume(), new.Volume()
            if v1 < v0 - 1:
                hit.add((b.joint, p["n"]))
                p["kg"] *= v1 / v0
                p["s"] = new
    miss = {(j, n) for j, names in PARTS.items() for n in names if any(p["n"] == n for p in parts)} - hit
    assert not miss, ("bolt misses its part", miss)
    for b in rows:
        put(b.joint if b.head == "pin" else f"cıvata {b.joint}", "bolt", b.group, place(memo[b.d, b.grip, b.thread, b.head, b.washer][0], b), tol=0.2, ang=0.45, b=tuple(b))


# ---- strength of the loaded joints, class 8.8
# thread area mm2, torque Nm, highest preload N at friction 0.12 (S, the same table as revg/joints.py)
GRIP = {5: (14.2, 5.9, 7200), 6: (20.1, 10.1, 10200), 8: (36.6, 24.6, 18800), 10: (58.0, 48, 29600)}
SCATTER, MU = 1.6, 0.15  # torque wrench, dry steel faces (A)
SHARE = 0.3  # part of the outside pull that the bolt itself feels, high assumption for short bolts (A)
FLAT = 0.8  # countersunk and button heads break earlier, ISO 10642 and ISO 7380 (S)


def spread(points, way, force, moment):
    """Largest pull and largest side force of one bolt in a stiff symmetric pattern. Moment in Nmm about its middle."""
    import numpy as np
    p, n, f, m = np.array(points, float), np.array(way, float), np.array(force, float), np.array(moment, float)
    p -= p.mean(axis=0)
    pull = np.full(len(p), abs(f @ n) / len(p))
    a, b = np.eye(3)[[k for k in range(3) if not n[k]]]
    for u, v in ((a, b), (b, a)):
        arm = np.abs(p @ u)
        if abs(m @ v) > 0:
            assert arm.max() > 1, "this pattern has no lever against the moment"
            pull += abs(m @ v) * arm / (arm**2).sum()
    side = (f - n * (f @ n)) / len(p) + np.cross(n * (m @ n), p) / max((p**2).sum(), 1e-9)
    return float(pull.max()), float(np.linalg.norm(side, axis=1).max())


def loads():
    """One side of the robot, worst case: (joint, note, pull N, side force N, may it slip onto the shank)"""
    N = json.loads((HERE / "data/hesap.json").read_text())["kuvvetler N"]
    at = lambda j, k=1: [b.seat for b in rows if b.joint == j and b.seat[1] * k > 0]
    out = []
    # a roller presses between the flanges, the nearest two bolts take it. A pallet off the middle pushes the rail sideways 28 mm in front of the wall
    # it leans on its outer edge, 24 mm beside the bolts. Three bolts are near enough to help (A). The side force itself goes into the fitted pins
    out.append(("kızak rayı", "palet 50 mm yanda, makara iki cıvataya yakın", N["makara"] / 2 + N["yan pabuç"] * 28 / 24 / 3, 0, False))
    d = [b.seat for b in rows if b.joint == "tahrik ünitesi"]
    push = max(N["çekiş"], 1.3 * N["tahrik teker"] * 0.45)
    out.append(("tahrik ünitesi", "kaymaya kadar fren, teker 289 mm aşağıda", *spread(d, Z, (push, 0, 0), (0, push * 289, 0)), False))
    f = N["yay ve silindir"]
    # the ear hangs on two bolts and leans on its lower edge, spring and ram stand 48 mm beside the plate on average
    out.append(("kol kulağı", "yay ve silindir aşağı iter", f * 48 / 25 / 2, f / 2, False))
    out.append(("yay üstü", "yay ve silindir yukarı iter", f * 32 * 38 / (16**2 + 38**2) / 2, f / 4, False))
    c = N["yan teker"]
    out.append(("yan teker", "tekere yandan 0,3 kat kuvvet", *spread(at("yan teker"), Z, (0, 0.3 * c, 0), (0.3 * c * s.CASTOR["h"], c * s.CASTOR["off"], 0)), False))
    out.append(("yük tekeri aksı", "teker yükü iki uçta", 0, N["yük tekeri aksı ucu"], True))
    w = s.BATTERY["kg"] * s.G * 2 / 4  # A: a bump of 2 g upwards, two bars, two ends
    out.append(("akü tutucu", "akü 2 g ile yukarı sıçrar", w, 0, False))
    r = s.LOAD * 0  # the oil lifts the frame, its weight keeps the joint shut
    out.append(("kaldırma mili", "çatal takılırsa mil tek yöne 1 kN çeker (A)", 1000, r, False))
    return out


def length(b):
    """The bought length: long enough for the washer and 0.9 d of thread, or for the nut."""
    ask = b.grip + b.washer * WASHER[b.d][1] + (min(b.thread, 0.9 * b.d) if b.thread else NUT[b.d][1] + 2)
    if b.head in ("pin", "set"):  # these have to reach the shaft
        ask = b.grip + b.thread
    return min((k for k in (6, 8, 10, 12, 14, 16, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80) if k >= ask - 0.01), default=0)


def check():
    H = json.loads((HERE / "data/hesap.json").read_text())
    life, lifts = H["yorulma oranı"], H["yorulma varsayımı"]["kaldırma sayısı"]
    out, bad = [], []
    for joint, note, pull, side, bears in loads():
        b = next(b for b in rows if b.joint == joint)
        area, nm, top = GRIP[b.d]
        weak = FLAT if b.head in ("flat", "button") else 1
        top, nm = top * weak, nm * weak
        low = top / SCATTER * 0.9  # 10 % is lost when the faces settle (A)
        f = {"açılma": low / max(pull * (1 - SHARE), 1), "akma": 640 * weak / ((0.85 * top + SHARE * pull) / area) if pull else 9.9}
        if side:
            f["kayma"] = max(0, low - pull * (1 - SHARE)) * MU / side
        if side and f["kayma"] < 1.25 and bears:  # allowed only where the cone of the head fits the plate without play
            f["kesme"] = 0.6 * 800 * weak / 1.25 / (side / area)
            f["kesme yorulma"] = 100 * (2e6 / 4e5) ** 0.2 / 1.35 / (side / area * life)
            f.pop("kayma")
        f["yorulma"] = 9.9 if pull < 1 else 50 * (2e6 / (lifts if joint == "kızak rayı" else 1e7)) ** (1 / 3) / 1.35 / (SHARE * pull / area * life)  # EN 1993-1-9 class 50. The rail feels one push per lift, the rest ten million bumps (A)
        f["diş boyu"] = min(length(b) - b.grip - b.washer * WASHER[b.d][1], b.thread) / b.d / 0.9 if b.thread else 9.9  # steel S355 holds an 8.8 bolt over 0.9 d (A). The bought length counts, not the drawn one
        ask = {"açılma": 1.5, "akma": 1.0, "kayma": 1.25, "kesme": 1.5, "kesme yorulma": 1.1, "yorulma": 1.1, "diş boyu": 1.0}
        poor = [k for k, v in f.items() if v < ask[k]]
        out.append({"bağlantı": joint, "durum": note, "cıvata": f"M{b.d}", "adet": sum(q.joint == joint for q in rows), "tork Nm": round(nm, 1), "çekme N": round(pull), "yan N": round(side), "paylar": {k: round(min(v, 9.9), 2) for k, v in f.items()}, "yetmeyen": poor})
        bad += [(joint, k) for k in poor]
        print("YOK" if poor else "OK ", joint, f"M{b.d}", f"çekme {pull:.0f} N, yan {side:.0f} N", out[-1]["paylar"])
    one = 0.7 * H["kuvvetler N"]["yan pabuç"]  # the nearest pin takes 70 % (A)
    f = {"kesme": 0.6 * 650 / 1.25 / (one / 78.5), "kesme yorulma": 100 * (2e6 / lifts) ** 0.2 / 1.35 / (one / 78.5 * life), "ezilme": 355 / (one / (10 * 8))}
    poor = [k for k, a in (("kesme", 1.5), ("kesme yorulma", 1.1), ("ezilme", 1.5)) if f[k] < a]
    out.append({"bağlantı": "kızak rayı pimi", "durum": "yan yükü üç geçme pim taşır, en yakını %70", "cıvata": "pim 10", "adet": 6, "tork Nm": 0, "çekme N": 0, "yan N": round(one), "paylar": {k: round(min(v, 9.9), 2) for k, v in f.items()}, "yetmeyen": poor})
    print("YOK" if poor else "OK ", "kızak rayı pimi", out[-1]["paylar"])
    return out, bad + [("kızak rayı pimi", k) for k in poor]


def screws():
    """Shopping list: how many of each screw, with those of the devices."""
    from collections import Counter
    name = {"cap": "ISO 4762", "hex": "ISO 4017", "button": "ISO 7380", "flat": "ISO 10642", "set": "ISO 4026", "pin": "ISO 8734"}
    import parca
    return Counter(f"{name[b.head]} {'' if b.head == 'pin' else 'M'}{b.d}x{length(b)}" for b in (Bolt(*p["b"]) for p in parca.load() if "b" in p))


if __name__ == "__main__":
    res, bad = check()
    n = screws()
    (HERE / "data/civata.json").write_text(json.dumps({"bağlantılar": res, "vidalar": n, "adet": sum(n.values()), "not": "Elle hesap, sınıf 8.8. Hiçbir cıvata sıkılıp denenmedi."}, ensure_ascii=False, indent=1) + "\n")
    print(sum(n.values()), "cıvata", dict(n))
    print("YETMEYEN:", bad or "yok")
