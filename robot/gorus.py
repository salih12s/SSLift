"""What the three safety scanners see around the robot at the height of their light plane. Cuts the model at that height, casts rays on a 5 mm grid.
Reports the widest unseen place outside the robot, as the largest circle that fits in it. A leg is taken as 70 mm. gorus.py bos | yuklu"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cadquery as cq
import numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates
import parca
import spec as s
from cizim import Rope, moved

STEP, X, Y = 5, (-1800, 2700), (-1500, 1500)
nx, ny = (X[1] - X[0]) // STEP, (Y[1] - Y[0]) // STEP
gx, gy = np.meshgrid(X[0] + STEP * (np.arange(nx) + 0.5), Y[0] + STEP * (np.arange(ny) + 0.5), indexing="ij")
SKIP = {"güvenlik tarayıcısı, camı", "güvenlik tarayıcısı, üstü", "koliler", "bant", "ışık çizgisi", "yazı"}


def solid_at(rise, pallet):
    grid = np.zeros((nx, ny), bool)
    slab = cq.Workplane().box(9000, 9000, 1).translate((0, 0, s.EYE_Z)).val()
    for p in parca.load():
        if p["n"] in SKIP or (p["g"] == "pallet" and not pallet):
            continue
        q = moved(p, rise)
        if isinstance(q, Rope):  # a cable that crosses the light plane
            for a in q.line[abs(q.line[:, 2] - s.EYE_Z) < q.d / 2 + 3]:
                grid |= np.hypot(gx - a[0], gy - a[1]) < q.d / 2 + STEP / 2
            continue
        b = q.BoundingBox()
        if b.zmin > s.EYE_Z or b.zmax < s.EYE_Z:
            continue
        for one in q.Solids():
            c = one.intersect(slab)
            v, t = c.tessellate(1, 0.3)
            for tri in t:
                a = np.array([[v[k].x, v[k].y] for k in tri])
                i0, j0 = ((a.min(0) - (X[0], Y[0])) // STEP).astype(int) - 1
                i1, j1 = ((a.max(0) - (X[0], Y[0])) // STEP).astype(int) + 2
                sx, sy = gx[i0:i1, j0:j1], gy[i0:i1, j0:j1]
                d = [(a[(k + 1) % 3][0] - a[k][0]) * (sy - a[k][1]) - (a[(k + 1) % 3][1] - a[k][1]) * (sx - a[k][0]) for k in range(3)]
                lim = 0.6 * STEP * max(np.linalg.norm(a[(k + 1) % 3] - a[k]) for k in range(3))
                if abs((a[1] - a[0])[0] * (a[2] - a[0])[1] - (a[1] - a[0])[1] * (a[2] - a[0])[0]) > 1e-6:
                    grid[i0:i1, j0:j1] |= np.all([q >= -lim * 0.5 for q in d], 0) | np.all([q <= lim * 0.5 for q in d], 0)
    return grid


def seen_by(grid, eye):
    ex, ey, face = eye
    dx, dy = gx - ex, gy - ey
    r = np.hypot(dx, dy)
    turn = np.abs((np.degrees(np.arctan2(dy, dx)) - face + 180) % 360 - 180)
    ok = (turn <= s.EYE_DEG / 2) & (r < 3000)
    n = 420
    clear = np.ones_like(ok)
    for k in range(n):  # march along each ray, the first 48 mm are the scanner itself
        f = 48 + (r - 48) * k / n
        px, py = ex + dx / np.maximum(r, 1) * f, ey + dy / np.maximum(r, 1) * f
        i, j = ((px - X[0]) // STEP).astype(int).clip(0, nx - 1), ((py - Y[0]) // STEP).astype(int).clip(0, ny - 1)
        clear &= ~(grid[i, j] & (f < r - 8))
    return ok & clear


def study(rise, pallet, name):
    grid = solid_at(rise, pallet)
    view = np.zeros_like(grid)
    for e in s.EYES:
        view |= seen_by(grid, e)
    outline = (gx > s.X0) & (gx < s.X1) & (np.abs(gy) < s.W / 2)
    for q in (1, -1):
        outline |= (gx > s.TIP - 5) & (gx <= s.X0) & (np.abs(gy - q * s.MID) < 80)
    outline |= (gx > 610) & (gx <= s.X0) & (np.abs(gy) < 266)
    if pallet:
        outline |= (np.abs(gx) < 600) & (np.abs(gy) < 400)
    near = (gx > s.TIP - 1000) & (gx < s.X1 + 1000) & (np.abs(gy) < 1300)
    blind = near & ~view & ~outline & ~grid
    d = distance_transform_edt(np.pad(blind, 1)) * STEP
    k = np.unravel_index(d.argmax(), d.shape)
    k = (min(k[0], nx) - 1, min(k[1], ny) - 1)
    back = blind & (gx > s.X1)
    return {"durum": name, "en geniş kör yer çapı mm": round(2 * d.max()), "yeri": [int(gx[k]), int(gy[k])], "arkada kör alan cm2": int(back.sum() * STEP**2 / 100), "resim": blind, "gör": view, "dolu": grid}


if __name__ == "__main__":
    CASE = {"bos": (30, False, "boş, çatal 30 mm yukarıda"), "yuklu": (s.RISE, True, "palet yüklü")}  # one case per run, so both can run side by side
    which = sys.argv[1]
    a = [study(*CASE[which])]
    from PIL import Image
    im = [np.where(r["dolu"][..., None], (200, 40, 40), np.where(r["resim"][..., None], (240, 180, 0), np.where(r["gör"][..., None], (40, 110, 70), (30, 32, 38)))).astype("uint8") for r in a]
    Image.fromarray(np.concatenate([np.rot90(i) for i in im], 0)).save(HERE / f"data/gorus-{which}.png")
    keep = [{k: v for k, v in r.items() if k not in ("resim", "gör", "dolu")} for r in a]
    (HERE / f"data/gorus-{which}.json").write_text(json.dumps(keep, indent=1, ensure_ascii=False) + "\n")
    print(*keep, sep="\n")
