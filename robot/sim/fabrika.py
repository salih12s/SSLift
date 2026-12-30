"""The two factory runs of the film: a finished pallet from the line to the dock, and material from the store to a machine.
Same plant, camera and software as gorev.py, only the way is longer. fabrika.py A|B SEED [kayit] writes data/kosu-fabrika-A.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import dunya as w
import gorev
import spec as s

MM, Q = 1e-3, math.pi / 2
WAY = {
    "A": (("düz", 4.2), ("yay", 1.6, -Q), ("düz", 9.0), ("yay", 1.6, Q), ("düz", 9.0), ("yay", 1.6, Q), ("düz", 2.7)),
    "B": (("düz", 3.4), ("yay", 1.6, Q), ("düz", 6.0), ("yay", 1.6, Q), ("düz", 2.7)),
}
LOAD = {"A": (620.0, 1.1), "B": (480.0, 0.9)}


def scene(name):
    def make(seed, hard=False, odd=None):
        r = np.random.default_rng(seed)
        pal = (r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), r.uniform(-4, 4))
        a = math.radians(r.uniform(-10, 10))
        start = np.array([r.uniform(2.35, 2.75), r.uniform(-0.4, 0.4), a])
        load, high = LOAD[name]
        env = {"yük kg": load, "yük boyu m": high, "sürtünme": round(r.uniform(0.5, 0.8), 2), "eğim %": [round(v, 2) for v in r.uniform(-1, 1, 2)]}
        m = w.world((start[0], start[1], math.degrees(a)), [w.pallet("palet", pal, load, r, (r.uniform(-0.05, 0.05), r.uniform(-0.04, 0.04)), high, tol=3.0)], mu=env["sürtünme"], slope=env["eğim %"])
        xf1 = s.lever(s.RISE)[1] * MM
        end = gorev.Track((xf1, 0, 0), WAY[name]).p[-1]
        place = gorev.out(gorev.out(tuple(end[:3]), (-xf1, 0, 0)), (-1.3, 0, 0))
        return m, r, start, {"yol": ((xf1, 0, 0), WAY[name]), "yer": place}, env, pal
    return make


if __name__ == "__main__":
    name, seed, keep = sys.argv[1], int(sys.argv[2]), "kayit" in sys.argv
    gorev.scene = scene(name)
    res, film = gorev.run(seed, keep, 200.0)
    print(json.dumps(res, ensure_ascii=False))
    if keep:
        yer = gorev.scene(seed)[3]["yer"]
        (HERE.parent / f"data/kosu-fabrika-{name}.json").write_text(json.dumps({"seed": seed, "adım": 0.04, "sonuç": {k: v for k, v in res.items() if k != "günlük"}, "hedef": [round(float(v), 3) for v in yer], "komşu": [], "satır": film}, ensure_ascii=False))
