"""Checks for the one-body SSLift by hand formulas and free body balance: supports, tipping, grip, brake, lift linkage, stresses, fatigue, oil, battery, warning fields.
Needs data/mass.json from model.py. Writes data/hesap.json. The solid model results come from kati.py. Calculation only, nothing was built."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

G, M, D, C = s.G, s.MASS, s.DRIVE, s.CASTOR
S355, S700 = 355, 700
SHOCK, OFF, SPREAD = 1.25, 50, 1.10  # A: bumps, load off the middle to the side in mm, weight of real parts against the model
CYCLES = 400_000  # A: 16 h, 20 lifts/h, 250 days, 5 years
MIX = ((0.2, 1500), (0.4, 1000), (0.4, 600))  # A: share of the pallets and their weight
DAILY = (sum(f * (q / s.LOAD) ** 3 for f, q in MIX)) ** (1 / 3)  # one weight that wears the steel as much as the mix
up, body = M["up"], M["body"]
kg = lambda p: p["m"] * SPREAD
EMPTY = M["robot"]["m"] * SPREAD
FULL = EMPTY + s.LOAD
out, bad = {}, []


def need(name, factor, least, note=""):
    out.setdefault("paylar", {})[name] = {"pay": round(factor, 2), "istenen": least, "not": note}
    if factor < least:
        bad.append(name)
    print(f"{'OK ' if factor >= least else 'YOK'} {name}: {factor:.2f} (istenen {least}) {note}")


# ---- oil and press of the drive wheel
A = math.pi / 4 * s.RAM["d"] ** 2
bar = lambda load: (load + kg(up)) * G * 1.05 / A * 10  # 5 % friction (A)
arm = D["x"] - s.PRESS["pivot"]


def press(load):
    own = D["kg"] * G * 1.0  # the unit lies on its own wheel
    ram = 2 * math.pi / 4 * s.PRESS["ram_d"] ** 2 * bar(load) / 10 * (1010 - s.PRESS["pivot"]) / arm
    return own + 2 * s.PRESS["spring"] * (1030 - s.PRESS["pivot"]) / arm + ram


def supports(load, rise, x_load=0.0):
    """Front wheels together, castors together, drive wheel. N"""
    xf = s.lever(rise)[1]
    P = press(load)
    pairs = [(load, x_load), (kg(up), up["x"]), (kg(body), body["x"])]
    W = sum(m for m, _ in pairs) * G
    mom = sum(m * G * (x - xf) for m, x in pairs)
    c = (mom - P * (D["x"] - xf)) / (C["x"] - xf)
    return {"front": W - P - c, "castors": c, "drive": P, "xf": xf}


for name, load, rise in (("boş", 0, 30), ("yüklü", s.LOAD, s.RISE), ("yüklü, palet 60 mm önde", s.LOAD, s.RISE)):
    r = supports(load, rise, -60 if "60" in name else 0)
    out.setdefault("tekerlek yükü", {})[name] = {"yük tekerleri kg": round(r["front"] / G), "yan tekerler kg": round(r["castors"] / G), "tahrik kg": round(r["drive"] / G)}
    print(name, out["tekerlek yükü"][name])
    need(f"yan tekerler yere basıyor, {name}", r["castors"] / 300, 1, "en az 300 N")
full = supports(s.LOAD, s.RISE)
need("yük tekeri taşıma", 4 * 630 / (full["front"] / G * SHOCK * 1.27), 1.2, "Blickle 80x70, 630 kg, yük 50 mm yanda")
need("tahrik taşıma", D["cap"] / (full["drive"] / G * SHOCK), 1.2, "HW210 700 kg")
back = supports(s.LOAD, s.RISE, 60)
out["yan teker başına gereken kg"] = round(back["castors"] / G / 2 * SHOCK * 1.3)

# ---- tipping: support polygon of the 4 rigid wheels, the drive press pushes up as a known force
def tip(load, rise, ax=0.0, ay=0.0, h_load=700.0, off=OFF, slope=s.RAMP):
    xf = supports(load, rise)["xf"]
    pts = [(xf, -s.MID), (C["x"] + C["off"] * 0, -C["y"]), (C["x"], C["y"]), (xf, s.MID)]
    z0 = max(0, rise - 15)
    ms = [(load, 0, off, z0 + 144 + h_load), (kg(up), up["x"], 0, up["z"] + rise), (kg(body), body["x"], body["y"], body["z"])]
    P, worst = press(load), 9e9
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        n = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / n, (x2 - x1) / n  # inwards
        inside = lambda x, y: (x - x1) * nx + (y - y1) * ny
        hold = sum(m * G * inside(x, y) for m, x, y, z in ms) - P * inside(D["x"], 0)
        push = sum(m * z * (max(0, -(ax * nx + ay * ny)) + slope * G) for m, x, y, z in ms)
        if push > 0:
            worst = min(worst, hold / push)
    return worst


F_BRAKE = D["brake"] * D["ratio"] / (D["r"] / 1000)
slow = lambda load: (min(F_BRAKE, s.GRIP * press(load)) + (EMPTY + load) * G * s.CRR) / (EMPTY + load)
TURN = 0.6  # m/s2 sideways that the software may use (A)
for name, a in (("yüklü, fren (gövde önde)", dict(load=s.LOAD, rise=s.RISE, ax=slow(s.LOAD))), ("yüklü, fren (çatal önde)", dict(load=s.LOAD, rise=s.RISE, ax=-slow(s.LOAD))),
                ("yüklü, dönüş 0,6 m/s2", dict(load=s.LOAD, rise=s.RISE, ay=TURN)), ("yüklü, uzun yük (ağırlık merkezi 1,2 m) dönüş 0,5 m/s2", dict(load=s.LOAD, rise=s.RISE, ay=0.5, h_load=950)),
                ("boş, fren (çatal önde)", dict(load=0, rise=30, ax=-slow(0))), ("boş, dönüş 1,5 m/s2", dict(load=0, rise=30, ay=1.5))):
    need("devrilme " + name, tip(**a), 1.5)

# ---- drive and brake
steady = FULL * G * (s.CRR + s.RAMP)
start = steady + FULL * s.ACC
need("sürekli çekiş, yüklü %2 yokuş", D["force"] / steady, 1.1, f"{steady:.0f} N, motor {D['force']} N")
need("kalkış, motor zorlanması", 2.5 * D["force"] / start, 1.3, f"{start:.0f} N, kısa süre 2,5 kat (A)")
need("kalkış, yere tutunma", s.GRIP * full["drive"] / start, 1.1, "tutunma 0,45")
need("fren yokuşta tutar", F_BRAKE / (FULL * G * s.RAMP), 2)
out["fren"] = {"kuvvet N": round(F_BRAKE), "yüklü m/s2": round(slow(s.LOAD), 2), "boş m/s2": round(slow(0), 2)}
T = 0.070 + 0.020 + 0.008 + 0.010 + 0.150  # scanner, safety controller, output, contactor (S), brake closing (A)
way = lambda v, load: 1000 * (v * T + 1.1 * v * v / (2 * (slow(load) - G * s.RAMP)))
FIELD = lambda v, load: way(v, load) + 65 + 100  # scanner supplement (S), feet under the plane (A)
rows = {}
for k, v, load, free in (("yüklü, gövde önde", s.SPEED, s.LOAD, 3000), ("boş, gövde önde", s.SPEED, 0, 3000), ("boş, çatal önde", 1.0, 0, 3000 - (778 - s.TIP)), ("yüklü, çatal önde", s.BLIND_V, s.LOAD, None)):
    rows[k] = {"hız m/s": v, "durma mm": round(way(v, load)), "koruma alanı mm": round(FIELD(v, load)), "tarayıcının kalan görüşü mm": free}
    if free:
        need("koruma alanı sığıyor, " + k, free / FIELD(v, load), 1.0)
out["durma"] = rows

# ---- lift linkage. Free body of one side, load share for the pallet 50 mm to the side
share = 0.5 + OFF / (2 * s.MID)
worst = {}
for rise in (15, 40, 80, s.RISE):
    n = supports(s.LOAD, rise)["front"] * share * (SHOCK if rise == s.RISE else 1.1)  # it drives only when fully up, lifting is done standing
    a, xf = s.lever(rise)
    pull = n * s.LEVER * math.cos(a) / s.bar_arm(rise)[0]
    worst[rise] = (n, pull)
n, pull = worst[15][0], max(p for _, p in worst.values())
out["kaldırma kolu"] = {"teker yükü bir yanda kN": round(n / 1e3, 1), "çekme çubukları kN": round(pull / 1e3, 1)}
eye = 2 * (s.BAR[1] - s.BAR[0]) * (2 * s.EYE - 2 * s.HOLE)
WEAR = (DAILY + kg(up) / s.LOAD) * (0.5 + 25 / (2 * s.MID)) / share  # daily load against the worst static load, pallet 25 mm off (A)
fat = lambda cat: 1 / WEAR * cat * (2e6 / CYCLES) ** (1 / 3) / 1.35  # EN 1993-1-9 way of counting, category chosen by us
need("çekme çubuğu gözü", S355 / (pull / eye), 1.5, f"{pull / eye:.0f} MPa")
need("çekme çubuğu yorulma", fat(90) / (pull / 1.1 / eye), 1.1, "sınıf 90")
pin = math.pi / 4 * (2 * s.BOLT) ** 2
need("çubuk pimi kesme", 0.58 * S700 / (pull / 4 / pin), 1.5, f"{pull / 4 / pin:.0f} MPa, iki yandan tutuluyor")
m_pin = pull / 4 * (3.5 + 0.5 + (s.BAR[1] - s.BAR[0]) / 4)
need("çubuk pimi eğilme", S700 / (m_pin / (math.pi / 32 * (2 * s.BOLT) ** 3)), 1.5, f"{m_pin / (math.pi / 32 * (2 * s.BOLT) ** 3):.0f} MPa")
need("çubuk pimi yorulma", 2 * 0.45 * 1000 * 0.85 / (1 + 0.35) / 1.5 * (1e6 / CYCLES) ** 0.2 / (m_pin / (math.pi / 32 * (2 * s.BOLT) ** 3) / 1.1 * WEAR), 1.1, "42CrMo4, ıslah edilmiş, 1000 MPa (A)")
# bushes, S: standing and moving load. Bar: GGB DP4 12 x 14 x 12, lever: SKF PCM 161825 E. Both see the full pallet while they turn, so the moving limit has to hold the worst case
for what, p, still, move in (("çubuk burcu", pull / 2 / (2 * s.BOLT * 12), 250, 140), ("kol burcu", math.hypot(pull, n) / 2 / (2 * s.PIN * 25), 250, 80)):
    need(what + " basıncı", still / p, 1.5, f"{p:.0f} MPa, duran yük sınırı {still} MPa")
    need(what + ", dönerken", move / p, 1.0, f"{p:.0f} MPa, hareketli yük sınırı {move} MPa, yük 50 mm yanda ve %10 pay içinde")
W_l = 27 * 28**2 / 6
m_l = n / 2 * s.LEVER
need("kaldırma kolu eğilme", S700 / (m_l / W_l), 1.5, f"{m_l / W_l:.0f} MPa, S700 çelik")
stub = math.pi / 32 * 16**3
need("teker mafsal mili eğilme", S700 / (n / 2 * 8.5 / stub), 1.5, f"{n / 2 * 8.5 / stub:.0f} MPa")
pv = math.hypot(pull, n) / 2
need("kol mili kesme", 0.58 * S700 / (pv / (math.pi * s.PIN**2)), 1.5)
need("çatal duvarında mil ezilmesi", 1.5 * S355 / (pv / (2 * s.PIN * 8)), 1.5, f"{pv / (16 * s.PIN):.0f} MPa")


# ---- runner as a beam
def section(rects):
    a = sum((r - l) * (t - b) for l, r, b, t in rects)
    z = sum((r - l) * (t - b) * (b + t) / 2 for l, r, b, t in rects) / a
    i = sum((r - l) * (t - b) ** 3 / 12 + (r - l) * (t - b) * ((b + t) / 2 - z) ** 2 for l, r, b, t in rects)
    return a, z, i, min(q[2] for q in rects), max(q[3] for q in rects)


walls = [(0, 8, 30, 74), (152, 160, 30, 74), (8, 22, 30, 42), (138, 152, 30, 42)]
SEC = {"düz": section([(0, 160, 74, 82), *walls]), "takviyeli": section([(0, 160, 74, 82), *walls, (22, 30, 30, 38), (130, 138, 30, 38)]), "pencere": section([(0, 41, 74, 82), (119, 160, 74, 82), *walls])}
kind = lambda x: "pencere" if -411 <= x <= -259 else "takviyeli" if -200 <= x <= 440 else "düz"
peak, usual = {}, {}
for mix in ((0.3, 0.4, 0.3), (0.5, 0.0, 0.5), (0.15, 0.7, 0.15)):  # how the three cross boards share the load (A)
    q = [s.LOAD * G * share * SHOCK * f for f in mix]
    n = supports(s.LOAD, s.RISE)["front"] * share * SHOCK
    a, xf = s.lever(s.RISE)
    drop, shift = s.bar_arm(s.RISE)[0], s.bar_arm(s.RISE)[1]
    t = n * s.LEVER * math.cos(a) / drop
    for x in range(-545, 621, 5):
        ar, zc, I, lo, hi = SEC[kind(x)]
        mm = -sum(p * max(0, x - xp) for p, xp in zip(q, (-500, 0, 527)))
        if x > s.PIV_X:
            mm += n * (x - xf) - t * ((s.PIV_Z + drop) - zc)  # the pull bar sits a little below the middle of the section
        sig = max(abs(mm) * max(hi - zc, zc - lo) / I + (t / ar if x > s.PIV_X else 0), 0)
        if sig > peak.get(kind(x), (0,))[0]:
            peak[kind(x)] = (sig, x, round(mm / 1e6, 2), mix)
        if mix[0] == 0.3:
            usual[kind(x)] = max(usual.get(kind(x), 0), sig)
for k, v in peak.items():
    need(f"çatal, {k} bölüm", S355 / v[0], 1.5, f"{v[0]:.0f} MPa, x {v[1]}, {v[2]} kNm")
    need(f"çatal yorulma, {k} bölüm", fat(71) / (usual[k] / SHOCK), 1.1, "sınıf 71 kaynak")
n1 = supports(s.LOAD, s.RISE)["front"] / 2
I = SEC["takviyeli"][2]
k_run = 3 * 210e3 * I / (620 - s.lever(s.RISE)[1]) ** 3
out["çatal"] = {"en yüksek gerilme MPa": {k: round(v[0]) for k, v in peak.items()}, "zemin 4 mm eğriyken teker yükü değişimi kg": round(k_run * s.FLOOR / 2 / G)}
sag = s.LOAD * G / 2 * 1050**3 / (48 * 210e3 * I)
out["çatal"]["orta sehim mm (kaba)"] = round(sag, 1)

# ---- lift frame, guide, foot, slot
F = (s.LOAD * SHOCK + kg(up)) * G
ar, zc, I, lo, hi = section([(0, 12, 128, 246), (12, 78, 226, 246)])
need("kaldırma kızağı ortası", S355 / (F / 2 * s.MID * max(hi - zc, zc - lo) / I), 1.5, f"{F / 2 * s.MID * max(hi - zc, zc - lo) / I:.0f} MPa")
need("kızak yorulma", fat(71) / (F / SHOCK / 2 * s.MID * max(hi - zc, zc - lo) / I), 1.1, "sınıf 71")
roll = 0
for rise in (15, s.RISE):
    nn = supports(s.LOAD, rise)["front"] * SHOCK
    xf, xr = s.lever(rise)[1], s.lever(rise)[1] + s.REAR_X - s.PIV_X
    # balance of the frame about the ram: load, own weight, front wheels up, rear levers pulled down by the body
    mo = s.LOAD * SHOCK * G * s.RAM["x"] + kg(up) * G * (s.RAM["x"] - up["x"]) - nn * (s.RAM["x"] - xf) + nn * (s.RAM["x"] - xr)
    roll = max(roll, abs(mo) / (s.RAIL["z"][1] - s.RAIL["z"][0]) / 2)
solid_ = HERE / "data/kati-catal.json"
if solid_.exists():  # a load off the middle does not share evenly between the four rollers, the solid model knows by how much
    roll = max(roll, *(abs(v[0]) for c_ in json.loads(solid_.read_text())["durumlar"] for v in c_["makara N"].values()))
out["kızak makarası kN"] = round(roll / 1e3, 1)
# a load off the middle tilts the frame to the side. Only the two pads at the ends of the rollers hold that
side = s.LOAD * SHOCK * G * OFF / (s.RAIL["z"][1] - s.RAIL["z"][0])
out["kızak yan pabucu kN"] = round(side / 1e3, 1)
need("yan pabuç basıncı", 20 / (side / (math.pi * 15**2)), 1.5, f"{side / (math.pi * 15**2):.0f} MPa, dökme poliamid 20 MPa (A)")
need("ray sırtı, yan yük", S355 / (side * 38 / 8 / (60 * 8**2 / 6)), 1.5, f"{side * 38 / 8 / 640:.0f} MPa")
rod = 12**3 / 6 * 0 + math.pi / 32 * 18**3
need("makara mili", S700 / (roll * 11 / rod), 1.5, f"makarada {roll / 1e3:.1f} kN")
ntie = supports(s.LOAD, s.RISE)["front"] * share * SHOCK
lev = 705 - (s.lever(s.RISE)[1] + s.REAR_X - s.PIV_X)
wb = 30 * 55**2 / 6
_, zu, iu, lu, hu = section([(0, 30, 0, 8), (0, 22, 8, 12.5)])  # upper strip beside the slot, with the cable groove
strip = ntie / 2 * 92 / 4 / (iu / max(zu - lu, hu - zu))
glob = ntie * lev / wb
hold = lev + (780 - 717) / 2 + 12  # the arm is welded to the side plate in its groove, 717 to 780, two seams of 5 mm above and below
seam = ntie * hold / (2 * 5 * 0.7 * (780 - 717) * 30)  # couple between the upper and the lower seams, 30 mm apart
need("ray kolu yatağı kaynağı", 208 / seam, 1.5, f"{seam:.0f} MPa, 5 mm köşe dikiş, sınır 208 MPa (A)")
need("ray kolu yatağı kaynağı yorulma", fat(71) / 1.35 / (seam / SHOCK), 1.1, "sınıf 71, kaynak payı ek")
need("ray kolu yatağı kökü", S355 / glob, 1.5, f"{glob:.0f} MPa")
need("ray kolu yatağı oluğu", S355 / (strip + ntie * 40 / wb), 1.5, f"{strip + ntie * 40 / wb:.0f} MPa, kablo kanalıyla")
need("ray kolu yatağı yorulma", fat(71) / (glob / SHOCK), 1.1, "sınıf 71")
ribs = section([(0, 12, 40, 120), (0, 12, 40, 120), (0, 124, 28, 40)])
need("silindir ayağı", S355 / (F * 37 * (120 - ribs[1]) / ribs[2]), 1.5)
fs = s.PRESS["spring"] + math.pi / 4 * s.PRESS["ram_d"] ** 2 * bar(s.LOAD) / 10
# side plates as a beam: everything behind the cut holds it up or presses it down. The recess for the castor and the window for the drive arm weaken it
cast = supports(s.LOAD, s.RISE)["castors"] * SHOCK


def web(x, *holes):
    """Bending and shear stress of the two 10 mm plates at x with these openings left out."""
    rects, z = [], 34
    for a, b in sorted(holes) + [(306, 306)]:
        rects += [(0, 20, z, a)] if a > z else []
        z = b
    ar, zc, I, lo, hi = section(rects)
    m = cast * max(0, C["x"] + C["off"] - x) + 2 * fs * SHOCK * max(0, 1020 - x)  # the weight behind the cut would help, left out
    v = cast + 2 * fs * SHOCK
    small = min(t - b for _, _, b, t in rects)
    tilt = v / len(rects) * 90 / 2 / (20 * small**2 / 6) if len(rects) > 1 else 0  # each strip bends over the length of the opening
    return m * max(hi - zc, zc - lo) / I + tilt + 1.7 * v / ar


for what, x, holes in (("ön kenarı", 717, ()), ("teker oyuğu", C["x"] - 48, ((20, 112),)), ("teker oyuğu ve pencere", 985, ((20, 112), (190, 252)))):
    sig = web(x, *holes)
    need("şasi yan sacı, " + what, S355 / sig, 1.5, f"{sig:.0f} MPa")
shelf = cast / 2 * 1.3 * (C["y"] - 188) / ((1080 - 866 - 38) * 12**2 / 6)  # held at the side plate only, the middle wall would help
need("teker rafı", S355 / shelf, 1.5, f"{shelf:.0f} MPa, kablo deliğiyle")
need("tahrik kolu kulağı", S355 / (fs * 70 * SHOCK / (64 * 12**2 / 6)), 1.5, f"{fs * 70 * SHOCK / (64 * 144 / 6):.0f} MPa")
buckle = math.pi**2 * 210e3 * (math.pi * s.RAM["d"] ** 4 / 64) / (2 * 260) ** 2
need("kaldırma mili burkulma", buckle / F, 5)

# ---- oil
flow = s.PUMP["ml"] * s.PUMP["rpm"] * s.PUMP["eta"] / 1000  # l/min
liters = A * s.RISE / 1e6
sec = liters / flow * 60
watts = bar(s.LOAD) * 1e5 * flow / 6e4 / 0.6  # A: motor and pump together 60 %
need("pompa basıncı", s.PUMP["bar"] / bar(s.LOAD), 1.25, f"{bar(s.LOAD):.0f} bar")
need("pompa gücü", s.PUMP["watt"] / watts, 1.05, f"{watts:.0f} W")
need("yağ deposu", s.PUMP["tank"] / liters, 2, f"{liters:.2f} l")
out["kaldırma"] = {"basınç bar": round(bar(s.LOAD)), "süre s": round(sec, 1), "hız mm/s": round(s.RISE / sec), "güç W": round(watts)}

rub = 2 * side / SHOCK * 0.1 / ((s.LOAD + kg(up)) * G)  # pads rub when the pallet is 50 mm off, friction 0,1 (A)
need("pompa gücü, palet 50 mm yanda", s.PUMP["watt"] / (watts * (1 + rub)), 1.0, f"{watts * (1 + rub):.0f} W")

# ---- solid model results of kati.py, if they are there
local = lambda rm: 2 * 0.45 * rm * 0.85 / (1 + 0.35e-3 * rm - 0.1) / 1.5 * (1e6 / CYCLES) ** 0.2  # A: own short form for machined edges, range from zero, safety 1,5
solid = {}
for key in ("catal", "kol", "cubuk"):
    f = HERE / f"data/kati-{key}.json"
    if f.exists():
        solid[key] = json.loads(f.read_text())["durumlar"]
if len(solid) == 3 and not hasattr(s, "NO_SOLID"):
    top = {k: max(y["MPa"] for r in v for y in r["yerler"]) for k, v in solid.items() if k != "catal"}
    hole = max(r["delik kenarı MPa"] for r in solid["catal"])
    crest = max(w["tepe MPa"] for r in solid["catal"] for w in r["kaynak"])
    seams = {kind: max((w["dikiş MPa"] / (SHOCK if r["kalkış mm"] == s.RISE else 1.1), w["yer"], r["kalkış mm"]) for r in solid["catal"] for w in r["kaynak"] if w["tür"] == kind) for kind in ("kaynak", "kesim kenarı", "cep sacı")}
    weld, stub_root = seams["kaynak"], max(r["makara mili kökü MPa"] for r in solid["catal"])
    out["katı model"] = {"kaldırma kolu MPa": top["kol"], "çekme çubuğu MPa": top["cubuk"], "çatal delik kenarı MPa": hole, "çatal ve kızak, en yüksek köşe MPa": crest, "kaynak dikişi (darbesiz) MPa": round(weld[0]), "kaynak yeri": weld[1], "çatal ucu sehimi mm": max(r["en çok sehim mm"] for r in solid["catal"])}
    need("katı model: kol", S700 / top["kol"], 1.2, f"{top['kol']} MPa, yalnız köşede")
    need("katı model: çubuk", S700 / top["cubuk"], 1.2, f"{top['cubuk']} MPa, delik kenarında")
    need("katı model: çatal ve kızak", S355 / max(hole, crest), 1.1, f"{max(hole, crest)} MPa, yalnız köşede")
    need("katı model: kol yorulma", local(780) / (top["kol"] / 1.1 * WEAR), 1.1, "S700, işlenmiş")
    need("katı model: çubuk yorulma", local(780) / (top["cubuk"] / 1.1 * WEAR), 1.1, "S700, işlenmiş")
    need("katı model: çatal deliği yorulma", local(510) / (hole / 1.1 * WEAR), 1.1, "S355, işlenmiş")
    need("katı model: makara mili yorulma", local(780) / (stub_root / 1.1 * WEAR), 1.1, f"{stub_root} MPa, S700, işlenmiş")
    need("katı model: kesim kenarı yorulma", fat(125) / seams["kesim kenarı"][0], 1.1, f"{seams['kesim kenarı'][0]:.0f} MPa, yer {seams['kesim kenarı'][1]}, sınıf 125")
    need("katı model: cep sacı yorulma", local(510) / (seams["cep sacı"][0] * WEAR), 1.1, f"{seams['cep sacı'][0]:.0f} MPa, yer {seams['cep sacı'][1]}, S355, işlenmiş 1 mm sac, yük doğrudan üstüne basarsa")
    need("katı model: kaynak yorulma", fat(90) / weld[0], 1.1, f"{weld[0]:.0f} MPa, yer {weld[1]}, sınıf 90")

# ---- one pallet: 60 m with it, 60 m without
AUX = {"3 tarayıcı": 11.7, "güvenlik kontrolcüsü": 10, "kontaktörler": 18, "frenler (A)": 35, "bilgisayar ve kamera (A)": 30, "sensörler": 3.2, "sürücü mantığı (A)": 6, "ışık ve ses (A)": 20, "ağ (A)": 6, "fan": 3.6}
aux = sum(AUX.values()) / 0.91
trip, eta = 60, 0.75
t = 2 * (trip / s.SPEED + s.SPEED / s.ACC) + 2 * sec + 2 * 8 + 60  # driving, lifting, creeping under and out (A), waiting and lining up (A)
run = ((FULL + EMPTY) * G * s.CRR * trip + (FULL + EMPTY) * s.SPEED**2 / 2 * 2) / eta
wh = (run + watts * sec + 0.1 * 270 * (t - 60) + aux * t) / 3600
use = s.BATTERY["V"] * s.BATTERY["Ah"] * 0.8
out["akü"] = {"palet başına Wh": round(wh, 1), "palet başına s": round(t), "saatte palet": round(3600 / t, 1), "süre saat": round(use / wh * t / 3600, 1), "24 V hattı W": round(sum(AUX.values()))}
rms = math.sqrt((((steady - FULL * G * s.RAMP) ** 2 + (EMPTY * G * s.CRR) ** 2) * trip / s.SPEED + ((FULL * s.ACC) ** 2 + (EMPTY * s.ACC) ** 2) * 2 * s.SPEED / s.ACC) / t)
need("motor ısınması (etkin kuvvet)", D["force"] / rms, 1.3, f"{rms:.0f} N")
need("pompa çalışma oranı %10", 0.10 / (sec / t), 1.2, f"%{100 * sec / t:.1f}")
amps = start * s.SPEED / eta / 48 + aux / 48 + 5.7
need("akü akımı", s.BATTERY["cont"] / (amps + watts / 48), 1.3, f"{amps + watts / 48:.0f} A, hepsi birden")
out["yorulma varsayımı"] = {"kaldırma sayısı": CYCLES, "palet dağılımı (oran, kg)": MIX}
out["kütle"] = {"robot kg": round(EMPTY), "yüklü kg": round(FULL)}
out["palete giriş"] = {k: {a: round(b, 1) for a, b in v.items()} for k, v in s.entry().items()}
out["dönüş"] = {"dönme yarıçapı mm": round(math.hypot(s.X1 - s.lever(s.RISE)[1], 330)), "boy mm": s.X1 - s.TIP}
if not hasattr(s, "NO_SOLID"):
    out["kuvvetler N"] = {k: round(v) for k, v in {"makara": roll, "yan pabuç": side, "yay ve silindir": fs * SHOCK, "tahrik teker": full["drive"] * SHOCK, "çekiş": 2.5 * D["force"], "yan teker": cast / 2 * 1.3, "yük tekeri aksı ucu": n1 * share * SHOCK * 1.27 / 2, "ray kolu": ntie, "kaldırma": F}.items()}
    out["yorulma oranı"] = round(WEAR / SHOCK, 3)
    (HERE / "data/hesap.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(json.dumps({k: v for k, v in out.items() if k not in ("paylar", "palete giriş")}, ensure_ascii=False))
print("YETMEYEN:", bad or "yok")
