"""Every cable and hose of SSLift from socket to socket in its real thickness. yol.py finds the way inside the body, the parts that move with the forks and with the steering are laid by hand.
Colours tell the duty: red +48 V, black 0 V, orange motor, yellow safety, blue network, green CAN, purple encoder and USB, brown 24 V, grey small signals.
Outer diameters are usual values of such cables (A), they change a little with the make."""
import hashlib
import json
import math
import os
import pickle
from pathlib import Path

import cadquery as cq
import numpy as np

import spec as s
import yol
import yumusat
from baglanti import AD, BRIDGE, CABLES, PIN
from cizim import Rope, add, bx, cyl, moved, parts, ports, put, tube

HERE = Path(__file__).resolve().parent
STUB = {"rj45": 26, "rj45k": 13, "usb": 24, "usbc": 15, "usbd": 14, "dsubd": 20, "xt30": 22, "dsub": 30, "m12": 30, "m8": 22, "ince": 12, "klemens": 9, "kelepçe": 10, "pabuç": 14, "dirsek": 24, "çatal": 12, "çıkış": 10, "akü": 34}
COLOR = {"48": "k_red", "0": "k_black", "motor": "k_orange", "güvenlik": "k_yellow", "ağ": "k_blue", "can": "k_green", "ölçü": "k_purple", "24": "k_brown", "sinyal": "k_grey", "toprak": "k_green"}
FIXED = {"Kaldırma yüksekliği", "Yürüme motoru", "Yürüme kodlayıcısı", "Yön açısı", "Yön motoru", "Yön kodlayıcısı", "Tahrik freni", "Hız ölçüm tekeri"}  # their last hand laid straight piece may still settle
TRY = os.environ.get("KABLO_TRY")  # file for experiments with the settling alone
# which way the cable leaves the screw it is fixed on; seen along the screw there is steel on the other sides
LUG = {"f1.g": (0, 0, 1), "f1.ç": (1, 0, 0), "ed125.g2": (1, 0, 0), "f2.g": (1, 0, 0), "f2.ç": (-1, 0, 0), "ed125.g": (-1, 0, 0), "ed125.ç": (-1, 0, 0), "k1.g": (0, -1, 0), "k2.ç": (0, -1, 0), "k2.ç2": (1, 0, 0), "f2.ç2": (1, 0, 0), "pompa.-2": (0, 0, 1), "pompa.-3": (0, 1, 0), "k3.g": (-1, 0, 0), "k3.ç": (-1, 0, 0), "k4.g": (-1, 0, 0), "k4.ç": (-1, 0, 0),
       "arka kamera.usb": (-1, 0, 0), "ebx3.moc": (0, 0, 1), "pompa.+": (-1, 0, 0), "pompa.-": (0, -1, 0), **{f"bara{q}.{i}": (0, -1, 0) for q in "+-" for i in range(1, 7)}}
table = []  # name, kind, diameter, from, to, length mm, tightest bend mm


def port(key):
    """The socket a terminal belongs to."""
    return key if key in ports else key.split("/")[0]


def sockets():
    """Gives every cable of the list its two ends. A jacketed cable for terminals ends in a sleeve in front of them (demet), its cores spread from there."""
    wires = {}
    shared = {c["ana"][0].split(":")[1] + ":" + c["ana"][0][-1] for c in CABLES if c["ana"][0] and c["ana"][0].startswith("dal:")}
    for c in CABLES:
        ends = []
        for k in (0, 1):
            side, main = "ab"[k], c["ana"][k]
            if main and main.startswith("dal:"):
                ends.append(main)
                continue
            keys = list(dict.fromkeys(q[k + 1] for q in c["damar"]))
            holes = list(dict.fromkeys(port(q) for q in keys))
            if holes[0] not in ports:  # laid by hand from a part without socket
                ends.append(None)
                continue
            if main is None and len(holes) == 1 and f"{c['ad']}:{side}" not in shared or ports[holes[0]]["kind"] not in ("klemens", "çatal"):
                ends.append(main or holes[0])
                continue
            at, way = [np.array(ports[h]["p"], float) for h in holes], ports[holes[0]]["d"]
            mid = np.array(ports[main]["p"]) if main else np.mean(at, axis=0)
            far = max(math.dist(a, mid) for a in at)
            name = f"{holes[0].split('.')[0]}.demet {c['ad']} {side}"
            ports[name] = {"p": tuple(mid), "d": way, "kind": "demet", "g": ports[holes[0]]["g"], "uzak": float(np.clip(19 + 0.55 * far, 22, 24 if way[2] > 0.9 and at[0][2] > 240 else 44)), "uç": [(q[0], port(q[k + 1])) for q in c["damar"]]}
            ends.append(name)
        wires[c["ad"]] = (c["tür"], c["çap"], *ends)
    for c in CABLES:  # single cores that leave another cable where its jacket ends
        if (c["ana"][0] or "").startswith("dal:"):
            _, of, side = c["ana"][0].split(":")
            q = ports[wires[of][2 if side == "a" else 3]]
            d = np.array(q["d"], float)
            down = (1, 0, 0) if abs(d[2]) > 0.9 else (0, 0, -1) if d[0] > 0.9 else (0, -1, 0)
            ports[c["ana"][0]] = {"p": tuple(np.array(q["p"]) + d * (q.get("uzak", 13) + 1) + np.multiply(down, wires[of][1] * 0.3)), "d": down, "kind": "dal", "g": "Base"}
    return wires


SHADE = {"kahverengi": "k_brown", "beyaz": "white", "mavi": "k_blue", "siyah": "k_black", "gri": "k_grey", "pembe": "k_pink", "mor": "k_purple", "yeşil": "k_green", "sarı": "k_yellow", "sarı/yeşil": "k_green", "kırmızı": "k_red", "turuncu": "k_orange", "gri/pembe": "k_grey", "kırmızı/mavi": "k_red"}


def fan(name, key):
    """The cores between the sleeve and their terminals: colour, line."""
    q, out = ports[key], []
    way, p = np.array(q["d"], float), np.array(q["p"], float)
    side = np.cross(way, (0.3, 0.5, 0.81))
    side /= np.linalg.norm(side)
    wide = WIRE[name][1]
    order = {}
    for i, (color, hole) in enumerate(q["uç"]):
        at = np.array(ports[hole]["p"], float) + side * 0.9 * order.setdefault(hole, 0)
        order[hole] += 1
        c = 2 * math.pi * i / len(q["uç"])
        off = wide * 0.24 * (side * math.cos(c) + np.cross(way, side) * math.sin(c))
        out.append((color, hole, yol.even(curve([at + way * 1, at + way * 8, p + way * (q["uzak"] - 5) + off, p + way * (q["uzak"] + 1) + off], 7), 1.5)))
    return out


def cores():
    """Draws the cores at the terminals and the short wires between neighbours."""
    tip = lambda uid, key, h: put("kablo ucu", "white", "Base", cyl(1.25, (0, 0, 4), 3, "Z").val().moved(cq.Location(cq.Plane(origin=tuple(ports[key]["p"]), xDir=(0, 0, 1) if abs(ports[key]["d"][2]) < 0.9 else (1, 0, 0), normal=tuple(ports[key]["d"])))), 0.001, u=uid, e=1, **h)
    for name, w in WIRE.items():
        for e in w[2:]:
            if e and ports[e]["kind"] == "demet":
                thick = 3.4 if name == "Yürüme motoru" else 1.7
                for color, hole, line in fan(name, e):
                    put("damar", SHADE.get(color, "k_black" if name.endswith("motoru") else "white"), "Base", Rope(line, thick), 0.001, u=hole.split(".")[0], e=1, h=name)
                    tip(hole.split(".")[0], hole, {"h": name})
    for a, b, _ in BRIDGE:
        if a not in ports or b not in ports:
            continue  # joined inside the plugs of the computer, listed in the guide and not drawn
        p, q, way, back = np.array(ports[a]["p"], float), np.array(ports[b]["p"], float), np.array(ports[a]["d"], float), np.array(ports[b]["d"], float)
        side = np.cross(way, (q - p) / np.linalg.norm(q - p)) * 1.2  # beside the wire that is already in the hole
        put("damar", "k_blue" if a.split(".")[1] in ("A2", "V-", "2", "x3-2", "4", "5D") else "k_brown", "Base", Rope(yol.even(curve([p + side + way, p + side + way * 7.5, q + side + back * 7.5, q + side + back], 5), 1.5), 1.7), 0.001, u=a.split(".")[0], e=1)


def plug(uid, kind, p, d, dia, way=None, name="", long=0):
    """Connector on the end of a cable. Returns where the cable leaves it, its first point and its direction.
    A lug lies flat on its screw: d is the screw, way the cable."""
    if kind == "dal":
        return tuple(a + b * 5 for a, b in zip(p, d)), p, d
    n = 30 if kind == "dsubk" else STUB[kind] if kind != "demet" else long + 7
    if kind == "pabuç":
        p, d, screw = tuple(a + b * dia * 0.4 for a, b in zip(p, d)), way, d
    elif kind == "usbd":  # angled plug: the buzzer stands in front of the socket
        put("fiş", "black", "Base", cq.Workplane().box(6.5, 11.5, 12).translate((0, 0, 6.4)).val().moved(cq.Location(cq.Plane(origin=p, xDir=(0, 0, 1), normal=d))), 0.004, u=uid, e=1, h=name)
        p, d = tuple(a + b * 8 for a, b in zip(p, d)), way
    elif kind == "dsubd":  # hood with the cable out of its side: the motor wires pass right in front of it
        at = cq.Location(cq.Plane(origin=p, xDir=(0, 0, 1), normal=d))
        for mat, w in (("steel", cq.Workplane().box(20, 9, 4.6).translate((0, 0, 2.7))), ("graphite", cq.Workplane().box(28, 12.5, 14).translate((0, 0, 12)))):
            put("fiş", mat, "Base", w.val().moved(at), 0.01, u=uid, e=1, h=name)
        p, d = tuple(a + b * 12 for a, b in zip(p, d)), way
    elif kind == "dirsek":  # the tube of an angled lug stands beside the screw
        put("kablo ucu", "copper", "Base", bx((-1.6, 0), (-5, 5), (-13, 6)).val().moved(cq.Location(cq.Plane(origin=p, xDir=tuple(-v for v in d), normal=(0, 0, 1)))), 0.004, u=uid, e=1, h=name)
        p = (p[0], p[1], p[2] - 9)
    side = screw if kind == "pabuç" else (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
    at = cq.Location(cq.Plane(origin=p, xDir=side, normal=d))
    box = lambda w, h, a, b: cq.Workplane().box(w, h, b - a).translate((0, 0, (a + b) / 2))
    rod = lambda r, a, b: cyl(r, (0, 0, (a + b) / 2), (b - a) / 2, "Z")
    r = dia / 2
    solids = {
        "rj45": lambda: [("glass", box(8, 11.6, 0.6, 11)), ("black", box(9.5, 12.4, 11, n - 2))],
        "rj45k": lambda: [("glass", box(8, 11.6, 0.6, 5)), ("black", box(11, 13, 5, n))],
        "usb": lambda: [("steel", box(4.4, 12, 0.6, 7)), ("black", box(7.4, 15, 7, n))],
        "usbc": lambda: [("black", box(6.5, 11.5, 0.4, n))],
        "usbd": lambda: [("black", box(6.5, 8, 4, n - 4)), ("black", rod(r + 1, n - 4, n))],
        "dsubd": lambda: [("black", rod(r + 1.2, 12, n))],
        "xt30": lambda: [("yellow", box(6, 12.5, 0.4, n - 4))],
        "dsub": lambda: [("steel", box(9, 20, 0.4, 5)), ("graphite", box(12.5, 26, 5, n - 2))],
        "dsubk": lambda: [("steel", box(18.5, 7.6, 0.4, 5)), ("graphite", box(24, 9.6, 5, n - 2))],  # stands upright, narrower than its module
        "demet": lambda: [("black", rod(r + 0.35, n - 7, n))],
        "m12": lambda: [("chrome", rod(7.2, 0.3, 14)), ("black", rod(6.4, 14, n - 1))],
        "m8": lambda: [("chrome", rod(4.8, 0.3, 9)), ("black", rod(4.4, 9, n - 1))],
        "ince": lambda: [("white", box(4.4, 6.5, 0.3, 8))],
        "klemens": lambda: [("white", rod(min(r, 1.7), -3, 3)), ("black", rod(min(r, 1.7) * 0.8, 3, n))] if dia < 6.5 else [("copper", rod(r * 0.6, -1, 4))],
        "kelepçe": lambda: [("steel", rod(r + 2.2, 0.2, 7))],
        "dirsek": lambda: [("copper", rod(r * 0.8, 1.6, n))],
        "pabuç": lambda: [("copper", box(1.6, 2 * r + 3 if dia < 6 else 11, -5.5, 9).translate((0.8 - r * 0.8, 0, 0))), ("copper", rod(r * 0.8, 7, n))],
        "çatal": lambda: [("brass", box(1.6, 6.6, 0.5, 9))],
        "çıkış": lambda: [("black", rod(r + 1.6, 0.2, 6))],
        "akü": lambda: [("graphite", rod(12.5, 0.3, 24)), ("black", rod(r + 2.5, 24, n - 1))],
    }[kind]()
    for mat, w in solids:
        put("fiş" if kind not in ("pabuç", "dirsek", "klemens", "çatal") else "kablo ucu", mat, "Base", w.val().moved(at), 0.004, u=uid, e=1, ang=0.5, h=name)
    return tuple(a + b * n for a, b in zip(p, d)), p, d


def bend(points, r):
    """Round corners. Returns the wire and the tightest bend. Neighbouring bends share the leg between them."""
    p = [cq.Vector(*[float(v) for v in q]) for q in points]
    p = [p[0]] + [b for a, b in zip(p, p[1:]) if (b - a).Length > 0.05]
    edges, last, tight = [], p[0], None
    for k, (a, b, c) in enumerate(zip(p, p[1:], p[2:])):
        u, v = (a - b).normalized(), (c - b).normalized()
        half = math.acos(max(-1, min(1, u.dot(v)))) / 2
        if half > math.pi / 2 - 4e-3:
            edges.append(cq.Edge.makeLine(last, b))
            last = b
            continue
        room = ((a - b).Length * (0.98 if k == 0 else 0.49), (c - b).Length * (0.98 if k == len(p) - 3 else 0.49))
        cut = min(r / math.tan(half), *room)
        rad, mid = cut * math.tan(half), (u + v).normalized()
        tight = min(tight or 1e9, rad)
        start, end = b + u * cut, b + v * cut
        if (start - last).Length > 1e-3:
            edges.append(cq.Edge.makeLine(last, start))
        edges.append(cq.Edge.makeThreePointArc(start, b + mid * (rad / math.sin(half) - rad), end))
        last = end
    if (p[-1] - last).Length > 1e-3:
        edges.append(cq.Edge.makeLine(last, p[-1]))
    return cq.Wire.assembleEdges(edges), tight


def curve(points, r):
    """Points along a line with round corners."""
    wire, _ = bend(points, r)
    out = []
    for e in wire.Edges():
        n = 2 if e.geomType() == "LINE" else 9
        q = [e.positionAt(k / (n - 1)).toTuple() for k in range(n)]
        if out and math.dist(out[-1], q[0]) > math.dist(out[-1], q[-1]):
            q = q[::-1]
        out += q
    if math.dist(out[0], points[0]) > math.dist(out[-1], points[0]):
        out = out[::-1]
    return yol.even(out)


def told(name):
    """What the label of a cable says: both devices and their terminals."""
    c = next((c for c in CABLES if c["ad"] == name), None)
    if c is None:
        return name, "", ""
    one = lambda k: AD[c["damar"][0][k].split(".")[0]] + ", " + (PIN[c["damar"][0][k]]["ad"] if len({q[k] for q in c["damar"]}) == 1 else f"{len(c['damar'])} damar")
    return c["ad"], one(1), one(2)


def draw(name, kind, d, line, group="Base", also=None, mat=None, u="kablolar"):
    q, of = Rope(line, d), name.removesuffix(", dönen uç")
    _, a, b = told(of)
    long, tight = q.Length(), q.tight()
    grams = 22 * d**2 / 10 if kind != "hidrolik" else 330  # A: grams per metre
    more = {"w": Rope(also, d)} if also is not None else {}
    put(name, mat or COLOR[kind], group, q, long / 1000 * grams / 1000, u=u, e=1, c=f"{name}: {a} → {b}. {d:g} mm, {long / 1000:.2f} m".replace(".", ",") if a else name, h=of, **more)
    table.append((name, kind, d, a, b, round(long), round(tight, 1) if tight else None))


WIRE = {}  # name: kind, diameter, first socket, second socket
HAND = ("çatal ucu sensörü", "Palet kamerası", "Kızak ışığı", "Kaldırma yüksekliği", "Yürüme motoru", "Yürüme kodlayıcısı", "Yön açısı", "Yön motoru", "Yön kodlayıcısı", "Tahrik freni", "Hız ölçüm tekeri", "acil stop", "Başlatma düğmesi", "Işık çizgisi", "Sesli uyarı")  # laid by hand below


def bodies(rise_steps=(0, 40, 80, s.RISE)):
    """Everything a cable must keep clear of, at rest and wherever it moves."""
    solid, device = [], []
    for p in parts:
        if p["g"] == "pallet" or p["n"] in ("yazı",) or p["g"] in ("Steer", "CasL", "CasR"):
            continue
        b = p["s"].BoundingBox()
        if b.xmax < 590:
            continue
        if p["g"] in ("Lift", "LevR", "Rod", "Slot"):
            for k in rise_steps:
                solid.append(yol.triangles(moved(p, k)))
        elif p["g"] == "Arm":
            for a in (-0.9, 0, 0.9):
                solid.append(yol.triangles(p["s"].rotate(cq.Vector(s.PRESS["pivot"], 0, 283), cq.Vector(s.PRESS["pivot"], 1, 283), a * 2)))
        else:
            t = yol.triangles(p["s"])
            solid.append(t)
            if p.get("e") and p["g"] == "Base":
                device.append(t)
    x = s.DRIVE["x"]
    solid.append(yol.triangles(cyl(177, (x, 0, 125), 122, "Z").val(), 4))
    for q in (1, -1):
        solid.append(yol.triangles(cyl(s.CASTOR["off"] + 55, (s.CASTOR["x"], q * s.CASTOR["y"], 60), 62, "Z").val(), 4))
    for (cx, cy, _), y0 in zip(s.EYES, (1, -1, 0)):  # the light of the scanners must stay free along both sides and the back
        pass
    return solid, device


def light(X, Y, Z):
    """False where a cable would stand in the light of a scanner or outside the covers."""
    beam = (Z > 124) & (Z < 178)
    side = (np.abs(Y) > np.where(X < 1092, 326, 347)) & (X > 780)
    back = X > 1424
    for cx, cy, _ in s.EYES:
        side |= (X - cx) ** 2 + (Y - cy) ** 2 < 62**2
    dx, dy = np.abs(X - (s.X0 + s.X1) / 2) - ((s.X1 - s.X0) / 2 - 105), np.abs(Y) - (s.W / 2 - 105)
    inset = 7 + 0.07 * np.abs(Z - 155)  # the covers lean inwards by 4 degrees
    inside = np.where((dx > 0) & (dy > 0), np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)), np.maximum(dx, dy)) < 105 - inset
    return ~(beam & (side | back)) & (Z < 313) & inside & (X > 717)


LANE = {"kamera": (-80.5, 100, -124), "sağ uç": (-72.5, 92, -132), "ışık": (-67.3, 84.5, -140), "sol uç": (74.5, 92, 131)}


def lift_loop(lane, low):
    """Loop between the fork carriage and the fixed front wall, at rest and at full lift. The cable climbs with the carriage, turns over and hangs down again."""
    y, z0, yh = LANE[lane]
    out = []
    for up in (0, s.RISE):
        top = 164.5 + up / 2
        out.append([*[(a, b, c + up) for a, b, c in low], (655, y, top + 22), (699, y, top + 22), (699, y, z0), (699, yh, z0), (724, yh, z0)])
    return out


def build():
    solid, device = bodies()
    # the ways only change when something that is drawn before them changes
    code = b"".join((HERE / f).read_bytes() for f in ("spec.py", "cizim.py", "model.py", "civata.py", "cihaz.py", "yol.py")) + (HERE / "kablo.py").read_bytes().split(b"    # SETTLE")[0] + repr([(c["ad"], c["tür"], c["çap"], [q[:3] for q in c["damar"]], c["ana"]) for c in CABLES]).encode()
    key, store = hashlib.sha1(code).hexdigest(), HERE / "is/yol.json"
    known = json.loads(store.read_text()) if store.exists() else {}
    known = known["yol"] if known.get("key") == key else {}
    fresh = {}
    # second lugs on one screw and second wires in one terminal
    for new, old, shift in (("k2.ç2", "k2.ç", (0, 0, 1.7)), ("f3.ç3b", "f3.ç3", (4, 0, 0)), ("f2.ç2", "f2.ç", (0, -1.7, 0)), ("ed125.g2", "ed125.g", (0, 1.7, 0)), ("pompa.-2", "pompa.-", (1.7, 0, 0)), ("pompa.-3", "pompa.-", (3.4, 0, 0))):
        ports[new] = {**ports[old], "p": tuple(a + b for a, b in zip(ports[old]["p"], shift))}
    # the clamp that splits the 48 V of the lowering valve and of the pump relay stands on the block of the hydraulic unit
    for i, y in ((1, 341), (3, 335.5), (2, 330)):
        ports[f"pompa.ek{i}"] = {"p": (1242.6, y, 137), "d": (1.0, 0.0, 0.0), "kind": "çıkış", "g": "Base"}
    split = next(c["ad"] for c in CABLES if any("pompa.ek1" in q[1:3] for q in c["damar"]))
    put("fiş", "white", "Base", bx((1224, 1242.4), (326.2, 344.8), (132.6, 141)), 0.004, u="pompa", e=1, h=split)
    put("fiş", "k_orange", "Base", add(*[bx((1226, 1238), (y - 2.2, y + 2.2), (141, 142.4)) for y in (330, 335.5, 341)]), 0.001, u="pompa", e=1, h=split)
    WIRE.update(sockets())

    # hydraulics: steel pipe from the cylinder, then a hose to the pump
    pipe = [(668, 30, 82), (668, 78, 82), (735, 78, 82), (735, 214, 82), (806, 214, 82), (846, 214, 143), (880, 214, 143)]
    draw("Yağ borusu", "hidrolik", 10, curve(pipe, 17), mat="steel", u="hortum")
    hose = [(884, 214, 143), (1012, 214, 143), (1050, 232, 143), (1110, 232, 143), (1190, 238, 81), (1231, 238, 81)]
    draw("Yağ hortumu", "hidrolik", 14, curve(hose, 70), mat="rubber", u="hortum")
    put("hortum rakoru", "steel", "Base", tube(9.5, 5.1, (874, 214, 143), 9, "X").union(tube(9.5, 7.05, (889, 214, 143), 6, "X")).union(cyl(11, (1231, 251, 81), 12.8).cut(cyl(7.2, (1231, 238, 81), 30, "X"))), 0.2, u="hortum", e=1)
    put("hortum kopma vanası", "steel", "Base", cyl(8.5, (668, 41, 82), 6.5).cut(cyl(5.1, (668, 41, 82), 9)), 0.05, u="kopma", e=1)
    line = [q for q in yol.dense(pipe)] + [q for q in yol.dense(hose)]

    space = yol.Space(solid, device, light)
    space.laid_line(yol.dense(pipe), 6)
    space.laid_line(yol.dense(hose), 8)
    space.laid_line(yol.dense([(862, 214, 143), (898, 214, 143)]), 13)  # its fitting

    # cables of the lift frame, laid by hand
    flex = []
    for q, lane, name in ((1, "sol uç", "Sol çatal ucu"), (-1, "sağ uç", "Sağ çatal ucu")):
        c = q * s.MID
        y = LANE[lane][0]
        low = [(-517, c - 8, 53), (-517, c - 8, 64.5), (-500, c - 20, 64.5), (-446, c - 20, 64.5), (-422, c - 43.6, 63.5), (-225, c - 43.6, 63.5), (-170, c, 66), (520, c, 66), (556, c, 70.8), (655, c, 70.8), (655, y, 70.8)]
        flex.append((name + " sensörü", "can", 4.8, lift_loop(lane, low), 14, WIRE[name + " sensörü"][3], LANE[lane]))
    y = LANE["kamera"][0]
    out, *_ = plug("palet kamerası", "usbc", ports["palet kamerası.usb"]["p"], ports["palet kamerası.usb"]["d"], 5, name="Palet kamerası")
    for p in parts[-1:]:
        p["g"] = "Lift"
    flex.append(("Palet kamerası", "ölçü", 5, lift_loop("kamera", [ports["palet kamerası.usb"]["p"][:1] + (-76.5, 109.9), (622, y, 109.9), (655, y, 109.9)]), 9, "bilgisayar.usb2", LANE["kamera"]))
    y = LANE["ışık"][0]
    flex.append(("Kızak ışığı", "sinyal", 3.4, lift_loop("ışık", [(616.8, y, 235), (616.8, y, 117.5), (655, y, 117.5)]), 9, WIRE["Kızak ışığı"][3], LANE["ışık"]))
    flex.append(("Kaldırma yüksekliği", "sinyal", 4, [[ports["çizgi.uç"]["p"], (694.5, 145, 85.5), (724, 145, 85.5)]] * 2, 13, WIRE["Kaldırma yüksekliği"][3], (0, 85.5, 145)))
    for f in flex:
        space.laid_line(yol.dense(f[3][0][-4:]), f[2] / 2)
    put("ölçüm teli", "steel", "Flex", cyl(0.5, (688.5, 133, 195.5), 30.5, "Z"), 0.001, u="çizgi", e=1, w=cyl(0.5, (688.5, 133, 253), 88, "Z").val())

    # cables of the turning drive: up through the hole of the ring, over the drive arm and out through the notch in the right side plate
    turn = [("Yürüme motoru", "motor", 10, "tahrik.motor", WIRE["Yürüme motoru"][3], -23, 45), ("Yürüme kodlayıcısı", "ölçü", 7, "tahrik.kodlayıcı", "ebx3.giriş", -12.5, 46), ("Yön açısı", "can", 6, "ahm36.fiş", "fd144.x1b", -4, 47),
            ("Yön motoru", "motor", 7, "tahrik.yön güç", WIRE["Yön motoru"][3], 43, -27), ("Yön kodlayıcısı", "ölçü", 6, "tahrik.yön kodlayıcı", "fd124.x4", 47, -18), ("Tahrik freni", "güvenlik", 5, "tahrik.fren", WIRE["Tahrik freni"][3], 49, -9), ("Hız ölçüm tekeri", "ölçü", 5, "dbv50.kablo", "moc.enc2", 50, 2)]
    X0 = s.DRIVE["x"]
    out = {43: 5, 47: 13, 49: 20, 50: 26.5}  # where they cross the side plate, side by side
    for name, kind, d, a, b, dx, dy in turn:
        ex = out.get(dx, dx)
        flex.append((name, kind, d, [[(X0 + dx, dy, 262), (X0 + dx, dy, 300), (X0 + ex, -150, 300), (X0 + ex, -196, 300)]] * 2, 32, b, None))
        space.laid_line(yol.dense([(X0 + dx, dy, 300), (X0 + ex, -150, 300), (X0 + ex, -196, 300)]), d / 2)

    def route(name, d, a, da, b, db):
        if name in known:
            pts = [tuple(p) for p in known[name]]
        else:
            pts = space.route(np.array(a), da, np.array(b), db, d, name)
            if pts is None:
                print("YOL YOK:", name)
                pts = [a, b]
        fresh[name] = [[round(float(v), 2) for v in p] for p in pts]
        space.laid_line(yol.dense(pts), d / 2)
        return pts

    jobs = []
    for name, (kind, d, a, b) in WIRE.items():
        if name.startswith("Acil stop ve") or not name.endswith(HAND):
            jobs.append((name, kind, d, a, b, None))
    first = 6
    jobs[first:first] = [(f[0], f[1], f[2], f[3], f[5], f) for f in flex]
    # plugs first, so that no cable is laid through the plug of another
    leave, enter, way = {}, {}, {}
    for name, kind, d, a, b, f in jobs:
        for e in ((a, b) if f is None else (b,)):
            q = ports[e]
            leave[name, e], enter[name, e], way[name, e] = plug(e.split(".")[0], q["kind"], q["p"], q["d"], d, LUG.get(e), name, q.get("uzak", 0))
            if q["kind"] == "demet":
                for _, _, line_ in fan(name, e):
                    space.laid_line(line_[4:-3], 0.85)
            low = np.subtract(enter[name, e], np.multiply(way[name, e], 14 if q["kind"] == "dsubd" else 0))  # the hood of an angled plug also stands on the other side
            space.plug_line(yol.dense([low, leave[name, e]]), max(d / 2, {"rj45": 6, "usb": 6, "dsub": 13, "dsubk": 11, "dsubd": 9, "m12": 7, "akü": 19, "xt30": 6}.get(q["kind"], d / 2)))
    space.reserve([(leave[k], way[k]) for k in leave])
    lines = {}
    for name, kind, d, a, b, f in jobs:
        db, eb = way[name, b], leave[name, b]
        # the last three points (3 mm apart) that stay straight, up to the point `end`
        straight = lambda start, end: np.array(end) - np.outer((2, 1, 0), 3 * np.subtract(end, start) / math.dist(start, end))
        inside = lambda e: straight(enter[name, e], leave[name, e])
        if f is None:
            mid = route(name, d, leave[name, a], way[name, a], eb, db)
            head = inside(a)
        else:
            rest = f[3][0]
            da = tuple(np.sign(round(q - p, 3)) for p, q in zip(rest[-2], rest[-1]))
            mid = route(name, d, rest[-1], da, eb, db)
            if name in FIXED:  # only its first upright piece is held
                k = np.add(rest[0], np.subtract(rest[1], rest[0]) * 6 / math.dist(rest[0], rest[1]))
                head, mid = straight(rest[0], k), [k, *rest[1:], *mid]
            else:
                head = straight(rest[-2], rest[-1])
        lines[name] = [head, yol.even(mid)[1:-1], inside(b)[::-1]]
    # SETTLE: from here on nothing changes the ways found above
    steel, width = yumusat.Steel(space.field()), {j[0]: j[2] for j in jobs}
    still = [np.array(line)] + [yol.even([np.subtract(enter[n, e], np.multiply(way[n, e], 13 if ports[e]["kind"] == "dsubd" else 0)), leave[n, e]]) for n, e in leave]
    thick = {"demet": 5.0, "dal": 1.2, "dsubk": 11, "dsub": 14, "dsubd": 9, "rj45": 8.5, "rj45k": 8.5, "usb": 8, "usbc": 6, "usbd": 6, "xt30": 6.5, "akü": 17, "m12": 7.5, "pabuç": 4.5, "dirsek": 5, "kelepçe": 5, "çıkış": 4, "çatal": 3.5, "ince": 3.5, "klemens": 3.0}
    fans = []
    size = [np.array([11.5 if 862 < q[0] < 898 else 7.0 for q in line])] + [np.full(len(q), float(thick[ports[e]["kind"]])) for (n, e), q in zip(leave, still[1:])]
    for (n, e), key_ in [(k, k[1]) for k in leave if ports[k[1]]["kind"] == "demet"]:  # the cores in front of the terminals
        for _, _, line_ in fan(n, e):
            still.append(line_[:-3:2]), size.append(np.full(len(line_[:-3:2]), 2.2))  # more than a core is thick, so that nothing is pressed in between them
            fans.append(np.full(len(line_[:-3:2]), n))
    # the cables under the cover come later, their first piece keeps its place
    for e in ("stop sağ.uç", "stop sol.uç", "reset.uç", "buzzer.uç"):
        still.append(np.array(ports[e]["p"]) + np.outer(np.arange(0, 34, 3), np.divide(ports[e]["d"], np.linalg.norm(ports[e]["d"]))))
        size.append(np.full(12, 6.0))
    lane = yol.even([(1405, -330, 285), (1390, -318, 307), (1384, -285, 309), (1386, -60, 309), (1411, -30, 301), (1445, 4, 266)])
    still.append(lane), size.append(np.full(len(lane), 3.0))  # the cable of the right stop button lies here, right under the cover
    still.append(np.linspace((1465, 42, 216), (1457, 22, 278), 12)), size.append(np.full(12, 4.5))  # the right stop button comes down here
    owner = np.array([""] * len(line) + [n for (n, e), q in zip(leave, still[1:]) for _ in q] + [n for f in fans for n in f] + [""] * (60 + len(lane)))
    still, size = np.vstack(still), np.concatenate(size)
    for q in lines.values():
        if len(q[1]) > 12:
            q[1] = yumusat.ahead(q[0][-1], q[0][-1] - q[0][0], q[1], 6, steel)
            q[1] = yumusat.ahead(q[2][0], q[2][0] - q[2][-1], q[1][::-1], 6, steel)[::-1]
    for name, _, d, *_ in jobs:  # the way was searched in steps, one cable after the other, so some make a detour that is not needed any more
        other = [n for n in lines if n != name]
        P = np.vstack([still[owner != name], *[lines[n][1] for n in other if len(lines[n][1])]])
        R = np.concatenate([size[owner != name], *[np.full(len(lines[n][1]), width[n] / 2) for n in other if len(lines[n][1])]])
        before = len(lines[name][1])
        lines[name][1] = yumusat.shorten(lines[name][1], d, steel, yumusat.cKDTree(P), R)
        if len(lines[name][1]) < before - 8:
            print("kısaldı:", name, 3 * (before - len(lines[name][1])), "mm")
    if TRY:
        pickle.dump((lines, width, still, size, owner, space.field()), open(TRY, "wb"))
    most = {n: len(q[1]) + 40 for n, q in lines.items()}
    for turn_ in range(18):
        for name, _, d, a, b, f in jobs:
            soft = turn_ > 8  # at the end only the last touches between cables are pushed apart
            if 3 < turn_ < 9:  # only those that are still bent too much
                if yumusat.radius(np.vstack(lines[name])).min() > 3.6 * d:
                    continue
                most[name] = len(lines[name][1]) + 15
            other = [n for n in lines if n != name]
            keep = owner != name
            P = np.vstack([still[keep], *[lines[n][1] for n in other]])
            R = np.concatenate([size[keep], *[np.full(len(lines[n][1]), width[n] / 2) for n in other]])
            head, mid, tail = lines[name]
            whole = np.vstack((head, mid, tail))
            m = ((P > whole.min(0) - 30) & (P < whole.max(0) + 30)).all(1)
            tree = yumusat.cKDTree(P[m]) if m.any() else None
            if turn_ > 11:
                lines[name][1] = yumusat.ease(head, mid, tail, d, steel, tree, R[m], ((0, 3, -3), (2, 7, -6))[turn_ % 2])
                continue
            lines[name][1] = yumusat.settle(head, mid, tail, d, steel, tree, R[m], most=most[name], rounds=30 if soft else 70, soft=soft)
    lines = {n: np.vstack(q) for n, q in lines.items()}
    squeezed(lines, width, steel, still, size, owner)
    for name, kind, d, a, b, f in jobs:
        q = lines[name]
        if f is None:
            draw(name, kind, d, q)
            continue
        if name in FIXED:
            draw(name, kind, d, q)
            continue
        first = [curve(v, f[4]) for v in f[3]]
        # the part on the fork carriage only rises; from where the two shapes part, the loop changes
        walk = [np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=1)))) for v in first]
        at = lambda i, q: np.column_stack([np.interp(q, walk[i], first[i][:, k]) for k in range(3)])
        q_ = np.arange(0, min(w[-1] for w in walk), 3.0)
        apart = np.abs(at(0, q_) + (0, 0, s.RISE) - at(1, q_)).max(1) > 0.4
        same = q_[: int(apart.argmax())]
        m = int(round((max(w[-1] for w in walk) - same[-1]) / 3))
        first = [np.vstack((at(i, same), at(i, np.linspace(same[-1], walk[i][-1], m + 1)[1:]))) for i in (0, 1)]
        one, two = [np.vstack((v[:-3], q)) for v in first]
        draw(name, kind, d, one, "Flex", two)
    cores()
    steer(turn, X0)
    skin(steel, [(q, width[n] / 2) for n, q in lines.items()])
    store.parent.mkdir(exist_ok=True)
    store.write_text(json.dumps({"key": key, "yol": fresh}))
    (HERE / "data/kablo.json").write_text("[\n" + ",\n".join(json.dumps(dict(zip(("ad", "tür", "çap mm", "nereden", "nereye", "boy mm", "en dar dönüş mm"), t)), ensure_ascii=False) for t in table) + "\n]\n")


def squeezed(lines, width, steel, still, size, owner):
    """Prints where a cable is bent too tightly or touches something, and what is next to it."""
    for name, p in lines.items():
        d, a, b, c = width[name], p[:-4], p[2:-2], p[4:]
        u, v, w = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a))
        bend_ = u * v * w / 2 / np.maximum(np.linalg.norm(np.cross(b - a, c - a), axis=1), 1e-9)
        i = int(bend_.argmin())
        free, _ = steel(p[3:-3])
        P = np.vstack([still[owner != name], *[q for n, q in lines.items() if n != name]])
        R = np.concatenate([size[owner != name], *[np.full(len(q), width[n] / 2) for n, q in lines.items() if n != name]])
        N = np.concatenate([owner[owner != name] + "*", *[np.full(len(q), n) for n, q in lines.items() if n != name]])
        gap = np.linalg.norm(P - b[i], axis=1) - R - d / 2
        cross = [(np.linalg.norm(P - q, axis=1) - R - d / 2) for q in p[3:-3:2]]
        worst = min(cross, key=lambda x: x.min())
        text = ""
        if bend_[i] < 3 * d:
            text += f" dönüş {bend_[i]:.1f} (çap {d:g}) nokta {i + 2}/{len(p)} {b[i].round().astype(int).tolist()} çelik {steel(b[i:i + 1])[0][0] - d / 2:.1f} kablo {gap.min():.1f} {N[gap.argmin()]}"
        if free.min() < d / 2 - 1.5:
            k = int(free.argmin())
            text += f" | çeliğe giriyor {d / 2 - free[k]:.1f} {p[k + 3].round().astype(int).tolist()}"
        if worst.min() < -0.8:
            text += f" | kabloya giriyor {-worst.min():.1f} {N[worst.argmin()]} {P[worst.argmin()].round().astype(int).tolist()}"
        if text:
            print(name + ":" + text)


def steer(turn, X0):
    """The piece of each cable that turns with the drive wheel."""
    turning = {}
    for name, kind, d, a, b, dx, dy in turn:
        p, w = ports[a]["p"], ports[a]["d"]
        start = tuple(x + 8 * y for x, y in zip(p, w))
        pts = [p, start]
        if a == "tahrik.motor":
            pts += [(X0 - 15, 100, 205), (X0 - 23, 60, 221), (X0 - 23, 45, 238)]
        elif a == "tahrik.kodlayıcı":
            pts += [(X0 + 16, 99, 196), (X0 - 2, 70, 216), (X0 - 12.5, 47, 228), (X0 - 12.5, 46, 242)]
        elif a == "ahm36.fiş":
            pts = [p, *[tuple(x + k * y for x, y in zip(p, w)) for k in (34,)], (X0 - 30, 62, 208), (X0 - 4, 48, 224), (X0 - 4, 47, 240)]
        elif a == "tahrik.yön güç":
            pts += [(X0 + 58, -76, 84), (X0 + 58, -72, 190), (X0 + 47, -31, 226), (X0 + 43, -27, 242)]
        elif a == "tahrik.yön kodlayıcı":
            pts += [(X0 + 74, -58, 84), (X0 + 66, -55, 200), (X0 + 50, -21, 226), (X0 + 47, -18, 242)]
        elif a == "tahrik.fren":
            pts += [(X0 + 48, -84, 156), (X0 + 53, -68, 200), (X0 + 52, -13, 224), (X0 + 49, -9, 242)]
        else:
            pts += [(X0 + 137, 64, 105), (X0 + 100, 66, 170), (X0 + 72, 45, 215), (X0 + 53, 8, 228), (X0 + 50, 2, 244)]
        pts.append((X0 + dx, dy, 262))
        line = yol.even(curve(pts, 4 * d))
        turning[name] = [line[:3], line[3:-3], line[-3:], kind, d]
    around = yumusat.Steel(yol.clear([yol.triangles(p["s"]) for p in parts if p["g"] in ("Steer", "Arm") and not isinstance(p["s"], Rope)]))
    for soft in (False, False, False, True, True):
        for name, (head, mid, tail, kind, d) in turning.items():
            others = [n for n in turning if n != name]
            P = np.vstack([np.vstack(turning[n][:3]) for n in others])
            R = np.concatenate([np.full(sum(map(len, turning[n][:3])), turning[n][4] / 2) for n in others])
            turning[name][1] = yumusat.settle(head, mid, tail, d, around, yumusat.cKDTree(P), R, soft=soft)
    for name, (*q, kind, d) in turning.items():
        draw(name + ", dönen uç", kind, d, np.vstack(q), "Steer")


def skin(steel, below):
    """Cables under the top cover. They come off with it: one plug at the back joins them to the robot."""
    U = 307.0
    jobs = [("Sağ acil stop", "güvenlik", 5, "stop sağ.uç", "kapak fişi.üst1", [(1392, -325, U), (1392, -60, U), (1455, 20, 280)]), ("Başlatma düğmesi", "güvenlik", 4, "reset.uç", "kapak fişi.üst2", [(1436, -70, 262), (1442, -20, 285), (1448, 30, 255)]),
            ("Işık çizgisi", "sinyal", 4, (s.X1 - 9, 200, s.RED + 3), "kapak fişi.üst3", [(1475, 200, 240), (1470, 165, 228)]), ("Sesli uyarı", "sinyal", 4, "buzzer.uç", "kapak fişi.üst4", [(1433, 104, 284), (1448, 122, 292), (1460, 152, 255)]),
            ("Sol acil stop", "güvenlik", 5, "stop sol.uç", "kapak fişi.üst5", [(1420, 260, 290), (1445, 200, 262)])]
    ways = {}
    for name, kind, d, a, b, mid in jobs:
        n = len(parts)
        (tb, eb, _), q = plug("kapak fişi", ports[b]["kind"], ports[b]["p"], ports[b]["d"], d, name=name), []
        if isinstance(a, str):
            ta, ea, _ = plug(a.split(".")[0], ports[a]["kind"], ports[a]["p"], ports[a]["d"], d, name=name)
            head = np.array(ta) - np.outer((2, 1, 0), 3 * np.subtract(ta, ea) / math.dist(ta, ea))
        else:
            head = np.array(a) - np.outer((2, 1, 0), (-3, 0, 0))
        for p in parts[n:]:
            p["g"] = "Skin"
        tail = np.array(tb) - np.outer((0, 1, 2), 3 * np.subtract(tb, eb) / math.dist(tb, eb))
        ways[name] = [head, yol.even([head[-1], *mid, tail[0]])[1:-1], tail, kind, d, a if isinstance(a, str) else "ışık çizgisi", b]
    for soft in (False,) * 5 + (True,) * 5:
        for name, (head, mid, tail, _, d, *_e) in ways.items():
            other = [(np.vstack(w[:3]), w[4] / 2) for n, w in ways.items() if n != name] + below
            P, R = np.vstack([q for q, _ in other]), np.concatenate([np.full(len(q), r) for q, r in other])
            ways[name][1] = yumusat.settle(head, mid, tail, d, steel, yumusat.cKDTree(P), R, soft=soft, most=len(mid) + 12)
    for name, (head, mid, tail, kind, d, a, b) in ways.items():
        draw(name, kind, d, np.vstack((head, mid, tail)), "Skin")
