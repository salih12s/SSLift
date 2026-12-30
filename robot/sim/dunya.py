"""Physics world for SSLift in MuJoCo: the robot with its real masses, wheels, lift linkage and sprung drive, and EPAL pallets on the floor. Metres, kg, N.
Robot frame = drawing frame of spec.py: origin where the pallet middle is when the forks are fully in, forks point to -x, z = 0 on the floor.
Simplified: solid boxes for the forks, levers follow the lift height by a fitted curve instead of the pull bars, load tied to its pallet."""
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import spec as s

MM = 1e-3
M, SPREAD = s.MASS, 1.10
D, C = s.DRIVE, s.CASTOR
RAM_A = math.pi / 4 * s.RAM["d"] ** 2 * 1e-6
PRESS_ARM = (1010 - s.PRESS["pivot"]) / (D["x"] - s.PRESS["pivot"])
SPRING = 2 * s.PRESS["spring"] * (1030 - s.PRESS["pivot"]) / (D["x"] - s.PRESS["pivot"])
PRESS_A = 2 * math.pi / 4 * s.PRESS["ram_d"] ** 2 * 1e-6 * PRESS_ARM
GEAR_N = D["force"]  # rated pull, N
LEAD = 0.032


def box(name, x, y, z, more=""):
    c = [(a + b) / 2 * MM for a, b in (x, y, z)]
    h = [(b - a) / 2 * MM for a, b in (x, y, z)]
    return f'<geom name="{name}" type="box" pos="{c[0]:.5f} {c[1]:.5f} {c[2]:.5f}" size="{h[0]:.5f} {h[1]:.5f} {h[2]:.5f}" {more}/>'


def inertia(m, pos, size):
    a, b, c = size
    return f'<inertial pos="{pos[0]:.4f} {pos[1]:.4f} {pos[2]:.4f}" mass="{m:.3f}" diaginertia="{m * (b * b + c * c) / 12:.4f} {m * (a * a + c * c) / 12:.4f} {m * (a * a + b * b) / 12:.4f}"/>'


def pallet(name, pose, load, rng=None, cg=(0, 0), high=0.9, free=True, tol=0.0):
    """EPAL 1. tol: random size error in mm of blocks and boards, as in its data sheet."""
    e = (lambda: rng.uniform(-tol, tol)) if rng is not None and tol else (lambda: 0.0)
    g, k = [], 0
    look = 'class="wood"'
    top = 100 + abs(e())  # -0, +5 in the data sheet
    for y, w in ((-350, 100), (0, 145), (350, 100)):
        w += e()
        y += e() if y == 0 else 0
        g.append(box(f"{name}_t{k}", (-600, 600), (y - w / 2, y + w / 2), (0, 22), look))
        for x in (-600, -72.5, 455):
            k += 1
            g.append(box(f"{name}_b{k}", (x, x + 145), (y - w / 2, y + w / 2), (22, top), look))
        k += 1
    for x in (-600, -72.5, 455):
        k += 1
        g.append(box(f"{name}_c{k}", (x, x + 145), (-400, 400), (top, top + 22), look))
    g.append(box(f"{name}_d", (-600, 600), (-400, 400), (top + 22, top + 44), look))
    h = high * 1000
    g.append(box(f"{name}_yuk", (-595, 595), (-395, 395), (top + 44, top + 44 + h), 'class="cargo"'))
    m = 25 + load
    cz = (25 * 0.09 + load * (0.144 + high / 2)) / m
    inert = inertia(m, (cg[0] * load / m, cg[1] * load / m, cz), (1.2, 0.8, 0.144 + high))
    q = math.radians(pose[2])
    return f'<body name="{name}" pos="{pose[0]:.5f} {pose[1]:.5f} 0" quat="{math.cos(q / 2):.7f} 0 0 {math.sin(q / 2):.7f}">{"<freejoint name=" + chr(34) + name + chr(34) + "/>" if free else ""}{inert if free else ""}{"".join(g)}</body>'


def lever_curve():
    """Quartic of the lever angle over the lift height, and its worst error in degrees."""
    r = np.linspace(0, s.RISE, 200)
    a = np.arcsin((s.PIV_Z + r - s.WHEEL_R) / s.LEVER)
    p = np.polynomial.polynomial.polyfit(r * MM, a - a[0], 4, w=np.where((r < 1) | (r > s.RISE - 1), 20, 1))
    return p, math.degrees(np.abs(np.polynomial.polynomial.polyval(r * MM, p) - (a - a[0])).max())


def robot(pose):
    up, body = M["up"], M["body"]
    wheels, castor, drive = 8.0, 5.0, D["kg"]
    mb = body["m"] * SPREAD - drive - 2 * castor
    # middle of the body without drive and castors, so that the whole stays right
    bx = (body["m"] * SPREAD * body["x"] - drive * D["x"] - 2 * castor * C["x"]) / mb
    by = body["m"] * SPREAD * body["y"] / mb
    mu = (M["robot"]["m"] - body["m"]) * SPREAD - 2 * 4.4  # everything that moves up, with the wheels, without the levers that are added below
    a0, xf = s.lever(0)
    ex, ez = s.LEVER * math.cos(a0) * MM, -s.LEVER * math.sin(a0) * MM
    q = math.radians(pose[2])
    forks = ""
    levers = ""
    for n, t in (("sol", 1), ("sag", -1)):
        y = sorted((t * s.IN, t * s.OUT))
        forks += box(f"catal_{n}", (s.TIP + 50, s.ROOT), y, (s.UNDER, s.LOW), 'class="fork"')
        c = t * s.MID
        v = " ".join(f"{a * MM:.4f} {b * MM:.4f} {z * MM:.4f}" for a, b, z in [(s.TIP, c - 52, 36), (s.TIP, c + 52, 36), (s.TIP, c - 52, 60), (s.TIP, c + 52, 60), (s.TIP + 50, c - 80, 30), (s.TIP + 50, c + 80, 30), (s.TIP + 50, c - 80, 85), (s.TIP + 50, c + 80, 85)])
        MESH[n] = v
        forks += f'<geom name="burun_{n}" type="mesh" mesh="burun_{n}" class="fork"/>'
        ww = "".join(f'<body name="yt_{n}{k}" pos="{k * s.PAIR / 2 * MM:.4f} 0 0"><joint name="yt_{n}{k}" axis="0 1 0" armature="0.002"/><inertial pos="0 0 0" mass="0.9" diaginertia="0.0007 0.0008 0.0007"/><geom name="yt_{n}{k}" type="cylinder" size="{s.WHEEL_R * MM} {s.WHEEL_W / 2 * MM}" euler="90 0 0" class="wheel"/></body>' for k in (-1, 1))
        levers += f'''<body name="kol_{n}" pos="{s.PIV_X * MM} {c * MM:.4f} {s.PIV_Z * MM}"><joint name="kol_{n}" axis="0 1 0" armature="0.05"/><inertial pos="{ex / 2:.4f} 0 0" mass="1.6" diaginertia="0.002 0.004 0.004"/>
          <body name="cift_{n}" pos="{ex:.5f} 0 {ez:.5f}"><joint name="cift_{n}" axis="0 1 0" damping="1" armature="0.01"/><inertial pos="0 0 0" mass="1" diaginertia="0.001 0.002 0.002"/>{ww}</body></body>'''
    castors = "".join(f'''<body name="yan_{n}" pos="{C["x"] * MM} {t * C["y"] * MM} 0"><joint name="yan_{n}" axis="0 0 1" damping="0.4" frictionloss="0.6" armature="0.01"/><inertial pos="0.01 0 0.1" mass="{castor - 1.6}" diaginertia="0.01 0.01 0.01"/>
        <body pos="{C["off"] * MM} 0 {C["r"] * MM}"><joint name="yant_{n}" axis="0 1 0" armature="0.002"/><inertial pos="0 0 0" mass="1.6" diaginertia="0.003 0.004 0.003"/><geom name="yan_{n}" type="cylinder" size="{C["r"] * MM} {C["w"] / 2 * MM}" euler="90 0 0" class="wheel"/></body></body>''' for n, t in (("sol", 1), ("sag", -1)))
    return f'''<body name="robot" pos="{pose[0]:.5f} {pose[1]:.5f} 0" quat="{math.cos(q / 2):.7f} 0 0 {math.sin(q / 2):.7f}"><freejoint name="robot"/>{inertia(mb, (bx * MM, by * MM, body["z"] * MM), (0.75, 0.76, 0.25))}
      {box("govde_alt", (s.X0, s.X1), (-400, 400), (FOOT_Z, 126), 'class="shell"')}{box("govde_ust", (s.X0, s.X1), (-400, 400), (180, s.TOP), 'class="shell"')}
      {box("ray_sol", (650, 705), (215, 255), (40, 316), 'class="shell"')}{box("ray_sag", (650, 705), (-255, -215), (40, 316), 'class="shell"')}
      <body name="kizak"><joint name="kalkis" type="slide" axis="0 0 1" range="0 {s.RISE * MM}" armature="20" damping="400"/>{inertia(mu, (up["x"] * MM, 0, up["z"] * MM), (1.2, 0.5, 0.06))}{forks}{box("kizak", (612, 700), (-212, 212), (90, 250), 'class="fork"')}{levers}</body>
      <body name="tahrik" pos="{D["x"] * MM} 0 0"><joint name="yay" type="slide" axis="0 0 1" range="-0.012 0.012" damping="900"/><inertial pos="0 0 0.2" mass="{drive - 8}" diaginertia="0.3 0.3 0.3"/>
        <body name="yon"><joint name="yon" axis="0 0 1" range="-110 110" damping="20" armature="1.0"/><inertial pos="0 0 0.15" mass="4" diaginertia="0.05 0.05 0.05"/>
          <body name="cekis" pos="0 0 {D["r"] * MM}"><joint name="cekis" axis="0 1 0" armature="0.15"/><inertial pos="0 0 0" mass="4" diaginertia="0.015 0.022 0.015"/><geom name="cekis" type="cylinder" size="{D["r"] * MM} {D["w"] / 2 * MM}" euler="90 0 0" class="wheel"/></body></body></body>
      {castors}</body>'''


FOOT_Z = 34
MESH = {}


def world(pose, pallets, people=(), mu=0.7, slope=(0, 0), lips=(), extra=""):
    """slope: tilt of the floor in percent along x and y, done by turning gravity. lips: floor joints as (x, height in mm)."""
    r = robot(pose)
    p, _ = lever_curve()
    g = 9.81
    lip = "".join(f'<geom name="derz{k}" type="box" pos="{x:.3f} 0 0" size="0.012 6 {h * MM:.5f}" class="lip"/>' for k, (x, h) in enumerate(lips))
    man = "".join(f'<body name="insan{k}" mocap="true" pos="{x:.3f} {y:.3f} 0"><geom name="insan{k}a" type="cylinder" pos="0 0.09 0.45" size="0.05 0.45" class="man"/><geom name="insan{k}b" type="cylinder" pos="0 -0.09 0.45" size="0.05 0.45" class="man"/><geom name="insan{k}c" type="capsule" pos="0 0 1.25" size="0.17 0.3" class="man"/></body>' for k, (x, y) in enumerate(people))
    xml = f'''<mujoco><compiler angle="degree" autolimits="true"/><option timestep="0.002" integrator="implicitfast" cone="elliptic" impratio="8" gravity="{-slope[0] / 100 * g:.4f} {-slope[1] / 100 * g:.4f} {-g}" iterations="60"/>
    <default><geom solref="0.006 1" solimp="0.95 0.99 0.001"/>
      <default class="floor"><geom contype="1" conaffinity="0" friction="{mu} 0.005 0.0001" group="0"/></default>
      <default class="wheel"><geom contype="0" conaffinity="9" friction="{mu} 0.005 0.0001" group="1"/></default>
      <default class="lip"><geom contype="1" conaffinity="0" friction="{mu} 0.005 0.0001" group="0"/></default>
      <default class="fork"><geom contype="2" conaffinity="0" friction="0.6 0.005 0.0001" group="2"/></default>
      <default class="shell"><geom contype="2" conaffinity="0" friction="0.4 0.005 0.0001" group="1"/></default>
      <default class="wood"><geom contype="4" conaffinity="7" friction="0.5 0.005 0.0001" group="3"/></default>
      <default class="cargo"><geom contype="4" conaffinity="6" friction="0.4 0.005 0.0001" group="3"/></default>
      <default class="man"><geom contype="8" conaffinity="6" friction="0.5 0.005 0.0001" group="4"/></default></default>
    <asset>{"".join(f'<mesh name="burun_{n}" vertex="{v}"/>' for n, v in MESH.items())}</asset>
    <worldbody><geom name="zemin" type="plane" size="30 30 1" class="floor"/>{lip}{r}{"".join(pallets)}{man}{extra}</worldbody>
    <equality>{"".join(f'<joint joint1="kol_{n}" joint2="kalkis" polycoef="{" ".join(f"{c:.8g}" for c in p)}" solref="0.004 1" solimp="0.98 0.999 0.001"/>' for n in ("sol", "sag"))}</equality>
    <actuator><general name="kalkis" joint="kalkis" gainprm="4e6" biastype="affine" biasprm="0 -4e6 -6e4" forcerange="0 {s.PUMP["bar"] * 0.1 * math.pi / 4 * s.RAM["d"] ** 2:.0f}"/>
      <motor name="baski" joint="yay"/>
      <general name="yon" joint="yon" gainprm="6000" biastype="affine" biasprm="0 -6000 -500" forcerange="-180 180"/>
      <velocity name="cekis" joint="cekis" kv="400"/></actuator></mujoco>'''
    m = mujoco.MjModel.from_xml_string(xml)
    # the lift frame may slide on its own body only, the levers are held by the curve
    return m


class Plant:
    """The machine under its lowest layer: drives with limits, oil, press of the drive wheel, brake."""

    PEAK = 2.5  # A: short pull of the motor against the rated one

    def __init__(self, m, rate=math.radians(55)):
        self.m, self.d = m, mujoco.MjData(m)
        self.j = {n: m.joint(n) for n in ("robot", "kalkis", "yay", "yon", "cekis")}
        self.qa = {n: j.qposadr[0] for n, j in self.j.items()}
        self.va = {n: j.dofadr[0] for n, j in self.j.items()}
        self.a = {n: m.actuator(n).id for n in ("kalkis", "baski", "yon", "cekis")}
        self.rate, self.lift, self.steer, self.v, self.brake = rate, 0.0, 0.0, 0.0, False
        self.wheel_dof = [(m.joint(n).dofadr[0], s.WHEEL_R * MM) for n in ("yt_sol-1", "yt_sol1", "yt_sag-1", "yt_sag1")]
        self.castor_dof = [(m.joint(n).dofadr[0], C["r"] * MM) for n in ("yant_sol", "yant_sag")]
        self.steps = 0
        self.d.ctrl[self.a["baski"]] = -SPRING

    def command(self, v, steer, lift=None):
        """v: speed of the drive wheel along its own direction, steer in rad, lift target in m."""
        self.want = (v, steer, self.lift_to if lift is None else lift)
        self.lift_to = self.want[2]

    lift_to = 0.0
    want = (0.0, 0.0, 0.0)

    def step(self):
        d, dt = self.d, self.m.opt.timestep
        v, st, up = self.want
        lim = s.ACC * 1.0
        if self.brake:
            self.v = 0.0
            tau = s.DRIVE["brake"] * D["ratio"]
        else:
            self.v += float(np.clip(v - self.v, -1.2 * dt, lim * dt) if v * self.v >= 0 and abs(v) > abs(self.v) and v > 0 else np.clip(v - self.v, -lim * dt if v < 0 and abs(v) > abs(self.v) else -1.0 * dt, 1.0 * dt))
            tau = self.PEAK * GEAR_N * D["r"] * MM
        self.steer += float(np.clip(st - self.steer, -self.rate * dt, self.rate * dt))
        self.lift += float(np.clip(up - self.lift, -0.03 * dt, 0.026 * dt))
        f = max(0.0, d.actuator_force[self.a["kalkis"]])
        press = SPRING + PRESS_A * f / RAM_A
        d.ctrl[self.a["baski"]] = -press
        d.ctrl[self.a["kalkis"]] = self.lift
        d.ctrl[self.a["yon"]] = self.steer
        d.ctrl[self.a["cekis"]] = self.v / (D["r"] * MM)
        self.m.actuator_forcerange[self.a["cekis"]] = (-tau, tau)
        self.m.actuator_forcelimited[self.a["cekis"]] = 1
        if self.steps % 50 == 0:  # rolling resistance from the load on the wheels
            front = max(200.0, f * 0.7)
            for a, r in self.wheel_dof:
                self.m.dof_frictionloss[a] = s.CRR * front / 4 * r
            for a, r in self.castor_dof:
                self.m.dof_frictionloss[a] = s.CRR * 1500 * r
            self.m.dof_frictionloss[self.va["cekis"]] = s.CRR * press * D["r"] * MM
        mujoco.mj_step(self.m, d)
        self.steps += 1

    def pose(self, body="robot"):
        a = self.m.joint(body).qposadr[0]
        x, y, z, w, i, j, k = self.d.qpos[a : a + 7]
        return np.array([x, y, math.atan2(2 * (w * k + i * j), 1 - 2 * (j * j + k * k))]), z

    def tilt(self, body):
        a = self.m.joint(body).qposadr[0]
        w, i, j, k = self.d.qpos[a + 3 : a + 7]
        return math.degrees(math.acos(max(-1, min(1, 1 - 2 * (i * i + j * j)))))

    def loads(self):
        """Force on the floor under the wheels in kg: front, castors, drive."""
        out = {"on": 0.0, "yan": 0.0, "tahrik": 0.0}
        f = np.zeros(6)
        for k in range(self.d.ncon):
            c = self.d.contact[k]
            n = [self.m.geom(g).name for g in c.geom]
            if "zemin" not in n and not any(q.startswith("derz") for q in n):
                continue
            mujoco.mj_contactForce(self.m, self.d, k, f)
            o = n[0] if n[1] in ("zemin",) or n[1].startswith("derz") else n[1]
            for p, q in (("yt_", "on"), ("yan_", "yan"), ("cekis", "tahrik")):
                if o.startswith(p):
                    out[q] += f[0] / 9.81
        return out


if __name__ == "__main__":
    import time
    print("kol eğrisi en büyük hata", round(lever_curve()[1], 3), "derece")
    m = world((0, 0, 0), [pallet("palet", (0, 0, 0), s.LOAD - 25)])
    p = Plant(m)
    t = time.time()
    for k in range(5000):
        if k == 1000:
            print("boş", {a: round(b) for a, b in p.loads().items()}, "kg", round(sum(m.body_mass) - s.LOAD), "robot toplam")
            p.command(0, 0, s.RISE * MM)
        p.step()
    z = p.pose("palet")[1]
    print("kalkmış", {a: round(b) for a, b in p.loads().items()}, "palet yerden mm", round(z * 1000, 1), "kalkış mm", round(p.d.qpos[p.qa["kalkis"]] * 1000, 1), "eğim", round(p.tilt("palet"), 2), round(p.tilt("robot"), 2), "yay mm", round(p.d.qpos[p.qa["yay"]] * 1000, 1))
    print("kaldırma kuvveti N", round(p.d.actuator_force[p.a["kalkis"]]), "süre", round(time.time() - t, 1), "s, 10 s için")
