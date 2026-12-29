"""Finds the way of every cable through the robot. The robot is cut into small cubes, a search looks for the shortest way with few bends that keeps clear of
steel, of moving parts and of the cables already laid, and likes to run beside steel and beside other cables, as a fitter would lay them."""
import heapq
import math

import numba
import numpy as np
from scipy.ndimage import distance_transform_edt

FINE, STEP = 4.0, 8.0
LO, HI = np.array([596.0, -404.0, 36.0]), np.array([1508.0, 404.0, 324.0])
N = np.round((HI - LO) / FINE).astype(int)
M = np.round((HI - LO) / STEP).astype(int)


@numba.njit(cache=True)
def paint(grid, tri, lo, step):
    """Marks every cube that a triangle touches, by points 3 mm apart."""
    n0, n1, n2 = grid.shape
    for t in range(len(tri)):
        a, b, c = tri[t, 0], tri[t, 1], tri[t, 2]
        k = int(max(np.sqrt(((b - a) ** 2).sum()), np.sqrt(((c - a) ** 2).sum()), np.sqrt(((c - b) ** 2).sum())) / 3.0) + 1
        for i in range(k + 1):
            for j in range(k + 1 - i):
                p = a + (b - a) * i / k + (c - a) * j / k
                x, y, z = int((p[0] - lo[0]) / step), int((p[1] - lo[1]) / step), int((p[2] - lo[2]) / step)
                if 0 <= x < n0 and 0 <= y < n1 and 0 <= z < n2:
                    grid[x, y, z] = True


def triangles(shape, tol=1.0):
    v, t = shape.tessellate(tol, 0.5)
    if not t:
        return np.zeros((0, 3, 3))
    v = np.array([p.toTuple() for p in v])
    return v[np.array(t)]


@numba.njit(cache=True)
def search(free, cost, near, starts, sdir, goals, gdir, turn, gx, gy, gz):
    """A* over cube and direction. free: cube can be used, cost: price of a step into it, near: extra price at start cubes is given in starts[:, 3]."""
    nx, ny, nz = free.shape
    D = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    size = nx * ny * nz * 6
    best = np.full(size, np.inf, np.float32)
    came = np.full(size, -1, np.int32)
    goal = np.zeros((nx, ny, nz), np.float32)
    for k in range(len(goals)):
        goal[goals[k, 0], goals[k, 1], goals[k, 2]] = goals[k, 3] + 1.0
    heap = [(0.0, 0.0, -1)]
    heap.pop()
    low = 0.45
    for k in range(len(starts)):
        x, y, z = starts[k, 0], starts[k, 1], starts[k, 2]
        s = ((x * ny + y) * nz + z) * 6 + sdir
        best[s] = starts[k, 3]
        heapq.heappush(heap, (float(starts[k, 3]), float(starts[k, 3]), s))
    while heap:
        f, g, s = heapq.heappop(heap)
        if g > best[s] + 1e-3:
            continue
        d, c = s % 6, s // 6
        z = c % nz
        y = (c // nz) % ny
        x = c // (nz * ny)
        if goal[x, y, z] > 0 and (d ^ 1) == gdir:
            out = [s]
            while came[s] >= 0:
                s = came[s]
                out.append(s)
            return out
        for e in range(6):
            if e == (d ^ 1):
                continue
            a, b, h = x + D[e][0], y + D[e][1], z + D[e][2]
            if not (0 <= a < nx and 0 <= b < ny and 0 <= h < nz) or not free[a, b, h]:
                continue
            w = g + cost[a, b, h] + (turn if e != d else 0.0)
            q = ((a * ny + b) * nz + h) * 6 + e
            if w < best[q] - 1e-3:
                best[q] = w
                came[q] = s
                est = low * (abs(a - gx) + abs(b - gy) + abs(h - gz))
                heapq.heappush(heap, (w + est, w, q))
    return [-1]


@numba.njit(cache=True)
def lay(field, line, r, lo, step, reach):
    """Distance from every cube to the skin of the cables laid so far."""
    n0, n1, n2 = field.shape
    k = int(reach / step) + 1
    for p in line:
        c0, c1, c2 = int((p[0] - lo[0]) / step), int((p[1] - lo[1]) / step), int((p[2] - lo[2]) / step)
        for i in range(max(0, c0 - k), min(n0, c0 + k + 1)):
            for j in range(max(0, c1 - k), min(n1, c1 + k + 1)):
                for h in range(max(0, c2 - k), min(n2, c2 + k + 1)):
                    d = math.sqrt((lo[0] + (i + 0.5) * step - p[0]) ** 2 + (lo[1] + (j + 0.5) * step - p[1]) ** 2 + (lo[2] + (h + 0.5) * step - p[2]) ** 2) - r
                    if d < field[i, j, h]:
                        field[i, j, h] = d


SOFT = 2.5
AXES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
main_axis = lambda d: int(np.argmax([sum(a * b for a, b in zip(d, e)) for e in AXES]))


def clear(shapes, allowed=None):
    """Distance to the nearest shape, in SOFT steps."""
    g = np.zeros(np.round((HI - LO) / SOFT).astype(int), bool)
    for t in shapes:
        if len(t):
            paint(g, t, LO, SOFT)
    if allowed is not None:
        X, Y, Z = np.meshgrid(*[LO[k] + (np.arange(g.shape[k]) + 0.5) * SOFT for k in range(3)], indexing="ij", sparse=True)
        g |= ~allowed(X, Y, Z)
    # below zero inside, so that a cable that got into a thin sheet still knows the way out
    return (distance_transform_edt(~g) - np.maximum(distance_transform_edt(g) - 1, 0)).astype(np.float32) * SOFT


class Space:
    def __init__(self, shapes, devices=(), allowed=None):
        self.grid = np.zeros(N, bool)
        for t in shapes:
            if len(t):
                paint(self.grid, t, LO, FINE)
        self.shapes, self.allowed, self._field = shapes, allowed, None
        self.wall = self.sample(distance_transform_edt(~self.grid).astype(np.float32) * FINE)
        g = np.zeros(N, bool)
        for t in devices:
            if len(t):
                paint(g, t, LO, FINE)
        self.box = self.sample(distance_transform_edt(~g).astype(np.float32) * FINE)
        self.laid = np.full(M, 99.0, np.float32)
        self.plugs = np.full(M, 99.0, np.float32)
        self.kept = np.zeros(M, bool)
        self.middle = [LO[k] + (np.arange(M[k]) + 0.5) * STEP for k in range(3)]
        if allowed is not None:
            X, Y, Z = np.meshgrid(*self.middle, indexing="ij")
            self.wall[~allowed(X, Y, Z)] = 0

    def field(self):
        """Finer distance field for the last smoothing."""
        if self._field is None:
            self._field = clear(self.shapes, self.allowed)
        return self._field

    @staticmethod
    def sample(fine):
        """Smallest value of the fine cubes around the middle of each coarse one."""
        k = int(STEP / FINE)
        i = [np.arange(n) * k + k // 2 for n in M]
        a = fine[np.ix_(*i)]
        for dx in (0, -1):
            for dy in (0, -1):
                for dz in (0, -1):
                    a = np.minimum(a, fine[np.ix_(i[0] + dx, i[1] + dy, i[2] + dz)])
        return a

    def add_line(self, pts, r):
        self.laid_line(dense(pts), r)

    def laid_line(self, line, r):
        lay(self.laid, np.asarray(line, float), r, LO, STEP, 26.0)

    def plug_line(self, line, r):
        lay(self.plugs, np.asarray(line, float), r, LO, STEP, 26.0)

    def ends(self, p, r, ban):
        """Cubes near a plug where the way may start."""
        c = np.floor((np.array(p) - LO) / STEP).astype(int)
        out = []
        for i in range(-2, 3):
            for j in range(-2, 3):
                for h in range(-2, 3):
                    q = c + (i, j, h)
                    if (q < 0).any() or (q >= M).any():
                        continue
                    m = LO + (q + 0.5) * STEP
                    d = float(np.linalg.norm(m - p))
                    if d < 15 and self.wall[tuple(q)] > r - 0.5 and self.laid[tuple(q)] > r + 0.3:
                        out.append((*q, d * 2.0))
        return np.array(out, np.float64).reshape(-1, 4)

    def reserve(self, plugs):
        """Room in front of every plug costs more, so the first cables do not wall in the plugs of the later ones."""
        f = np.full(M, 99.0, np.float32)
        for p, d in plugs:
            lay(f, np.array(dense([p, tuple(a + 22 * b for a, b in zip(p, d))])), 0.0, LO, STEP, 26.0)
        self.kept = f < 15

    def route(self, a, da, b, db, d, name=""):
        """a, b: ends of the two plugs. da, db: directions away from the plugs. Returns corner points between them."""
        r = d / 2
        free = (self.wall > r + 1.6) & (self.laid > r + 0.5) & (self.plugs > r + 0.5)
        X, Y, Z = np.meshgrid(*self.middle, indexing="ij", sparse=True)
        for p in (a, b):  # beside the plugs it may come closer
            zone = (X - p[0]) ** 2 + (Y - p[1]) ** 2 + (Z - p[2]) ** 2 < 28**2
            free |= zone & (self.wall > r + 0.6) & (self.laid > r + 0.4)
        s, g = self.ends(a, r, None), self.ends(b, r, None)
        if not len(s) or not len(g):
            raise SystemExit(f"{name}: no free place at the {'first' if not len(s) else 'second'} plug {a if not len(s) else b}")
        cost = np.full(M, 1.0, np.float32)
        cost[self.wall > r + 22] = 1.5  # hangs free
        cost[self.box < r + 9] += 0.7  # over the face of a device
        cost[(self.laid < r + 9) & (self.laid > r)] *= 0.55  # beside another cable
        cost[self.kept] += 2.5
        for q in (*s, *g):
            free[tuple(q[:3].astype(int))] = True
        s[:, 3] /= STEP
        g[:, 3] /= STEP
        way = search(free, cost, 0, np.column_stack((s[:, :3].astype(np.int64), np.round(s[:, 3]).astype(np.int64))), main_axis(da), np.column_stack((g[:, :3].astype(np.int64), np.round(g[:, 3]).astype(np.int64))), main_axis(db), 5.0, *[int(v) for v in np.floor((np.array(b) - LO) / STEP)])
        if way[0] < 0:
            from scipy.ndimage import label
            part, _ = label(free)
            for what, e in (("first", s), ("second", g)):
                k = {int(part[tuple(q[:3].astype(int))]) for q in e}
                i = np.argwhere(np.isin(part, list(k)))
                print(f"   {name}: from the {what} plug the free space is", [f"{LO[j] + i[:, j].min() * STEP:.0f}..{LO[j] + (i[:, j].max() + 1) * STEP:.0f}" for j in range(3)], len(i), "cubes, clearance at start", round(float(max(self.wall[tuple(q[:3].astype(int))] for q in e)), 1))
            return None
        cubes = [((w // 6) // (M[1] * M[2]), ((w // 6) // M[2]) % M[1], (w // 6) % M[2]) for w in way[::-1]]
        pts = [LO + (np.array(c) + 0.5) * STEP for c in cubes]
        keep = [pts[0]]
        for u, v, w in zip(pts, pts[1:], pts[2:]):
            if np.abs(np.cross(v - u, w - v)).sum() > 1e-6:
                keep.append(v)
        if len(pts) > 1:
            keep.append(pts[-1])
        return self.straighten([np.array(a), *keep, np.array(b)], r)

    def clear(self, p, q, r):
        n = int(np.linalg.norm(q - p) / 3) + 2
        for t in np.linspace(0, 1, n):
            c = np.floor((p + (q - p) * t - LO) / STEP).astype(int)
            if (c < 0).any() or (c >= M).any() or self.wall[tuple(c)] < r + 4 or self.laid[tuple(c)] < r + 4 or self.plugs[tuple(c)] < r + 4:
                return False
        return True

    def straighten(self, pts, r):
        """Takes out short jogs where a straight piece is just as free."""
        i = 1
        while i < len(pts) - 2:
            for j in range(min(len(pts) - 2, i + 4), i + 1, -1):
                if np.linalg.norm(pts[j] - pts[i]) < 90 and self.clear(pts[i], pts[j], r):
                    pts[i + 1:j] = []
                    break
            i += 1
        return pts


def even(pts, gap=3.0):
    """Points at even distance along a line of points."""
    p = np.asarray(pts, float)
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
    keep = np.concatenate(([True], np.diff(s) > 1e-6))
    n = max(5, int(round(s[-1] / gap)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s[keep], p[keep, k]) for k in range(3)])


def dense(pts, gap=3.0):
    out = []
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.linalg.norm(b - a) / gap))
        out += [a + (b - a) * k / n for k in range(n)]
    return out + [np.array(pts[-1], float)]
