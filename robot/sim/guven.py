"""Does the robot stop before it touches a person? Physics with real braking, scanners by rays, delays from hesap.py.
Four situations: with a pallet body first, empty body first, empty forks first, with a pallet forks first at walking-in speed where the scanners cannot see.
A person stands in the way, steps in from the side, or walks at the robot at 1.6 m/s and never stops by itself. Every touch counts, also one with a robot that already stands. The speed of the robot at the first touch is kept beside it.
Two layers: at 2.9 m the robot slows to 0.5 m/s, in the protective field the brake falls in. Forks first, a distance sensor in each fork tip (45 degrees, not a safety part) looks out through the pallet.
guven.py 5 01 runs 5 places for the cases 0 and 1 and writes data/guven-01.json"""
import json
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import dunya as w
import goz
import spec as s

MM = 1e-3
H = json.loads((HERE.parent / "data/hesap.json").read_text())["durma"]
SCAN, CTRL, BRAKE = 0.070, 0.038, 0.150  # s: scanner answer, safety controller with contactor, brake closing (as in hesap.py)
WALK = 1.6  # m/s, walking speed used for protective fields
WARN, SLOW = 2.9, 0.5  # m from the outline, m/s
TIP_SEE = 0.55  # m before the fork tips
SIDE = 0.10  # m of field beside the outline
CASES = {  # speed along the robot's x, pallet, length of the protective field ahead in m
    "yüklü, gövde önde": (1.2, True, H["yüklü, gövde önde"]["koruma alanı mm"] * MM),
    "boş, gövde önde": (1.2, False, H["boş, gövde önde"]["koruma alanı mm"] * MM),
    "boş, çatal önde": (-1.0, False, H["boş, çatal önde"]["koruma alanı mm"] * MM),
    "yüklü, çatal önde": (-0.3, True, H["yüklü, çatal önde"]["koruma alanı mm"] * MM),
}


def run(case, how, y, seed):
    v, loaded, field = CASES[case]
    r = np.random.default_rng(seed)
    d0 = 5.0 if abs(v) > 0.5 else 2.2
    nose = s.X1 * MM if v > 0 else (s.TIP - 5) * MM if not loaded else -0.6
    sx = nose + math.copysign(d0, v)
    m = w.world((0, 0, 0), [w.pallet("palet", (0, 0, 0) if loaded else (9, 9, 0), 1475, high=1.2)], people=[(sx, y if how != "yandan" else 2.5)], mu=r.uniform(0.5, 0.8), slope=(math.copysign(1.0, v) * r.uniform(-1, 1), 0))
    P = w.Plant(m)
    P.command(0, 0, s.RISE * MM if loaded else 0.03)
    P.lift = P.lift_to
    P.d.qpos[P.qa["kalkis"]] = P.lift
    a, xf = s.lever(P.lift / MM)
    for n in ("sol", "sag"):
        P.d.qpos[m.joint(f"kol_{n}").qposadr[0]] = a - s.lever(0)[0]
        P.d.qpos[m.joint(f"cift_{n}").qposadr[0]] = -(a - s.lever(0)[0])
    if loaded:
        P.d.qpos[m.joint("palet").qposadr[0] + 2] = P.lift - 0.0125
    for _ in range(500):
        P.step()
    scan = goz.Scanners(m)
    man = m.body("insan0").mocapid[0]
    parts = {m.geom(f"insan0{c}").id for c in "abc"}
    seen_at, stop_at, touch, gap, slow_at = None, None, False, 9.0, None
    fan = np.radians(np.linspace(-22.5, 22.5, 16))
    tip_rays = np.stack([-np.cos(fan), np.sin(fan), np.zeros(16)], 1)
    kiz = m.body("kizak").id
    dist, hits = np.zeros(16), np.zeros(16, np.int32)
    now = abs(v)
    # side entry: aimed to reach the middle of the path when the robot nose would be at a random distance
    reach = r.uniform(0.2, 1.0) * field + 0.4
    start = P.pose()[0][0]
    t, dt = 0.0, m.opt.timestep
    k = 0
    while t < 14:
        p, _ = P.pose()
        if stop_at is None or t < stop_at:
            if slow_at is not None and t > slow_at + SCAN + 0.05:
                now = min(now, max(SLOW, now - 1.0 * dt))
            P.command(math.copysign(now, v), max(-0.3, min(0.3, -math.copysign(1, v) * 0 - 1.2 * p[1] * math.copysign(1, v) - 1.5 * p[2] * 1.0)))
        elif not P.brake:
            P.brake = True
        x_nose = p[0] + nose
        pos = P.d.mocap_pos[man]
        if how == "yürüyor":
            pos[0] -= math.copysign(WALK, v) * dt  # never stops, never steps aside
        elif how == "yandan" and abs(sx - x_nose) - reach < abs(v) * 2.5 / WALK:
            pos[1] = max(y, pos[1] - WALK * dt)
        if k % 20 == 0 and seen_at is None:  # every 40 ms
            q = scan.points(P.d)
            lo, hi = (s.X1 * MM, s.X1 * MM + field) if v > 0 else ((s.TIP - 5) * MM - field, 0.55)
            half = 0.40 + SIDE if v > 0 or loaded else 0.40 + SIDE
            hit = (q[:, 0] > lo) & (q[:, 0] < hi) & (np.abs(q[:, 1]) < half)
            if v < 0:
                hit &= ~((q[:, 0] > (s.TIP - 20) * MM) & (np.abs(q[:, 1]) < (s.OUT + 10) * MM))  # own forks
                if loaded:
                    hit &= ~((np.abs(q[:, 0]) < 0.62) & (np.abs(q[:, 1]) < 0.42))  # own pallet
            wlo, whi = (s.X1 * MM, s.X1 * MM + WARN) if v > 0 else ((s.TIP - 5) * MM - 1.6, 0.55)
            near = (q[:, 0] > wlo) & (q[:, 0] < whi) & (np.abs(q[:, 1]) < 0.6)
            if v < 0:
                near &= ~((q[:, 0] > (-0.62 if loaded else (s.TIP - 20) * MM)) & (np.abs(q[:, 1]) < (0.42 if loaded else 0.28)))
            if near.sum() >= 2 and slow_at is None:
                slow_at = t
            tip = False
            if v < 0:
                R, o = P.d.xmat[kiz].reshape(3, 3), P.d.xpos[kiz]
                for side in (1, -1):
                    mujoco.mj_multiRay(m, P.d, o + R @ np.array([(s.TIP - 6) * MM, side * s.MID * MM, 0.048]), (tip_rays @ R.T).ravel(), np.array([0, 0, 0, 1, 1, 0], np.uint8), 1, -1, hits, dist, None, 16, 2.0)
                    tip |= bool(((hits >= 0) & (dist < TIP_SEE)).any())
            if hit.sum() >= 2 or tip:
                how_seen = "tarayıcı" if hit.sum() >= 2 else "çatal ucu"
                seen_at = t
                stop_at = t + SCAN + CTRL + BRAKE
        speed = abs(P.d.qvel[0])  # before the step, a hit already slows the robot down inside it
        P.step()
        k += 1
        t += dt
        for i in range(P.d.ncon):
            if parts & set(int(g) for g in P.d.contact[i].geom):
                touch = True
        edge = (sx if how != "yürüyor" else pos[0]) - (P.pose()[0][0] + nose)
        if abs(P.d.mocap_pos[man][1]) < 0.5:
            gap = min(gap, abs(edge) - 0.05)
        if (stop_at and t > stop_at + 0.3 and speed < 0.01 and t > (seen_at or 0) + 1.2) or touch:
            break
    return {"durum": case, "insan": how, "yan m": round(y, 2), "gördü": seen_at is not None, "değdi": bool(touch), "gören": how_seen if seen_at is not None else "-", "kalan boşluk mm": round(float(gap) * 1000) if not touch else 0, "dururken değen": bool(touch and speed <= 0.02), "değme hızı m/s": round(float(speed), 2) if touch else 0.0}


if __name__ == "__main__":
    n, pick = int(sys.argv[1]), [list(CASES)[int(k)] for k in sys.argv[2]]
    rows, seed = [], 1000 * int(sys.argv[2])
    for case in pick:
        for how in ("duruyor", "yandan", "yürüyor"):
            for y in np.linspace(-0.35, 0.35, n):
                seed += 1
                rows.append(run(case, how, float(y), seed))
            q = rows[-n:]
            print(f"{case:20s} {how:8s} en yüksek değme hızı {max(a['değme hızı m/s'] for a in q)}, değdi {sum(a['değdi'] for a in q)}/{n}, görmedi {sum(not a['gördü'] for a in q)}, en az boşluk {min(a['kalan boşluk mm'] for a in q)} mm", flush=True)
    (HERE.parent / "data" / f"guven-{sys.argv[2]}.json").write_text(json.dumps(rows, indent=0, ensure_ascii=False) + "\n")
