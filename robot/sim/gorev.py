"""One order from start to end: find the pallet with the camera, line up, check at the door, go in, lift, carry round a corner, set down, leave.
The software only knows its own wheels, its camera, the oil pressure and a noisy map position. Truth is used for the score alone.
gorev.py SEED prints one run. gorev.py SEED kayit writes data/kosu.json for the 3D page."""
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
wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi


def into(frame, p):
    """Pose p seen from a frame, both (x, y, angle)."""
    c, n = math.cos(frame[2]), math.sin(frame[2])
    dx, dy = p[0] - frame[0], p[1] - frame[1]
    return np.array([c * dx + n * dy, -n * dx + c * dy, wrap(p[2] - frame[2])])


def out(frame, p):
    c, n = math.cos(frame[2]), math.sin(frame[2])
    return np.array([frame[0] + c * p[0] - n * p[1], frame[1] + n * p[0] + c * p[1], wrap(p[2] + frame[2])])


class Track:
    """Straights and arcs for the point between the load wheels, body first."""

    def __init__(self, start, parts):
        ks = []
        for kind, *q in parts:
            length = q[0] if kind == "düz" else abs(q[1]) * q[0]
            ks += [0.0 if kind == "düz" else math.copysign(1 / q[0], q[1])] * round(length / 0.01)
        ks = np.convolve(np.pad(ks, 35, "edge"), np.ones(71) / 71, "valid")  # the bend grows over 0.7 m, so the steering can follow
        self.p, (x, y, a) = [], start
        for k in ks:
            self.p.append((x, y, a, k))
            a += k * 0.005
            x, y = x + 0.01 * math.cos(a), y + 0.01 * math.sin(a)
            a += k * 0.005
        self.p.append((x, y, a, 0.0))
        self.p = np.array(self.p)
        self.i = 0

    def near(self, x, y):
        lo, hi = max(0, self.i - 60), self.i + 60
        q = self.p[lo:hi]
        self.i = lo + int(((q[:, 0] - x) ** 2 + (q[:, 1] - y) ** 2).argmin())
        return self.p[self.i], (len(self.p) - 1 - self.i) * 0.01


class Software:
    def __init__(self, plant, cam, rng, start, order, drop):
        self.p, self.cam, self.rng = plant, cam, rng
        self.scale, self.steer_off = 1 + rng.normal(0, 0.003), math.radians(rng.normal(0, 0.15))  # A: wheel wear and steering zero
        self.E = np.array(start) + [*rng.normal(0, 0.015, 2), math.radians(rng.normal(0, 0.3))]
        self.order, self.drop = np.array(order), drop
        self.state, self.t, self.t0, self.log, self.seen, self.tries, self.rise = "bul", 0.0, 0.0, [], [], 0, 0.0
        self.pal, self.map_on = None, False
        self.bias, self.again = math.radians(rng.normal(0, 0.05)), 0  # A: gyro drift in rad/s after its zero at standstill

    def go(self, state):
        self.log.append((round(self.t, 2), state))
        self.state, self.t0 = state, self.t

    def front(self):
        x = s.lever(self.rise / MM)[1] * MM
        return x, D_X - x

    def drive(self, v, turn, lift=None):
        """v of the point between the load wheels along the robot's +x, turn in rad/s."""
        _, L = self.front()
        side = turn * L
        st = math.atan2(side, v) if v > 0 else math.atan2(-side, -v) if v < 0 else math.copysign(math.pi / 2, side) if abs(turn) > 1e-4 else self.p.steer
        u = math.hypot(v, side) * (1 if v >= 0 else -1)
        lag = abs(st - self.p.steer)
        self.p.command(u * max(0.15, math.cos(min(lag, 1.5))), st - self.steer_off * 0, lift)

    def follow(self, e, da, v, k=0.0, soft=2.0, most=0.45, quick=2.2):
        want = -math.copysign(1, v) * math.atan(soft * e)
        want = max(-most, min(most, want))
        self.drive(v, v * k + quick * wrap(want - da) * min(1.0, abs(v) / 0.12))

    def odometry(self, dt):
        d = self.p.d
        u = d.qvel[self.p.va["cekis"]] * D_R * self.scale
        st = d.qpos[self.p.qa["yon"]] + self.steer_off
        _, L = self.front()
        v = u * math.cos(st)
        turn = d.qvel[self.p.va["robot"] + 5] + self.bias + self.rng.normal(0, math.radians(0.1))  # gyro: the wheels scrub in tight turns and cannot tell the angle
        xf = self.front()[0]
        a = self.E[2] + turn * dt / 2
        # the point between the wheels has no sideways speed, the origin sits xf behind it
        self.E[0] += (v * math.cos(a) + turn * xf * math.sin(a)) * dt
        self.E[1] += (v * math.sin(a) - turn * xf * math.cos(a)) * dt
        self.E[2] = wrap(self.E[2] + turn * dt)

    def look(self):
        guess = into(self.E, self.pal if self.pal is not None else self.order)
        g = goz.find_pallet(self.cam.cloud(self.p.d), guess, 0.30 if self.pal is None else 0.10)
        if g is None:
            return False
        far = abs(g[0] + 0.0)
        q = out(self.E, g)
        self.seen.append((q, 1 / (0.15 + far) ** 2))
        self.seen = self.seen[-25:]
        P = np.array([a for a, _ in self.seen])
        W = np.array([b for _, b in self.seen]) * np.linspace(0.5, 1, len(self.seen))
        self.pal = np.array([*(P[:, :2] * W[:, None]).sum(0) / W.sum(), math.atan2((np.sin(P[:, 2]) * W).sum(), (np.cos(P[:, 2]) * W).sum())])
        return True

    def tick(self, dt):
        self.t += dt
        self.odometry(dt)
        age, k = self.t - self.t0, round(self.t / dt)
        self.rise = float(self.p.d.qpos[self.p.qa["kalkis"]])
        if self.map_on and k % 25 == 0:  # A: map position from the scanners, 10 mm and 0.15 degree
            m = self.p.pose()[0] + [*self.rng.normal(0, 0.010, 2), math.radians(self.rng.normal(0, 0.15))]
            e = m - self.E
            e[2] = wrap(e[2])
            self.E += 0.25 * e
        xf = self.front()[0]
        F = out(self.E, (xf, 0, 0))
        st = self.state
        if st == "bul":
            self.drive(0, 0)
            if k % 10 == 0 and self.look() and len(self.seen) >= 5:
                self.go("yanaş")
            elif age > 4:  # nothing seen: creep closer along the ordered line
                q = into(self.order, F)
                self.follow(q[1], q[2], -0.10)
                if age > 14:
                    self.go("vazgeç")
        elif st in ("yanaş", "gir", "geri"):
            if k % 10 == 0 and st != "geri":
                self.look()
            q, me = into(self.pal, F), into(self.pal, self.E)
            if st == "yanaş":
                left = me[0] - DOOR
                self.follow(q[1], q[2], -max(0.08, min(s.BLIND_V, 0.6 * left + 0.05)), soft=2.6)
                if left <= 0:
                    tip = me[1] + (s.TIP * MM) * math.sin(me[2])
                    self.door = (tip * 1000, me[1] * 1000, math.degrees(me[2]))
                    if abs(tip) < 0.009 and abs(math.degrees(me[2])) < 0.7:
                        self.go("gir")
                    else:
                        self.tries += 1
                        self.go("geri" if self.tries < 5 else "vazgeç")
            elif st == "gir":
                left = me[0] - 0.002
                self.follow(q[1], q[2], -max(0.03, min(0.15, 0.8 * left)), soft=3.0, most=0.03, quick=3.0)
                if left <= 0:
                    self.go("kaldır")
            else:
                self.follow(q[1], q[2], 0.25, soft=1.5)
                if me[0] > DOOR + 0.9:
                    self.go("yanaş")
        elif st == "kaldır":
            self.drive(0, 0, s.RISE * MM if age > 0.6 else 0.0)
            if self.rise > 0.105 and age > 5.5:
                self.map_on = True
                bar = self.p.d.actuator_force[self.p.a["kalkis"]] / w.RAM_A / 1e5
                self.weighs = bar * 1e5 * w.RAM_A / 9.81 - w.M["up"]["m"] * w.SPREAD
                self.go("taşı" if self.weighs > 20 else "vazgeç")
                self.track = Track(*self.drop["yol"])
        elif st == "taşı":
            (x, y, a, kap), left = self.track.near(F[0], F[1])
            e = -math.sin(a) * (F[0] - x) + math.cos(a) * (F[1] - y)
            ahead = self.track.p[self.track.i : self.track.i + 80, 3]
            v = s.SPEED if not np.any(ahead) else 0.65
            v = min(v, math.sqrt(2 * 0.25 * max(0.0, left)) + 0.03)
            soon = self.track.p[min(len(self.track.p) - 1, self.track.i + round(abs(v) * 12)), 3]  # look 0.12 s ahead for the steering
            self.follow(e, wrap(F[2] - a), v, soon, soft=1.6)
            if left <= 0.01:
                self.go("bırakmaya git")
        elif st == "bırakmaya git":
            T = self.drop["yer"]
            q, me = into(T, F), into(T, self.E)
            self.follow(q[1], q[2], -max(0.04, min(0.25, 0.7 * me[0])), soft=2.8, most=0.2, quick=3.0)
            if me[0] < 0.30 and self.again < 3 and not getattr(self, "fine", False):  # look before the last bit: crooked means forward and once more
                self.fine = abs(me[1]) < 0.012 and abs(math.degrees(me[2])) < 1.0
                if not self.fine:
                    self.again += 1
                    self.go("düzelt")
            if me[0] <= 0.003:
                self.go("indir")
        elif st == "düzelt":
            q = into(self.drop["yer"], F)
            self.follow(q[1], q[2], 0.30, soft=2.0, most=0.25)
            if into(self.drop["yer"], self.E)[0] > 1.7:
                self.go("bırakmaya git")
        elif st == "indir":
            self.drive(0, 0, 0.0 if age > 0.6 else None)
            if self.rise < 0.001 and age > 4:
                self.base = into(self.E, out(self.E, (0, 0, 0)))
                self.leave = self.E.copy()
                self.go("çık")
        elif st == "çık":
            q = into(self.leave, F)
            self.follow(q[1], q[2], 0.30, soft=2.0, most=0.05)
            if into(self.leave, self.E)[0] > 1.5:
                self.go("bitti")
        else:
            self.drive(0, 0)
        return self.state


D_X, D_R = s.DRIVE["x"] * MM, s.DRIVE["r"] * MM
DOOR = 0.6 + 0.07 - s.TIP * MM  # tips 70 mm before the face
FORK = ("catal_sol", "catal_sag", "burun_sol", "burun_sag")


def scene(seed, hard=False, odd=None):
    """odd: what stands there instead of the ordered pallet: yok (nothing), yan (turned by 90 degrees), koli (a carton), uzak (0.9 m beside)."""
    r = np.random.default_rng(seed)
    pal = (r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), r.uniform(-5, 5))  # the order says (0, 0, 0)
    a = math.radians(r.uniform(-14, 14))
    start = np.array([r.uniform(2.35, 2.75), r.uniform(-0.45, 0.45), a])
    load = float(r.choice([r.uniform(80, 500), r.uniform(500, 1100), r.uniform(1100, 1475)]))
    high = r.uniform(0.5, 1.5)
    cg = (r.uniform(-0.06, 0.06), r.uniform(-0.05, 0.05))
    env = {"yük kg": round(load), "yük boyu m": round(high, 2), "sürtünme": round(r.uniform(0.35, 0.5) if hard else r.uniform(0.5, 0.8), 2), "eğim %": [round(v, 2) for v in r.uniform(-1, 1, 2) * (2 if hard else 1)], "derz mm": round(r.uniform(1, 3), 1)}
    gaps = r.uniform(0.12, 0.45, 2)
    put = {None: pal, "yok": (8, 8, 0), "yan": (*pal[:2], pal[2] + 90), "koli": (8, 8, 0), "uzak": (pal[0], pal[1] + 0.9 * r.choice([-1, 1]), pal[2])}[odd]
    things = [w.pallet("palet", put, load, r, cg, high, tol=3.0)]
    if odd == "koli":
        things.append(f'<body name="koli" pos="0 {pal[1]:.3f} 0">{w.box("palet_koli", (-600, 600), (-400, 400), (0, 900), "class=" + chr(34) + "wood" + chr(34))}</body>')
    for n, q, g in (("komsu1", 1, gaps[0]), ("komsu2", -1, gaps[1])):
        if r.random() < 0.7 and odd is None:
            things.append(w.pallet(n, (r.uniform(-0.1, 0.1), pal[1] + q * (0.86 + g), r.uniform(-3, 3)), 400, r, high=r.uniform(0.3, 1.2), free=False))
    turn = float(r.choice([-1, 1]))
    m = w.world((start[0], start[1], math.degrees(a)), things, mu=env["sürtünme"], slope=env["eğim %"], lips=[(1.5, env["derz mm"]), (4.4, env["derz mm"])])
    xf1 = s.lever(s.RISE)[1] * MM
    R, first, last = 1.6, 3.0, 2.7
    parts = [("düz", first), ("yay", R, turn * math.pi / 2), ("düz", last)]
    end = Track((xf1, 0, 0), parts).p[-1]
    stop = out((end[0], end[1], end[2]), (-xf1, 0, 0))  # robot pose at the end of the track
    place = out(stop, (-1.3, 0, 0))
    return m, r, start, {"yol": ((xf1, 0, 0), parts), "yer": place}, env, pal


def run(seed, record=False, limit=120.0, hard=False, odd=None):
    m, r, start, drop, env, pal = scene(seed, hard, odd)
    P = w.Plant(m)
    cam = goz.Camera(m, r, 2.5 if hard else 1.0)
    if hard:  # a badly calibrated camera with more noise and lost points
        cam.off, cam.rot = cam.off * 2, cam.rot * 2
    for _ in range(250):
        P.step()
    sw = Software(P, cam, r, start, (0, 0, 0), drop)
    fork = {m.geom(n).id for n in FORK}
    mine = {g for g in range(m.ngeom) if m.body_rootid[m.geom_bodyid[g]] == m.body("robot").id}
    kin = {g for g in range(m.ngeom) if m.geom(g).name.startswith("palet_")}
    near = {g for g in range(m.ngeom) if m.geom(g).name.startswith("komsu")}
    MINE, KIN, NEAR = (np.isin(np.arange(m.ngeom), list(q)) for q in (mine, kin, near))
    first = P.pose("palet")[0]
    touch, hit, worst_tilt, slip, clear, film = 0.0, 0.0, 0.0, 0.0, None, []
    held, f = None, np.zeros(6)
    while sw.t < limit and sw.state not in ("bitti", "vazgeç"):
        st = sw.tick(0.02)
        for _ in range(10):
            P.step()
            if not P.d.ncon:
                continue
            a, b = P.d.contact.geom.T  # every step of the physics, a short knock counts as well
            for k in np.nonzero(MINE[a] & (KIN | NEAR)[b] | MINE[b] & (KIN | NEAR)[a] | NEAR[a] & KIN[b] | NEAR[b] & KIN[a])[0]:
                g = {int(a[k]), int(b[k])}
                mujoco.mj_contactForce(m, P.d, k, f)
                if g & near:
                    hit = max(hit, f[0])
                elif st in ("gir", "yanaş", "geri", "bul") or odd:  # any part of the robot
                    touch = max(touch, f[0])
        rp, pp = P.pose()[0], P.pose("palet")[0]
        if st == "kaldır" and clear is None:
            rel = into(rp, pp)
            at = [abs(rel[1] + x * math.sin(rel[2])) for x in (s.TIP * MM - rel[0], 0.6)]
            clear = (33.5 - max(at) * 1000, math.hypot(*(pp - first)[:2]) * 1000, rel)
        if st == "taşı":
            held = into(rp, pp) if held is None else held
        if st in ("taşı", "bırakmaya git", "düzelt"):
            worst_tilt = max(worst_tilt, P.tilt("palet"))
            slip = max(slip, 1000 * math.hypot(*(into(rp, pp) - held)[:2])) if held is not None else 0
        if record and round(sw.t / 0.02) % 2 == 0:
            z = P.pose("palet")[1]
            film.append([round(v, 4) for v in (*rp, sw.rise, float(P.d.qpos[P.qa["yon"]]), *pp, z)] + [st])
    pp = P.pose("palet")[0]
    err = into(drop["yer"], pp)
    ok = sw.state == "bitti" and hit < 1 and touch < 5 and worst_tilt < 3 and abs(err[2]) < math.radians(3) and abs(err[1]) < 0.05 and abs(err[0]) < 0.05 and slip < 20
    res = {"seed": seed, "başarılı": bool(ok), "son": sw.state, "süre s": round(sw.t, 1), "deneme": sw.tries + 1, "bırakma düzeltme": sw.again, "palete değme N": round(touch), "komşuya değme N": round(hit),
           "girince yan pay mm": None if clear is None else round(clear[0], 1), "paleti itme mm": None if clear is None else round(clear[1], 1),
           "bırakma hatası mm": [round(err[0] * 1000), round(err[1] * 1000)], "bırakma açı hatası": round(math.degrees(err[2]), 2), "paletin çatalda kayması mm": round(slip, 1), "en çok eğim": round(worst_tilt, 2),
           "ölçülen yük kg": round(getattr(sw, "weighs", 0)), **env}
    if record:
        res["günlük"] = sw.log
    return res, film


if __name__ == "__main__":
    seed = int(sys.argv[1])
    res, film = run(seed, "kayit" in sys.argv)
    print(json.dumps(res, ensure_ascii=False))
    if film:
        m, *_, drop, env, pal = scene(seed)
        near = [[round(float(v), 3) for v in (*m.body(n).pos[:2], 2 * math.atan2(m.body(n).quat[3], m.body(n).quat[0]))] for n in ("komsu1", "komsu2") if mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n) >= 0]
        (HERE.parent / "data/kosu.json").write_text(json.dumps({"seed": seed, "adım": 0.04, "sonuç": res | {"günlük": None}, "hedef": [round(float(v), 3) for v in drop["yer"]], "komşu": near, "satır": film}, ensure_ascii=False, separators=(",", ":")))
