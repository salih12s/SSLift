"""Lets a cable lie the way a real one does: it resists bending, steel and other cables push it away, and it leaves its plug straight."""
import numpy as np
from scipy.linalg import solve_banded
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

import yol

GAP = 3.0
HOLD = 15.0  # how strongly the length is held


class Steel:
    """Distance to the nearest steel or device, and the way out of it."""

    def __init__(self, field):
        self.f = field
        self.g = [np.gradient(field, axis=k).astype(np.float32) for k in range(3)]

    def __call__(self, p):
        q = ((p - yol.LO) / yol.SOFT - 0.5).T
        v = map_coordinates(self.f, q, order=1, mode="nearest")
        g = np.column_stack([map_coordinates(h, q, order=1, mode="nearest") for h in self.g])
        return v, g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]


def shorten(line, d, steel, tree, radii, room=1.6, far=45):
    """Takes needless loops out of a way: where a straight piece of up to `far` points passes everything, it replaces the detour."""
    r, i = d / 2, 0
    line = np.asarray(line, float)
    while i < len(line) - 12:
        for j in range(min(len(line) - 1, i + far), i + 11, -2):
            chord = np.linalg.norm(line[j] - line[i])
            walk = np.linalg.norm(np.diff(line[i:j + 1], axis=0), axis=1).sum()
            if walk < 1.5 * chord + 6 or chord < 4 * d:
                continue
            k = max(2, round(chord / GAP))
            q = line[i] + np.outer(np.arange(1, k) / k, line[j] - line[i])
            if len(q) and steel(q)[0].min() < r + room:
                continue
            if tree is not None and len(q):
                s, near = tree.query(q, k=min(10, tree.n), distance_upper_bound=r + max(12, radii.max() + 1))
                s, near = s.reshape(len(q), -1), near.reshape(len(q), -1)
                if (s < r + np.append(radii, 0)[near] + 0.8).any():
                    continue
            line = np.vstack((line[:i + 1], q, line[j:]))
            break
        i += 1
    return line


def stiff(n, bend, pull, free):
    """Five-diagonal matrix 1 + bend * (fourth difference) - pull * (second difference); held points stay."""
    M = np.zeros((5, n))
    M[2] = 1 + 6 * bend + 2 * pull
    M[1, 1:] = M[3, :-1] = -4 * bend - pull
    M[0, 2:] = M[4, :-2] = bend
    for k, off in enumerate((2, 1, 0, -1, -2)):  # row i, column j = i + off sits in M[k, j]
        for i in np.where(~free)[0]:
            if 0 <= i + off < n:
                M[k, i + off] = 1.0 if off == 0 else 0.0
    return M


def radius(p):
    """Bend radius at each point, over 12 mm of cable."""
    a, b, c = p[:-4], p[2:-2], p[4:]
    u, v, w = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a))
    return u * v * w / 2 / np.maximum(np.linalg.norm(np.cross(b - a, c - a), axis=1), 1e-9)


def ahead(tip, way, mid, d, steel):
    """The way starts straight on from the plug, as far as there is room, before it turns off."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    far = 0.0
    while far < 4 * d and steel((tip + (far + 3) * way)[None])[0][0] > d / 2 + 0.8:
        far += 3
    mid = np.asarray(mid, float)
    s = np.linalg.norm(mid - tip, axis=1)
    k = int(np.argmax(s > far + 3 * d)) if (s > far + 3 * d).any() else len(mid) - 1
    return np.vstack((tip + np.arange(3, far + 0.1, 3)[:, None] * way, mid[k:])) if far else mid[min(k, len(mid) - 1):]


def settle(head, mid, tail, d, steel, tree, radii, rounds=70, most=10**6, soft=False):
    """head and tail are the straight pieces at the plugs (points GAP apart), mid the loose rest. Returns mid."""
    r = d / 2
    for it in range(rounds):
        if it % 10 == 0:
            # too tight: a fitter leaves a little more cable just there. Very loose: a little less
            whole = np.vstack((head, mid, tail))
            bent = radius(whole)
            at, tight = int(bent.argmin()) + 2 - len(head), bent.min()
            line = whole[len(head) - 1:len(whole) - len(tail) + 1]
            size = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
            if it == 0:
                mid = yol.even(line, size / max(5, round(size / GAP)))[1:-1]
            elif tight < 3.6 * d and len(mid) < most:
                k = np.clip([at], 0, len(mid) - 2)
                mid = np.insert(mid, k + 1, (mid[k] + mid[k + 1]) / 2, axis=0)
            elif tight > 5 * d and len(mid) > 20:
                mid = yol.even(line, size / (len(mid) + 1 - max(1, len(mid) // 150)))[1:-1]
            p = np.vstack((head, mid, tail))
            n, free = len(p), np.zeros(len(head) + len(mid) + len(tail), bool)
            free[len(head):len(head) + len(mid)] = True
            M = stiff(n, 15.0 if soft else 60.0, HOLD, free)
        last = it >= rounds - 12  # softer at the end, so that the clearance wins
        if it == rounds - 12:
            M = stiff(n, 12.0, HOLD, free)
        move = np.zeros_like(p)
        v, g = steel(p)
        # next to a plug the cable may stay as close to the steel as the plug itself is
        i = np.arange(n)
        want = np.minimum(r + 1.8, np.minimum(v[len(head) - 1] + 0.12 * GAP * np.maximum(i - len(head) + 1, 0), v[-len(tail)] + 0.12 * GAP * np.maximum(n - len(tail) - i, 0)))
        need = np.clip(np.maximum(want, r) - v, 0, 4) * np.minimum(1, np.minimum(i - len(head) + 1, n - len(tail) - i).clip(0) / 5)
        move += g * need[:, None] * (1.8 if soft else 1)
        if tree is not None:
            s, near = tree.query(p, k=min(10, tree.n), distance_upper_bound=r + max(7.5, radii.max() + 1))  # thick plugs push from further away
            s, near = s.reshape(n, -1), near.reshape(n, -1)
            lack = np.where(np.isfinite(s), r + np.append(radii, 0)[near] + (0.9 if soft else 0.6) - s, 0)
            k = lack.argmax(1)
            row = np.arange(n)
            deep = lack[row, k]
            hit = deep > 0
            w = p[hit] - tree.data[near[row, k][hit]]
            move[hit] += w / np.maximum(s[row, k][hit], 0.1)[:, None] * np.minimum(deep[hit], 3)[:, None] * (0.8 if last else 0.6)
        # the length stays as it is: each piece between two points wants to be GAP long
        t = np.diff(p, axis=0)
        t *= GAP / np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        move[1:-1] -= HOLD * np.diff(t, axis=0)
        move[~free] = 0
        p = solve_banded((2, 2), M, p + move)
        mid = p[len(head):len(head) + len(mid)]
    return mid


def stiff_by(n, b, pull, free):
    """Like stiff(), with its own bending stiffness at every point."""
    M = np.zeros((5, n))
    M[2] = 1 + 2 * pull
    M[1, 1:] = M[3, :-1] = -pull
    c = np.arange(1, n - 1)
    for i, a in ((-1, 1), (0, -2), (1, 1)):
        for j, e in ((-1, 1), (0, -2), (1, 1)):
            np.add.at(M, (2 + i - j, c + j), b[c] * a * e)
    for k, off in enumerate((2, 1, 0, -1, -2)):
        for i in np.where(~free)[0]:
            if 0 <= i + off < n:
                M[k, i + off] = 1.0 if off == 0 else 0.0
    return M


def relax(head, mid, tail, d, steel, tree, radii, gain, rounds=50):
    """Like settle(), but the cable is stiffer just where its bend is too tight."""
    r = d / 2
    for it in range(rounds):
        p = np.vstack((head, mid, tail))
        n, i = len(p), np.arange(len(p))
        if it % 10 == 0:
            free = np.zeros(n, bool)
            free[len(head):len(head) + len(mid)] = True
            b = 12 + 48 * np.clip((3.6 * d / np.pad(radius(p), 2, mode="edge") - 1) * gain, 0, 12)
            M = stiff_by(n, np.convolve(np.pad(b, 6, mode="edge"), np.ones(13) / 13, "valid"), HOLD, free)
        v, g = steel(p)
        want = np.minimum(r + 1.8, np.minimum(v[len(head) - 1] + 0.12 * GAP * np.maximum(i - len(head) + 1, 0), v[-len(tail)] + 0.12 * GAP * np.maximum(n - len(tail) - i, 0)))
        move = 1.8 * g * (np.clip(np.maximum(want, r) - v, 0, 4) * np.minimum(1, np.minimum(i - len(head) + 1, n - len(tail) - i).clip(0) / 5))[:, None]
        if tree is not None:
            s, near = tree.query(p, k=min(10, tree.n), distance_upper_bound=r + max(7.5, radii.max() + 1))
            s, near = s.reshape(n, -1), near.reshape(n, -1)
            lack = np.where(np.isfinite(s), r + np.append(radii, 0)[near] + 0.9 - s, 0)
            k = lack.argmax(1)
            deep = lack[i, k]
            hit = deep > 0
            move[hit] += (p[hit] - tree.data[near[i, k][hit]]) / np.maximum(s[i, k][hit], 0.1)[:, None] * np.minimum(deep[hit], 3)[:, None] * 0.8
        t = np.diff(p, axis=0)
        t *= GAP / np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        move[1:-1] -= HOLD * np.diff(t, axis=0)
        move[~free] = 0
        mid = solve_banded((2, 2), M, p + move)[len(head):len(head) + len(mid)]
    return mid


def slack(mid, k):
    """k points (3 mm each) more or less cable."""
    q = np.linspace(0, len(mid) - 1, max(4, len(mid) + k))
    return np.column_stack([np.interp(q, np.arange(len(mid)), mid[:, a]) for a in range(3)])


def ease(head, mid, tail, d, steel, tree, radii, tries):
    """Tries a few small changes on a cable that is bent too tightly and keeps the best one that touches nothing more than before."""
    def state(mid):
        p = np.vstack((head, mid, tail))
        q = p[3:-3]
        press = 0.0
        if tree is not None:
            s, k = tree.query(q, k=min(10, tree.n))
            press = (radii[k] - s).max() + r
        return radius(p).min() / d, max((r - steel(q)[0]).max(), 0.4), max(press, 0.8)
    r = d / 2
    now = state(mid)
    if now[0] > 3.2 or len(mid) < 12:
        return mid
    best, out = now[0] + 0.03, mid
    for k in tries:
        for gain in (1.0, 4.0):
            new = relax(head, slack(mid, k), tail, d, steel, tree, radii, gain)
            a = state(new)
            if a[0] > best and a[1] <= now[1] and a[2] <= now[2]:
                best, out = a[0], new
    return out
