"""Drawing helpers shared by the robot, its bolts, its devices and its cables. Everything drawn lands in parts, the printed faces of the devices in faces."""
import math
from pathlib import Path
from types import SimpleNamespace

import cadquery as cq
import numpy as np

import spec as s

FONT = str(Path(__file__).resolve().parent / "font/Manrope-Bold.ttf")
RHO = {"steel": 7.85e-6, "alloy": 2.7e-6, "rubber": 1.2e-6, "plastic": 1.25e-6}
parts = []  # n name, m material, g group, s solid, kg, tol, ang, and if they matter: u product, e electrical, c text of a cable, w second shape at full lift
faces = []  # n, g, u, key of the picture, four corners
ports = {}  # "device.socket": point, direction, kind of plug, group


def put(name, mat, group, shape, kg=None, rho="steel", tol=0.35, ang=0.25, **more):
    x = shape.val() if isinstance(shape, cq.Workplane) and shape.size() == 1 else shape
    if isinstance(x, cq.Workplane):
        x = cq.Compound.makeCompound(x.vals())
    parts.append({"n": name, "m": mat, "g": group, "s": x, "kg": x.Volume() * RHO[rho] if kg is None else kg, "tol": tol, "ang": ang, **more})


def bx(x, y, z, edges=None, r=0):
    b = cq.Workplane().box(x[1] - x[0], y[1] - y[0], z[1] - z[0])
    if r:
        b = b.edges(edges).fillet(r)
    return b.translate((sum(x) / 2, sum(y) / 2, sum(z) / 2))


def cyl(r, c, half, axis="Y"):
    return cq.Workplane({"Y": "XZ", "X": "YZ", "Z": "XY"}[axis]).circle(r).extrude(half, both=True).translate(c)


def tube(ro, ri, c, half, axis="Z"):
    return cyl(ro, c, half, axis).cut(cyl(ri, c, half + 1, axis))


def span(q, a, b):
    return (min(q * a, q * b), max(q * a, q * b))


def slab(a, b, pts):
    """A plate between y = a and y = b, outline in x and z."""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(b - a)).translate((0, a, 0))


def add(*shapes):
    return cq.Workplane().add([v for w in shapes for v in w.vals()])


def join(*shapes):
    a = shapes[0]
    for b in shapes[1:]:
        a = a.union(b)
    return a


class Rope:
    """A cable: its middle line as points close together, and its thickness. Behaves like a solid where the other files need it."""

    def __init__(self, line, d):
        self.line, self.d = np.asarray(line, float), d

    def Length(self):
        return float(np.linalg.norm(np.diff(self.line, axis=0), axis=1).sum())

    def Volume(self):
        return self.Length() * math.pi / 4 * self.d**2

    def Center(self):
        return cq.Vector(*self.line.mean(0))

    def BoundingBox(self):
        a, b = self.line.min(0) - self.d / 2, self.line.max(0) + self.d / 2
        return SimpleNamespace(xmin=a[0], ymin=a[1], zmin=a[2], xmax=b[0], ymax=b[1], zmax=b[2], DiagonalLength=float(np.linalg.norm(b - a)))

    def Solids(self):
        return []

    def shifted(self, dx, dy, dz):
        return Rope(self.line + (dx, dy, dz), self.d)

    def turned(self, x, y, degrees):
        a = math.radians(degrees)
        q = self.line - (x, y, 0)
        return Rope(np.column_stack((x + q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), y + q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2])), self.d)

    def tight(self):
        """Smallest bend radius, from points about 6 mm apart."""
        p = self.line
        a, b, c = p[:-4], p[2:-2], p[4:]
        if not len(a):
            return None
        u, v, w = np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(c - a, axis=1)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        return float((u * v * w / 4 / np.maximum(area, 1e-9)).min())

    def tessellate(self, tol=0.5, ang=0.6, sides=10):
        """Always the same number of points for the same number of line points, so two shapes of one cable match."""
        p = self.line
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
        n = np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < 0.9 else (1, 0, 0))
        rings = []
        for a, d in zip(p, t):
            n = n - d * n.dot(d)
            n /= np.linalg.norm(n)
            b = np.cross(d, n)
            k = np.arange(sides) * 2 * math.pi / sides
            rings.append(a + self.d / 2 * (np.cos(k)[:, None] * n + np.sin(k)[:, None] * b))
        v = [cq.Vector(*q) for q in np.vstack([*rings, p[:1], p[-1:]])]
        f, m, last = [], len(p), len(v) - 2
        for i in range(m - 1):
            for j in range(sides):
                a, b, c, d = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j
                f += [(a, b, c), (a, c, d)]
        f += [(last, (j + 1) % sides, j) for j in range(sides)] + [(last + 1, (m - 1) * sides + j, (m - 1) * sides + (j + 1) % sides) for j in range(sides)]
        return v, f


class Unit:
    """One bought device, drawn in its own axes: X to the right, Y up, Z towards the viewer, its back on Z = 0. Its mass is shared by volume."""

    def __init__(self, uid, name, kg, origin, x=(1, 0, 0), n=(0, 0, 1), group="Base", electric=1):
        self.uid, self.name, self.kg, self.group, self.e = uid, name, kg, group, electric
        self.at = cq.Location(cq.Plane(origin=origin, xDir=x, normal=n))
        self.first = len(parts)

    def spot(self, p):
        return cq.Vertex.makeVertex(*p).moved(self.at).toTuple()

    def way(self, d):
        a, b = self.spot((0, 0, 0)), self.spot(d)
        return tuple(round(q - p, 9) for p, q in zip(a, b))

    def add(self, name, mat, *shapes, **more):
        one = shapes[0] if len(shapes) == 1 else add(*shapes)
        x = one.vals()
        x = (x[0] if len(x) == 1 else cq.Compound.makeCompound(x)).moved(self.at)
        put(f"{self.name}{', ' + name if name else ''}", mat, self.group, x, 0, u=self.uid, e=self.e, **more)
        return self

    def face(self, key, c, w, h, side="z"):
        """A printed picture on the device. side: z seen from the front, y- and y+ the ends, x- and x+ the flanks."""
        r, u, n = {"z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "y-": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "y+": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), "x+": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "x-": ((0, -1, 0), (0, 0, 1), (-1, 0, 0))}[side]
        q = [self.spot([c[k] + a * w / 2 * r[k] + b * h / 2 * u[k] + 0.25 * n[k] for k in range(3)]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces.append({"n": self.name, "g": self.group, "u": self.uid, "key": key, "q": q, "e": self.e})
        return self

    def port(self, name, p, d, kind):
        ports[f"{self.uid}.{name}"] = {"p": self.spot(p), "d": self.way(d), "kind": kind, "g": self.group}
        return self

    def done(self):
        own = parts[self.first:]
        v = sum(p["s"].Volume() for p in own)
        for p in own:
            p["kg"] = self.kg * p["s"].Volume() / v


def moved(p, rise):
    """The part in its place at this lift height."""
    v, sh = cq.Vector, p["s"]
    if "w" in p:  # a bending cable is known at both ends of the lift, between them its points move evenly, as on the page
        if isinstance(sh, Rope):
            return Rope(sh.line + (p["w"].line - sh.line) * (rise / s.RISE), sh.d)
        return p["w"] if rise == s.RISE else sh
    if isinstance(sh, Rope):
        return sh.shifted(0, 0, rise) if p["g"] == "Lift" else sh
    a, a0 = s.lever(rise)[0], s.lever(0)[0]
    up = sh.moved(cq.Location(v(0, 0, rise)))
    dx = s.lever(rise)[1] - s.lever(0)[1]
    if p["g"] == "Lift":
        return up
    if p["g"] in ("LevF", "LevR"):
        x = s.PIV_X if p["g"] == "LevF" else s.REAR_X
        return up.rotate(v(x, 0, s.PIV_Z + rise), v(x, 1, s.PIV_Z + rise), math.degrees(a - a0))
    if p["g"] == "Rod":
        _, bx_, bz = s.bar_arm(rise)
        return sh.moved(cq.Location(v(bx_, 0, rise + bz)))
    if p["g"] in ("Pair", "Slot"):
        return sh.moved(cq.Location(v(dx, 0, 0)))
    if p["g"] == "pallet":
        return sh.moved(cq.Location(v(0, 0, max(0, rise - (100 - s.LOW)))))
    return sh
