"""Stress colours of the solid models from the last kati.py run. Writes SSLift-dayanim.png. Calculation only."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kati

TOP = 200
map_ = matplotlib.colormaps["turbo"]


def draw(ax, name, case, view, scale=1.0):
    p = kati.Part(name)
    m = kati.mises(np.load(kati.WORK / f"{name}.out.npz")["STRESS"][case])
    tri = p.tri[:, :3]
    v = p.x[tri]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None]
    mid = v.mean(axis=1)
    e, a = np.radians(view)
    eye = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = 0.62 + 0.38 * np.abs(n @ np.array([0.35, 0.5, 0.79]))
    c = map_(np.clip(m[tri].mean(axis=1) / TOP, 0, 1))
    c[:, :3] *= light[:, None]
    ax.add_collection3d(Poly3DCollection(v, facecolors=c, edgecolors=c, linewidths=0.15, clip_on=False))
    lo, hi = p.x.min(axis=0), p.x.max(axis=0)
    ax.set(xlim=(lo[0], hi[0]), ylim=(lo[1], hi[1]), zlim=(lo[2], hi[2]))
    ax.set_box_aspect(hi - lo, zoom=scale)
    ax.view_init(*view)
    ax.set_axis_off()


plt.rcParams.update({"font.size": 13, "text.color": "#f3f4f6"})
fig = plt.figure(figsize=(14, 7), facecolor="#14171c")
a = fig.add_axes((-0.02, 0.0, 0.72, 0.95), projection="3d", facecolor="#14171c")
draw(a, "catal", 0, (-28, 62), 1.12)
b = fig.add_axes((0.66, 0.24, 0.32, 0.55), projection="3d", facecolor="#14171c")
draw(b, "kol", 0, (22, 125), 0.95)
fig.text(0.03, 0.93, "Çatal ve kaldırma kızağı, alttan (1.500 kg, yük 50 mm yanda, darbe payı 1,25)")
fig.text(0.71, 0.80, "Kaldırma kolu")
bar = fig.colorbar(matplotlib.cm.ScalarMappable(matplotlib.colors.Normalize(0, TOP), map_), cax=fig.add_axes((0.71, 0.15, 0.24, 0.025)), orientation="horizontal", extend="max")
bar.set_label("gerilme, MPa (çelik sınırı: çatal 355, kol 700)", color="#f3f4f6")
bar.ax.tick_params(colors="#f3f4f6")
fig.savefig(HERE / "SSLift-dayanim.png", dpi=110, facecolor=fig.get_facecolor())
