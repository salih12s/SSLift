"""The eyes: a depth camera on the lift frame that finds the pallet, and three safety scanners. Rays are cast in the physics world, then spoiled with noise.
Camera like Orbbec Gemini 335L: 90 x 65 degrees, from 0.25 m, noise about 0.4 % of the distance (A), points lost at edges and at random (A)."""
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dunya as w

CAM = np.array([0.604, 0.0, 0.110])  # front glass of the pallet camera, as drawn in cihaz.py
HALF_U, HALF_V = math.radians(43), math.radians(30)
ROW = math.tan(math.radians(32.5)) / 240  # step of the tangent between two rows of the real picture, 480 rows over 65 degrees
# The camera stands low, so a far pallet fills only the rows near the horizon: there every real row is cast, further down only some of them
ROWS = -np.concatenate([np.linspace(math.tan(HALF_V), 0.085, 14), np.arange(0.08, 0.0005, -ROW)])
NU, NV = 848, len(ROWS)  # columns as in the real picture
WOOD = ((-0.400, -0.300), (-0.0725, 0.0725), (0.300, 0.400))  # blocks of the 800 mm side


class Camera:
    def __init__(self, m, rng, bad=1.0):
        self.m, self.rng, self.bad = m, rng, bad
        u, v = np.meshgrid(np.linspace(-math.tan(HALF_U), math.tan(HALF_U), NU), ROWS)
        self.dir = np.stack([-np.ones(u.size), u.ravel(), v.ravel()], 1)
        self.unit = self.dir / np.linalg.norm(self.dir, axis=1)[:, None]
        # what is left after calibrating the mount (A): 2 mm and 0.15 degree
        self.off = rng.normal(0, 0.002, 3)
        self.rot = np.radians(rng.normal(0, 0.15, 3))
        self.body = m.body("kizak").id
        self.dist, self.hit = np.zeros(len(self.unit)), np.zeros(len(self.unit), np.int32)

    def cloud(self, d):
        """Points in the robot frame with the lift frame down, as the robot believes them."""
        R, p = d.xmat[self.body].reshape(3, 3), d.xpos[self.body]
        o = p + R @ CAM
        rays = self.unit @ R.T
        mujoco.mj_multiRay(self.m, d, o, rays.ravel(), np.array([1, 0, 1, 1, 1, 0], np.uint8), 1, -1, self.hit, self.dist, None, len(rays), 4.0)
        ok = (self.hit >= 0) & (self.dist > 0.25) & (self.rng.random(len(self.dist)) > 0.05 * self.bad)
        depth = self.dist / np.linalg.norm(self.dir, axis=1)
        # points at an edge fall between near and far
        g = depth.reshape(NV, NU)
        jump = np.zeros_like(g, bool)
        jump[:, 1:] |= np.abs(np.diff(g, axis=1)) > 0.08
        jump = jump.ravel() & (self.rng.random(len(depth)) < 0.5)
        depth = depth + self.rng.normal(0, 1, len(depth)) * (0.001 + 0.004 * depth) * self.bad
        depth = np.where(jump, depth + self.rng.uniform(0, 0.3, len(depth)), depth)
        q = self.dir[ok] * depth[ok, None]
        a, b, c = self.rot
        q = q @ np.array([[1, -c, b], [c, 1, -a], [-b, a, 1]]).T
        return q + CAM + self.off


def find_pallet(pts, guess, wide=0.30):
    """Pallet pose (x, y, angle) in the robot frame from the front face of its blocks. guess: where the order says it stands."""
    gx, gy, ga = guess
    c, sn = math.cos(ga), math.sin(ga)
    dx, dy = pts[:, 0] - gx, pts[:, 1] - gy
    a, b = c * dx + sn * dy, -sn * dx + c * dy  # pallet frame of the guess, its near face is at a = 0.6
    use = (pts[:, 2] > 0.030) & (pts[:, 2] < 0.092) & (np.abs(a - 0.6) < wide) & (np.abs(b) < 0.4 + wide)
    # own forks out of the picture
    own = (pts[:, 0] > -0.57) & (np.abs(np.abs(pts[:, 1]) - 0.186) < 0.095)
    use &= ~own
    a, b = a[use], b[use]
    if len(a) < 60:
        return None
    best = None
    for tilt in np.radians(np.arange(-14, 14.1, 1.0)):  # the face is the line with most points and nothing before it
        h = a - math.tan(tilt) * b
        bins = np.arange(0.6 - wide - 0.05, 0.6 + wide + 0.05, 0.012)
        n, _ = np.histogram(h, bins)
        n = n[:-1] + n[1:]
        k = n.argmax()
        if best is None or n[k] > best[0]:
            best = (n[k], tilt, bins[k + 1])
    _, tilt, h0 = best
    for tol in (0.02, 0.012, 0.010):
        t = math.tan(tilt)
        near = np.abs(a - t * b - h0) < tol
        if near.sum() < 40:
            return None
        A = np.stack([b[near], np.ones(near.sum())], 1)
        (t, h0), *_ = np.linalg.lstsq(A, a[near], rcond=None)
        tilt = math.atan(t)
    near = np.abs(a - t * b - h0) < 0.02
    along = math.cos(tilt) * b[near] + math.sin(tilt) * (a[near] - h0)
    # slide the known pattern of blocks and openings over the points
    step = 0.004 if gx > -1.9 else 0.008
    edge = np.arange(-1.1, 1.1, step)
    n, _ = np.histogram(along, edge)
    n = np.minimum(n / max(1, np.percentile(n[n > 0], 60)), 1.0) * step
    mid = (edge[:-1] + edge[1:]) / 2
    tries = np.arange(-wide, wide, 0.001)
    sc = []
    cum = np.concatenate([[0], np.cumsum(n)])
    at = lambda x: np.interp(x, edge, cum)
    for y in tries:
        wood = sum(at(y + q) - at(y + p) for p, q in WOOD)
        gap = at(y - 0.080) - at(y - 0.292) + at(y + 0.292) - at(y + 0.080) + at(y + 0.44) - at(y + 0.405) + at(y - 0.405) - at(y - 0.44)
        sc.append(wood - gap)
    sc = np.array(sc)
    top = sc > sc.max() - 0.003
    y0 = tries[top].mean()
    # sharper: every block edge that is in the picture says where the middle is
    space = (0.6 - gx) * 0 + abs(gx + 0.6 * c - CAM[0]) * 2 * math.tan(HALF_U) / NU
    for _ in range(3):
        says = []
        for lo, hi in WOOD:
            for e, side in ((lo, -1), (hi, 1)):
                q = along[np.abs(along - y0 - e) < 0.022]
                if len(q) >= 12:
                    says.append(np.percentile(q, 97 if side > 0 else 3) + side * 0.4 * space - e)
        if not says:
            return None
        y0 = float(np.mean(says)) if len(says) < 4 else float(np.mean(np.sort(says)[1:-1]))
    if sc.max() < 0.16:  # of 0.345 m of wood
        return None
    # face middle in the guess frame, then the pallet middle 0.6 m behind the face. Line: a = h0 + t b, along runs on it
    fb, fa = y0 * math.cos(tilt), h0 + y0 * math.sin(tilt)
    pa, pb = fa - 0.6 * math.cos(tilt), fb + 0.6 * math.sin(tilt)
    return np.array([gx + c * pa - sn * pb, gy + sn * pa + c * pb, ga - tilt])


class Scanners:
    """Three nanoScan3 at 150 mm: 275 degrees, 3 m warning field, half a degree here."""

    def __init__(self, m):
        import spec as s
        self.m, self.eyes = m, s.EYES
        self.z = s.EYE_Z * 1e-3
        f = np.radians(np.arange(-s.EYE_DEG / 2, s.EYE_DEG / 2, 0.5))
        self.rays = [(np.array([x * 1e-3, y * 1e-3, self.z]), np.stack([np.cos(f + math.radians(a)), np.sin(f + math.radians(a)), np.zeros(len(f))], 1)) for x, y, a in self.eyes]
        self.body = m.body("robot").id

    def points(self, d, groups=(0, 0, 0, 1, 1, 0)):
        R, p = d.xmat[self.body].reshape(3, 3), d.xpos[self.body]
        out = []
        for o, u in self.rays:
            dist, hit = np.zeros(len(u)), np.zeros(len(u), np.int32)
            mujoco.mj_multiRay(self.m, d, p + R @ o, (u @ R.T).ravel(), np.array(groups, np.uint8), 1, -1, hit, dist, None, len(u), 6.0)
            ok = hit >= 0
            out.append((o + u[ok] * dist[ok, None])[:, :2])
        return np.concatenate(out)


if __name__ == "__main__":
    import time
    rng = np.random.default_rng(1)
    for back in (3.0, 2.4, 1.9, 1.5, 1.2, 0.9, 0.6, 0.4):
        err, miss, t = [], 0, time.time()
        for k in range(40):
            pose = (back + rng.uniform(-0.1, 0.1), rng.uniform(-1, 1) * (0.15 if back > 1.2 else 0.012), rng.uniform(-1, 1) * (8 if back > 1.2 else 1))
            m = w.world(pose, [w.pallet("palet", (0, 0, 0), 800, rng, tol=3)])
            d = mujoco.MjData(m)
            mujoco.mj_forward(m, d)
            a = math.radians(pose[2])
            true = np.array([-(math.cos(a) * pose[0] + math.sin(a) * pose[1]), math.sin(a) * pose[0] - math.cos(a) * pose[1], -a])
            g = find_pallet(Camera(m, rng).cloud(d), true + [rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), math.radians(rng.uniform(-6, 6))])
            if g is None:
                miss += 1
            else:
                err.append((g - true) * [1000, 1000, 57.3])
        e = np.array(err) if err else np.zeros((1, 3))
        print(f"{back:.1f} m: bulamadı {miss}/40, sapma x {e[:, 0].mean():.1f}±{e[:, 0].std():.1f} y {e[:, 1].mean():.1f}±{e[:, 1].std():.1f} mm açı {e[:, 2].mean():.2f}±{e[:, 2].std():.2f}, en kötü y {np.abs(e[:, 1]).max():.1f} açı {np.abs(e[:, 2]).max():.2f}, {(time.time() - t) / 40 * 1000:.0f} ms", flush=True)
