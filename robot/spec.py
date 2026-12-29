"""SSLift, one low body with two flat runners. All sizes in mm, kg, N. X: 0 is the middle of the pallet, the robot comes from +X. Z: 0 is the floor.
S = read in a source, A = our assumption, D = our design choice. Nothing was built."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = 9.81
LOAD = 1500  # D, pallet included. EPAL 1 safe working load is 1500 (S)

# Pallets, S: data sheets of epal-pallets.org (EPAL 1: PB 12/2019 GB, EPAL 3: PB 05/2016 FR), ISO 6780:1988 clause 4.2.1
# inner: centre block edge from the middle, outer: corner block edge from the middle, both at the worst tolerance
PALLETS = {
    "EPAL 1, 800 mm kenar": {"inner": 477 - 400, "outer": 797 / 2 - 103, "high": 100, "long": 1200},
    "EPAL 3, 1000 mm kenar": {"inner": 577 - 500, "outer": 500 - 148, "high": 99, "long": 1200},
    "ISO 6780 alt sınır": {"inner": 77, "outer": 295.5, "high": 98, "long": 1200},
}
FLOOR = 4  # A: height difference of the floor between load wheels and body
DOCK = {"mm": 10, "deg": 1.0}  # S as an example: BOWE PalletBot data sheet, July 2026. Ours has to be shown in simulation

# Runners (D). Pallet trucks on sale (S): 160 x 1150 fork, 550 overall, 85 lowered, 110 lift (EPT15V), 85 lowered, 125 lift (EP KPL201)
IN, OUT, TIP, ROOT = 106, 266, -550, 620
MID = (IN + OUT) / 2
LOW, SKIN, RISE = 85, 82, 115  # top when down with the mat, steel top, stroke
UNDER = 30
# Lever and pull bar under each runner, the same lever again at the body end
LEVER, ARM = 135, 30  # wheel arm, bar arm
PIN, HUB, BOLT, HOLE, EYE = 8, 9, 6, 7, 14  # radius: lever pin, its bore in the lever, bar pin, its bore in the bar, bar eye. 1 mm plain bushes sit between pin and bore
BAR = (52, 65)  # pull bar, distance from the middle of the runner. The lever holds it from both sides
PIV_X, PIV_Z, REAR_X = -470, 37, 500
WHEEL_R, WHEEL_W, PAIR = 40, 70, 84  # load wheel, distance in the pair

# Body
X0, X1, W, TOP = 705, 1500, 800, 322
FOOT, SLOT, RED = 34, 128, 182
# Drive HW210-SM1000-48-B, S: drawing and table of hagvwheel.com
DRIVE = {"x": 900, "h": 277, "r": 105, "w": 75, "swing": 175, "kg": 36, "cap": 700, "ratio": 27.43, "nm": 3.18, "rpm": 3000, "amp": 26.4, "force": 748, "brake": 6.0, "watt": 1000}
# Castor Blickle LK-ALTH 100K-1, S: 100 x 40 wheel, 350 kg at 4 km/h, 130 high, 45 offset, plate 100 x 85, holes 80 x 60. It sweeps a circle of 97 mm
CASTOR = {"x": 965, "y": 281, "r": 50, "off": 45, "w": 40, "h": 130, "cap": 350}
# Drive press: springs and two small oil rams that sit on the lift pressure, so more load gives more grip
PRESS = {"pivot": 740, "ear": 1030, "spring": 520, "ram_d": 10}  # N per spring, mm
RAM = {"x": 668, "d": 50}  # one lift ram
ROLLER = 17.5  # yoke roller INA NATR15-PP: 35 mm, 19 wide on a 15 mm pin
RAIL = {"y": (215, 255), "z": (70, 180)}  # guide rails and roller heights when down
# Pump, S: Bucher YBZ5-E1.0W9T2: 48 V, 0.8 kW, 1.0 mL/r, 3500 rpm, 160 bar, 1 L, S3 10 %, 312 x 86 x 173
PUMP = {"ml": 1.0, "rpm": 3500, "watt": 800, "bar": 160, "tank": 1.0, "eta": 0.88}
# Battery ROYPOW S51105L-B, S
BATTERY = {"box": (334, 490, 235), "kg": 50, "V": 51.2, "Ah": 105, "cont": 100}

HOLD_X = (1198, 1320)  # two bars hold the battery down, clear of its handles and outlets

# Safety scanners: x, y, direction they face in degrees. nanoScan3: 275 degrees (S), plane 150 mm above the floor (D). Its body is a square of 100.6, so it has to stand this far inside the round corners
EYES = ((787, 318, 135), (787, -318, 225), (1412, -312, 0))
EYE_Z, EYE_DEG = 150, 275

SPEED, DOCK_V, BLIND_V = 1.2, 0.15, 0.3
CRR, RAMP, ACC, GRIP = 0.015, 0.02, 0.3, 0.45  # A

m = HERE / "data/mass.json"
MASS = json.loads(m.read_text()) if m.exists() else {}


def lever(rise):
    """Angle of the levers below level, and where the middle of the load wheel pair stands."""
    a = math.asin((PIV_Z + rise - WHEEL_R) / LEVER)
    return a, PIV_X + LEVER * math.cos(a)


def bar_arm(rise):
    """Height of the bar pin above the pivot, and its shift from the low position."""
    a0, a = lever(0)[0], lever(rise)[0]
    p = lambda q: math.radians(90) + (lever(0)[0] + lever(RISE)[0]) / 2 - q
    return ARM * math.sin(p(a)), ARM * (math.cos(p(a)) - math.cos(p(a0))), ARM * (math.sin(p(a)) - math.sin(p(a0)))


def entry():
    out = {}
    for k, p in PALLETS.items():
        side = min(IN - p["inner"], p["outer"] - OUT)
        turn = p["long"] / 2 * math.tan(math.radians(DOCK["deg"]))
        out[k] = {"side_mm": side, "left_after_docking_error_mm": side - DOCK["mm"] - turn, "above_mm": p["high"] - LOW, "above_after_floor_mm": p["high"] - LOW - FLOOR}
    return out


if __name__ == "__main__":
    for k, v in entry().items():
        print(k, {a: round(b, 1) for a, b in v.items()})
    for r in (0, 15, 60, RISE):
        a, x = lever(r)
        print("rise", r, "lever", round(math.degrees(a), 1), "wheel x", round(x), "bar arm", [round(q, 1) for q in bar_arm(r)])
