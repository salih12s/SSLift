"""SSLift with one body: every part as a solid, weighed, checked for clashes and written for the viewer.
model.py            writes model.json and data/mass.json
model.py clash      part against part and against the pallet, at four lift heights
Groups: Base stands on the wheels, Skin are its covers, Lift goes up, LevF and LevR turn, Rod is pulled, Pair are the load wheels."""
import json
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

FONT = str(HERE / "font/Manrope-Bold.ttf")
RHO = {"steel": 7.85e-6, "alloy": 2.7e-6, "rubber": 1.2e-6, "plastic": 1.25e-6}
parts = []  # name, material, group, solid, kg
L, W, R, CX = s.X1 - s.X0, s.W, 105, (s.X0 + s.X1) / 2
FOOT, SLOT, RED, TOP = s.FOOT, s.SLOT, s.RED, s.TOP


def put(name, mat, group, shape, kg=None, rho="steel", tol=0.35, ang=0.25):
    x = shape.val() if isinstance(shape, cq.Workplane) and shape.size() == 1 else shape
    if isinstance(x, cq.Workplane):
        x = cq.Compound.makeCompound(x.vals())
    parts.append({"n": name, "m": mat, "g": group, "s": x, "kg": x.Volume() * RHO[rho] if kg is None else kg, "tol": tol, "ang": ang})


def bx(x, y, z, edges=None, r=0):
    b = cq.Workplane().box(x[1] - x[0], y[1] - y[0], z[1] - z[0])
    if r:
        b = b.edges(edges).fillet(r)
    return b.translate((sum(x) / 2, sum(y) / 2, sum(z) / 2))


def cyl(r, c, half, axis="Y"):
    return cq.Workplane({"Y": "XZ", "X": "YZ", "Z": "XY"}[axis]).circle(r).extrude(half, both=True).translate(c)


def tube(ro, ri, c, half, axis="Z"):
    return cyl(ro, c, half, axis).cut(cyl(ri, c, half + 1, axis))


def span(q, a, b):
    return (min(q * a, q * b), max(q * a, q * b))


def slab(a, b, pts):
    """A plate between y = a and y = b, outline in x and z."""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(b - a)).translate((0, a, 0))


def add(*shapes):
    return cq.Workplane().add([v for w in shapes for v in w.vals()])


def join(*shapes):
    a = shapes[0]
    for b in shapes[1:]:
        a = a.union(b)
    return a


# ---- covers
def ring_wire(a, b, r, z):
    q = r * (1 - math.sqrt(0.5))
    w = cq.Workplane("XY", origin=(CX, 0, z)).moveTo(-a + r, -b).lineTo(a - r, -b).threePointArc((a - q, -b + q), (a, -b + r)).lineTo(a, b - r).threePointArc((a - q, b - q), (a - r, b))
    return w.lineTo(-a + r, b).threePointArc((-a + q, b - q), (-a, b - r)).lineTo(-a, -b + r).threePointArc((-a + q, -b + q), (-a + r, -b)).close().wire().val()


def block(z0, z1, grow=0.0, taper=0.0, base=0.0):
    def ring(z):
        g = grow - math.tan(math.radians(taper)) * (z - base)
        return ring_wire(L / 2 + g, W / 2 + g, max(R + g, 5), z)
    return cq.Workplane(cq.Solid.makeLoft([ring(z0), ring(z1)], True))


def skin(prism, grow, thick=4, **k):
    b = prism.val().BoundingBox()
    z0, z1 = b.zmin - 2, b.zmax + 2
    return prism.intersect(block(z0, z1, grow, **k)).cut(block(z0 - 1, z1 + 1, grow - thick, **k))


def text(word, size, face, x, y, z):
    w = cq.Workplane("XZ").text(word, size, 120, fontPath=FONT, halign="center", valign="center").translate((0, 60, 0))
    return w.rotate((0, 0, 0), (0, 0, 1), {"right": 0, "left": 180, "front": 90, "back": -90}[face]).translate((x, y, z))


UP, DN = {"taper": 4, "base": RED}, {"taper": -4, "base": SLOT}
open_front = bx((s.X0 - 30, s.X0 + 20), (-262, 262), (FOOT - 30, TOP - 10))  # the lift frame moves in front of the body
put("etek", "rubber", "Skin", block(FOOT, FOOT + 24, -7, **DN).cut(block(FOOT - 1, FOOT + 25, -11, **DN)).cut(open_front), rho="plastic")
put("alt kapak", "graphite", "Skin", block(FOOT + 24, SLOT, 0, **DN).cut(block(FOOT + 23, SLOT + 1, -4, **DN)).cut(open_front).cut(add(*[bx((s.X1 - 20, s.X1 + 10), (y - 2, y + 28), (58, 76)) for y in (-60, 34)])), rho="plastic")
up = block(RED, TOP, 0, **UP).edges(">Z").fillet(18).cut(block(RED - 1, TOP - 5, -4, **UP).edges(">Z").fillet(17)).cut(open_front)
put("üst kapak", "red", "Skin", up.cut(bx((CX - 300, CX + 300), (-320, 320), (TOP - 3, TOP + 5), "|Z", 55)), rho="plastic")
put("ışık çizgisi", "led", "Skin", block(RED - 1, RED + 6, 1.2, **UP).cut(block(RED - 5, RED + 12, -4, **UP)).cut(open_front), 0.2)
put("tarayıcı yuvası", "black", "Skin", add(bx((1092, 1412), (351, 354), (SLOT, RED)), bx((1412, 1415), (262, 354), (SLOT, RED)), bx((1092, 1358), (-353, -350), (SLOT, RED))), rho="plastic")  # behind the line of sight of the scanners
floor = block(125.5, 127.5, -5).intersect(add(bx((868, 1500), (354, 400), (120, 130)), bx((868, 1360), (-400, -354), (120, 130)), bx((1440, 1500), (-262, 354.5), (120, 130))))
put("yarık tabanı", "black", "Skin", floor, rho="plastic")
put("üst kaplama", "rubber", "Skin", bx((CX - 299, CX + 299), (-319, 319), (TOP - 3, TOP + 1), "|Z", 54).cut(add(*[bx((CX - 340, CX + 340), (k * 22 - 1.5, k * 22 + 1.5), (TOP - 1, TOP + 9)) for k in range(-14, 15)])), rho="rubber")
end = lambda y0, y1, z0, z1, r: bx((s.X1 - 60, s.X1 + 60), (y0, y1), (z0, z1), "|X", r)
put("arka panel", "black", "Skin", skin(end(-270, 270, 222, 272, 24.5), 1.2, **UP), 0.3)
for q in (1, -1):
    put("arka lamba", "led", "Skin", skin(end(*span(q, 120, 235), 240, 254, 6.9), 2.4, **UP), 0.05)
for y, r in ((-46, 12), (-14, 5), (6, 8), (46, 12)):
    put("arka kamera", "lens", "Skin", skin(cyl(r, (s.X1, y, 247), 60, "X"), 2.4, **UP), 0.05)
put("yazı", "white", "Skin", skin(text("SAYDAM ROBOTICS", 30, "front", s.X1, 0, 96), 1, **DN), 0)
for q, face in ((-1, "right"), (1, "left")):
    put("yazı", "white", "Skin", skin(text("SSLift", 86, face, CX - 40, q * W / 2, 248), 1.2, **UP), 0, tol=0.2)
    side = lambda a, b, r: bx((1420 - a, 1420 + a), span(q, 300, 450), (244 - a, 244 + a), "|Y", r)
    put("acil stop plakası", "yellow", "Skin", skin(side(33, 0, 12), 2, **UP), 0.1)
    put("acil stop halkası", "black", "Skin", cyl(23, (1420, q * 397, 244), 5), 0.03)
    put("acil stop", "stop", "Skin", cyl(17, (1420, q * 404, 244), 11).edges("%CIRCLE").fillet(3), 0.13)

# ---- chassis
D, C = s.DRIVE, s.CASTOR
see = add(*[bx((1000, 1100), span(q, 332, 400), (125, 176)) for q in (1, -1)])  # the light planes run through here
for q in (1, -1):
    web = bx((717, 1080), span(q, 178, 188), (FOOT, 306)).cut(bx((985, 1075), span(q, 170, 195), (196, 245)))  # window for the ear of the drive arm
    put("şasi yan sacı", "gunmetal", "Base", web.cut(cyl(10, (s.PRESS["pivot"], q * 178, 283), 13)))
    put("ön köşe sacı", "gunmetal", "Base", bx((718, 730), span(q, 188, 384), (62, 92)).intersect(block(50, 110, -9, **DN)))
    put("teker rafı", "gunmetal", "Base", bx((866, 1080), span(q, 188, 384), (161, 173)))
    put("raf ucu", "gunmetal", "Base", bx((1068, 1080), span(q, 188, 376), (FOOT + 10, 161)).cut(see))
    put("akü yan sacı", "gunmetal", "Base", bx((1090, 1428), span(q, 250, 258), (FOOT + 8, 200)))
    put("kızak rayı", "black", "Base", bx((650, 705), span(q, s.RAIL["y"][0], s.RAIL["y"][1]), (40, 316)).cut(bx((658, 696), span(q, 200, 247), (30, 330))))
    b = bx((545, 705), span(q, s.MID - 15, s.MID + 15), (13, 68)).cut(bx((559, 652), span(q, 150, 230), (s.WHEEL_R - 15.5, s.WHEEL_R + 15.5), "|Y", 15))
    put("ray kolu yatağı", "gunmetal", "Base", b.cut(bx((690, 720), span(q, 150, 230), (0, FOOT))))
put("ön duvar", "black", "Base", bx((705, 717), (-258, 258), (FOOT, 306)))
put("orta duvar", "gunmetal", "Base", bx((1080, 1090), (-380, 380), (FOOT + 28, 300)).union(bx((1080, 1090), (-370, 370), (FOOT, FOOT + 28))).cut(see))
put("akü tabanı", "gunmetal", "Base", bx((1090, 1490), (-384, 384), (FOOT, FOOT + 8)).intersect(block(20, 60, -19, **DN)))
put("arka duvar", "gunmetal", "Base", join(bx((1428, 1438), (-258, 258), (62, 230)).cut(bx((1420, 1450), (-300, 300), (128, 176))), bx((1426.5, 1432), (-250, 250), (FOOT + 8, 62))))
foot = join(bx((622, 705), (-62, 62), (28, 40)), *[bx((622, 705), (y, y + 12), (40, 120)) for y in (-62, 50)]).edges("<X and |Y").chamfer(5)
put("silindir ayağı", "gunmetal", "Base", foot)

# ---- drive HW210 on its arm
x, ax = D["x"], D["r"]
put("tahrik kolu", "gunmetal", "Base", join(bx((s.PRESS["pivot"] - 16, x + 150), (-150, 150), (277, 289)), bx((x + 90, 1062), (-172, 172), (277, 289)), cyl(15, (s.PRESS["pivot"], 0, 283), 165)))
for q in (1, -1):
    put("kol kulağı", "gunmetal", "Base", join(bx((998, 1062), span(q, 160, 172), (204, 277)), bx((998, 1062), span(q, 172, 256), (204, 216))))
    put("kol mili", "steel", "Base", cyl(10, (s.PRESS["pivot"], q * 178, 283), 13))
    put("baskı yayı", "yellow", "Base", tube(20, 15, (1030, q * 236, 258), 41.5), 0.35)
    put("yay üstü", "gunmetal", "Base", bx((990, 1080), span(q, 188, 262), (300, 306)))
    put("baskı silindiri", "chrome", "Base", join(cyl(11, (1010, q * 204, 262), 37, "Z"), cyl(5, (1010, q * 204, 222), 6, "Z")), 0.3)
put("tahrik tekeri", "orange", "Steer", cyl(ax, (x, 0, ax), D["w"] / 2).edges("%CIRCLE").fillet(5), 6)
put("tahrik göbeği", "steel", "Steer", add(*[cyl(46, (x, q * 40, ax), 2.4) for q in (1, -1)]), 1)
put("yön dişlisi", "steel", "Base", tube(120, 60, (x, 0, 262), 15).union(tube(114, 60, (x, 0, 268), 9)), 6)
put("tahrik gövdesi", "alloy", "Steer", join(bx((x - 60, x + 60), (-100, -44), (55, 246), "|Y", 28), bx((x - 95, x + 95), (-105, 95), (232, 246), "|Z", 30)), 10)
put("yürüme motoru", "motor", "Steer", bx((x - 40, x + 40), (43, 140), (ax - 40, ax + 40), "|Y", 8), 6)
put("tahrik freni", "black", "Steer", cyl(38, (x, -116, ax), 16), 1.5)
put("yön motoru", "motor", "Base", bx((x + 62, x + 118), (-108, -52), (56, 232), "|Z", 6), 2.5)

# ---- castors
for q in (1, -1):
    c = (C["x"], q * C["y"])
    put("yan teker", "orange", "Base", add(*[cyl(C["r"], (c[0] + C["off"], c[1] + t * 23, C["r"]), 18).edges("%CIRCLE").fillet(4) for t in (1, -1)]), 1.6)
    put("yan teker çatalı", "steel", "Base", join(cyl(45, (*c, 151), 9.8, "Z"), bx((c[0] - 25, c[0] + 45), (c[1] - 4, c[1] + 4), (C["r"] - 14, 142))), 2.4)

# ---- lift: ram, guide, frame, runners
m = s.RAM
put("kaldırma silindiri", "steel", "Base", join(tube(34, m["d"] / 2 + 0.3, (m["x"], 0, 135), 85), cyl(34, (m["x"], 0, 45), 5, "Z")))
put("kaldırma mili", "chrome", "Lift", cyl(m["d"] / 2, (m["x"], 0, 138.5), 87.5, "Z"))
gap = add(*[bx((600, 720), span(q, s.MID - 72.2, s.MID + 72.2), (0, s.SKIN - 8)) for q in (1, -1)])  # room for the rear levers and their slot
plate = bx((620, 632), (-212, 212), (s.UNDER, 246)).cut(bx((615, 640), (-66, 66), (-40, 128), "|X", 18)).cut(gap)
cap = bx((632, 698), (-206, 206), (226, 246)).cut(bx((690, 700), (-300, 300), (200, 250)))
arms = [bx((632, 648), span(q, y0, y0 + 12), (90, 226)) for q in (1, -1) for y0 in (110, 194)]
arms_ = add(*arms)
put("kaldırma kızağı", "graphite", "Lift", join(plate, cap, *arms, *[bx((632, 690), span(q, 86, 98), (130, 226)) for q in (1, -1)]))
put("kızak kapağı", "black", "Lift", bx((612, 620), (-214, 214), (92, 256), "|X", 14).cut(bx((600, 613.1), (-151, 151), (231, 241))).cut(bx((600, 630), (-63, 63), (195, 226))), rho="plastic")
put("kızak ışığı", "led", "Lift", bx((610.5, 613), (-150, 150), (232, 240), "|X", 3.9), 0.05)
for q in (1, -1):
    put("kızak makarası", "steel", "Lift", add(*[cyl(18, (677, q * 234, z), 10) for z in s.RAIL["z"]]), 0.8)
    put("makara mili", "steel", "Lift", add(*[cyl(9, (677, q * 218, z), 6) for z in s.RAIL["z"]]))
    put("kızak yan pabucu", "white", "Lift", add(*[cyl(15, (677, q * 245.4, z), 1.4) for z in s.RAIL["z"]]), 0.01)  # takes the load that lies off the middle to the side
    put("makara plakası", "graphite", "Lift", join(bx((632, 692), span(q, 196, 212), (70, 226)), bx((632, 692), span(q, 202, 212), (51, 71))).cut(bx((630, 648), span(q, 190, 206), (90, 226))))
    y0, y1 = s.IN, s.OUT
    run = bx((s.TIP, s.ROOT + 12), span(q, y0, y1), (s.UNDER, s.SKIN))
    nose = cq.Workplane("XY").polyline([(s.TIP, q * (y0 + 28)), (s.TIP + 50, q * y0), (700, q * y0), (700, q * y1), (s.TIP + 50, q * y1), (s.TIP, q * (y1 - 28))]).close().extrude(200)
    prow = cq.Workplane("XZ").polyline([(s.TIP, 36), (s.TIP, 60), (s.TIP + 50, s.SKIN), (700, s.SKIN), (700, s.UNDER), (s.TIP + 12, s.UNDER)]).close().extrude(400, both=True)
    run = run.intersect(nose).intersect(prow)
    run = run.cut(bx((s.TIP + 48, s.ROOT), span(q, y0 + 8, y1 - 8), (0, s.SKIN - 8))).cut(bx((-411, -259), span(q, s.MID - 39, s.MID + 39), (60, 100), "|Z", 10))
    lips = [bx((a, b), span(q, u, v), (s.UNDER, s.UNDER + h)) for a, b, w, h in ((-200, 440, 32, 8), (-305, 462, 22, 12)) for u, v in ((y0 + 7, y0 + w), (y1 - w, y1 - 7))]  # bottom flanges, clear of the pull bars above them
    root = [bx((s.ROOT, 648), span(q, 100, y1), (s.UNDER, 98)), bx((604, 648), span(q, 100, y1), (s.SKIN - 8, 91)), bx((s.ROOT, 648), span(q, 100, y1), (90, 108))]  # beam that carries both walls to the lift frame
    ribs = [slab(*span(1, q * s.MID + t * 18, q * s.MID + t * 36), [(360, 75), (430, s.UNDER), (475, 17), (520, 17), (545, 30), (612, 51), (648, 51), (648, 80), (360, 80)]) for t in (1, -1)]
    boss = [cyl(18, (x, q * s.MID + t * (s.MID - s.IN - 4), s.PIV_Z), 4) for x in (s.PIV_X, s.REAR_X) for t in (1, -1)]  # closes the pin hole at the bottom
    boss += [slab(*span(1, q * s.MID + t * 72, q * s.MID + t * 80), pts) for t in (1, -1) for pts in ([(420, 31), (475, 17), (525, 17), (580, 31)], [(-497, 31), (-482, 19), (-455, 19), (-385, 31)])]
    slots = add(*[bx((x - 33, x + 34), span(1, q * s.MID + t * 43.5, q * s.MID + t * 72), (60, 81)) for x in (s.PIV_X, s.REAR_X) for t in (1, -1)])  # room for the eyes of levers and pull bars, 1 mm skin stays
    fade = cq.Workplane("XY").polyline([(624, q * 222.1), (649, q * 222.1), (649, q * 212)]).close().extrude(74)  # no step where the rib ends beside the roller plate
    ribs = [v.cut(fade) for v in ribs]
    put("çatal", "graphite", "Lift", join(join(run, *lips, *root, *boss).cut(gap), *ribs, *[cyl(18, (s.REAR_X, q * s.MID + t * 27, s.PIV_Z), 9) for t in (1, -1)]).cut(plate).cut(arms_).cut(bx((632, 692), span(q, 202, 212), (51, 71))).cut(bx((632, 692), span(q, 196, 212), (70, 226))).cut(slots).cut(add(*[cyl(s.PIN, (x, q * s.MID, s.PIV_Z), 100) for x in (s.PIV_X, s.REAR_X)])))
    put("çatal kırmızı şeridi", "red", "Lift", add(*[bx((-480, 606), span(q, a, b), (44, 56)) for a, b in ((y0 - 0.8, y0), (y1, y1 + 0.8))]), 0.05)
    put("çatal lastiği", "rubber", "Lift", add(bx((-248, 600), span(q, y0 + 16, y1 - 16), (s.SKIN, s.LOW), "|Z", 10), bx((-490, -422), span(q, y0 + 16, y1 - 16), (s.SKIN, s.LOW))), rho="rubber")
    put("çatal ucu sensörü", "yellow", "Lift", bx((s.TIP - 5, s.TIP), span(q, y0 + 36, y1 - 36), (40, 57), "|X", 5), 0.1)
    # levers with their pins, pair of wheels, pull bars
    a0 = s.lever(0)[0]
    th = math.radians(90) + (a0 + s.lever(s.RISE)[0]) / 2 - a0
    for g, px in (("LevF", s.PIV_X), ("LevR", s.REAR_X)):
        e = (px + s.LEVER * math.cos(a0), s.PIV_Z - s.LEVER * math.sin(a0))
        p = (px + s.ARM * math.cos(th), s.PIV_Z + s.ARM * math.sin(th))
        solids = []
        for t in (1, -1):
            c = q * s.MID
            yy = lambda a, b: span(1, c + t * a, c + t * b)
            disc = lambda r, x, z, a, b: cyl(r, (x, sum(yy(a, b)) / 2, z), (b - a) / 2)
            ears = [disc(s.EYE, *p, a, b).union(disc(17, px, s.PIV_Z, a, b)).union(slab(*yy(a, b), hull)) for a, b in ((44.5, s.BAR[0] - 0.5), (s.BAR[1] + 0.5, 71.5))
                    for hull in [[(p[0] - 14, p[1]), (p[0] + 14, p[1]), (px + 30, s.PIV_Z + 12), (px + 30, s.PIV_Z - 15), (px, s.PIV_Z - 17), (px - 17, s.PIV_Z)]]]
            # one thick lever below the bar, from the pivot to the wheel
            beam = slab(*yy(44.5, 71.5), [(px, s.PIV_Z - 17), (px, s.PIV_Z + 15.5), (px + 40, s.PIV_Z + 15.5), (e[0], e[1] + 12), (e[0], e[1] - 14)]).union(disc(14, *e, 44.5, 71.5).intersect(bx((e[0] - 1, e[0] + 20), yy(40, 75), (0, e[1] + 12))))
            solids += [*ears, beam.cut(cyl(s.EYE + 2, (*[p[0]], c, p[1]), 80).intersect(bx((px - 60, px + 60), yy(s.BAR[0] - 0.5, s.BAR[1] + 0.5), (0, 120))))]
            put("çubuk pimi", "chrome", g, disc(s.BOLT, *p, 44.5, 71.5))
            if g == "LevF":
                solids.append(cyl(8, (e[0], c + t * 40.6, e[1]), 4.6))
        pin = cyl(s.PIN, (px, q * s.MID, s.PIV_Z), s.MID - s.IN - 0.4)
        holes = add(cyl(s.PIN, (px, c, s.PIV_Z), 90), *[cyl(s.BOLT, (p[0], c + t * 58, p[1]), 16) for t in (1, -1)], cyl(8, (e[0], c, s.WHEEL_R), 73 if g == "LevR" else 1))
        put("kaldırma kolu", "steel", g, (join(cyl(15.5, (px, c, s.PIV_Z), 46), *solids) if g == "LevF" else join(*solids)).cut(holes))
        put("kol mili", "graphite", "Lift", pin)
        if g == "LevR":
            put("arka kol makarası", "steel", "Slot", join(cyl(15, (e[0], q * s.MID, s.WHEEL_R), 17), cyl(8, (e[0], q * s.MID, s.WHEEL_R), 71.5)))
        else:
            for t in (1, -1):
                put("teker yan sacı", "steel", "Pair", bx((e[0] - 58, e[0] + 58), (q * s.MID + t * 40.5 - 3.5, q * s.MID + t * 40.5 + 3.5), (26, 54), "|Y", 13).cut(cyl(8.2, (e[0], q * s.MID, s.WHEEL_R), 60)))
            for t in (1, -1):
                w = (e[0] + t * s.PAIR / 2, q * s.MID, s.WHEEL_R)
                put("yük tekeri", "orange", "Pair", tube(s.WHEEL_R, 16, w, s.WHEEL_W / 2, "Y"), 0.55)
                put("yük tekeri göbeği", "steel", "Pair", cyl(16, w, 36.5), 0.35)
    pz = s.PIV_Z + s.ARM * math.sin(th)
    px0 = s.PIV_X + s.ARM * math.cos(th)
    px1 = s.REAR_X + s.ARM * math.cos(th)
    for t in (1, -1):
        a, b = span(1, q * s.MID + t * s.BAR[0], q * s.MID + t * s.BAR[1])
        c, h = (a + b) / 2, (b - a) / 2
        bar = join(slab(a, b, [(px0 + 7, pz + 12.12), (px0 + 18, pz + 6.5), (px1 - 18, pz + 6.5), (px1 - 7, pz + 12.12), (px1 - 7, pz - 12.12), (px1 - 14, pz - 9), (px0 + 14, pz - 9), (px0 + 7, pz - 12.12)]), cyl(s.EYE, (px0, c, pz), h), cyl(s.EYE, (px1, c, pz), h)).cut(cyl(s.BOLT + 0.1, (px0, c, pz), 9)).cut(cyl(s.BOLT + 0.1, (px1, c, pz), 9))
        put("çekme çubuğu", "chrome", "Rod", bar)

# ---- battery, pump, electronics, scanners. Sizes from data sheets, see elektrik.py
b = s.BATTERY["box"]
b = s.BATTERY["box"]
put("akü 51,2 V 105 Ah", "battery", "Base", bx((1092, 1092 + b[0]), (-b[1] / 2, b[1] / 2), (43, 43 + b[2]), "|Z", 10), s.BATTERY["kg"])
put("hidrolik ünite", "hydro", "Base", join(bx((1094, 1214), (264, 350), (46, 219), "|Z", 12), bx((1213, 1251), (264, 350), (52, 138)), cyl(41, (1329, 307, 95), 77, "X"), bx((1290, 1340), (272, 342), (134, 200))), 9)
put("ana kontaktörler", "black", "Base", add(*[bx((1096 + 62 * k, 1150 + 62 * k), (-306, -266), (46, 99)) for k in range(3)]), 0.57)
put("sigortalar", "white", "Base", add(*[bx((1096 + 45 * k, 1127 + 45 * k), (-376, -335), (46, 116)) for k in range(4)]), 0.4)
put("48/24 V çevirici", "alloy", "Base", bx((735, 849), (-232, -192), (184, 309)), 0.76)
put("ağ ve kablosuz", "board", "Base", bx((745, 845), (-345, -245), (190, 220)), 0.4)
put("güvenlik kontrolcüsü", "yellow", "Base", bx((740, 832), (192, 313), (186, 283)), 0.6)
put("yürüme sürücüsü", "motor", "Base", bx((870, 1070), (345, 382), (174, 280)), 0.8)
put("yön sürücüsü", "motor", "Base", bx((870, 1011), (312, 338), (174, 263)), 0.35)
put("bilgisayar", "board", "Base", bx((870, 1000), (-383, -263), (174, 240)), 1.1)
for (cx, cy), turn, where in (((778, 327), 135, "ön"), ((778, -327), 225, "ön"), ((1427, -327), 0, "arka")):
    at = lambda w: w.rotate((0, 0, 0), (0, 0, 1), turn).translate((cx, cy, 0))
    put(where + " güvenlik tarayıcısı", "yellow", "Base", at(cyl(53, (0, 0, 115), 17, "Z").union(bx((-65, 0), (-53, 53), (98, 132)))), 0.45)
    put("tarayıcı camı", "glass", "Base", cyl(45, (cx, cy, 148), 15.9, "Z"), 0.15)
    put("tarayıcı üstü", "black", "Base", cyl(48, (cx, cy, 171), 7, "Z"), 0.07)
    put("tarayıcı braketi", "gunmetal", "Base", at(bx((-65, 0), (-50, 50), (92, 98))))
put("arka braket ayağı", "gunmetal", "Base", bx((1362, 1368), (-376, -278), (42, 92)))
put("palet kamerası", "lens", "Lift", bx((604, 631), (-62, 62), (196, 225)).cut(bx((619.5, 640), (-300, 300), (0, 400))), 0.13)
put("kablo ve hortumlar", "black", "Base", add(*[cyl(11, (1000, y, 299), 420, "X").intersect(bx((1092, 1420), (-300, 300), (280, 312))) for y in (-222, 222)]), 9)
put("şarj kontakları", "brass", "Base", add(*[bx((s.X1 - 11.5, s.X1 + 2), (y, y + 26), (60, 74)) for y in (-60, 34)]), 0.4)

# ---- EPAL 1 on the floor with cartons
wood = []
for y, w in ((-350, 100), (0, 145), (350, 100)):
    wood.append(bx((-600, 600), (y - w / 2, y + w / 2), (0, 22), "|X", 2))
    wood += [bx((x - 600, x - 455), (y - w / 2, y + w / 2), (22, 100)) for x in (0, 527.5, 1055)]
wood += [bx((x - 600, x - 455), (-400, 400), (100, 122)) for x in (0, 527.5, 1055)]
wood += [bx((-600, 600), (y - w / 2, y + w / 2), (122, 144), "|X", 2) for y, w in ((-327.5, 145), (-172.5, 100), (0, 145), (172.5, 100), (327.5, 145))]
put("palet", "wood", "pallet", add(*wood), 0)
box, tape = [], []
for k in range(3):
    for i in range(3):
        for j in range(2):
            z = 144 + 260 * k
            box.append(bx((-600 + 400 * i + 2, -200 + 400 * i - 2), (-398 + 400 * j, 400 * j - 2), (z + 1, z + 259), "|Z", 4))
            tape.append(bx((-600 + 400 * i + 1.4, -200 + 400 * i - 1.4), (-228 + 400 * j, -172 + 400 * j), (z + 180, z + 259.6)))
put("koliler", "carton", "pallet", add(*box), 0, tol=1, ang=0.6)
put("bant", "tape", "pallet", add(*tape), 0, tol=1, ang=0.6)


def moved(p, rise):
    """The part in its place at this lift height."""
    v, sh = cq.Vector, p["s"]
    a, a0 = s.lever(rise)[0], s.lever(0)[0]
    up = sh.moved(cq.Location(v(0, 0, rise)))
    dx = s.lever(rise)[1] - s.lever(0)[1]
    if p["g"] == "Lift":
        return up
    if p["g"] in ("LevF", "LevR"):
        x = s.PIV_X if p["g"] == "LevF" else s.REAR_X
        return up.rotate(v(x, 0, s.PIV_Z + rise), v(x, 1, s.PIV_Z + rise), math.degrees(a - a0))
    if p["g"] == "Rod":
        _, bx_, bz = s.bar_arm(rise)
        return sh.moved(cq.Location(v(bx_, 0, rise + bz)))
    if p["g"] in ("Pair", "Slot"):
        return sh.moved(cq.Location(v(dx, 0, 0)))
    if p["g"] == "pallet":
        return sh.moved(cq.Location(v(0, 0, max(0, rise - (100 - s.LOW)))))
    return sh


def clash(rise):
    now = [(p["n"], p["g"], moved(p, rise)) for p in parts if p["n"] not in ("koliler", "bant", "yazı")]
    now = [(n, g, x, x.BoundingBox(), [(q, q.BoundingBox()) for q in x.Solids()]) for n, g, x in now]
    hit = lambda a, b: a.xmin < b.xmax and b.xmin < a.xmax and a.ymin < b.ymax and b.ymin < a.ymax and a.zmin < b.zmax and b.zmin < a.zmax
    bad = {}
    for i, a in enumerate(now):
        if a[3].zmin < -0.5:
            bad[a[0] + " / zemin"] = round(a[3].zmin, 1)
        for b in now[i + 1:]:
            if {a[1], b[1]} == {"Skin"} or not hit(a[3], b[3]):
                continue
            if rise and a[1] == b[1] and a[1] != "Rod":
                continue
            v = sum(p.intersect(q).Volume() for p, bp in a[4] for q, bq in b[4] if hit(bp, bq))
            if v > 60:
                k = f"{a[0]} / {b[0]}"
                bad[k] = round(max(bad.get(k, 0), v / 1000), 2)
    return bad


def mass():
    own = [p for p in parts if p["g"] != "pallet"]
    def lump(sel):
        kg = sum(p["kg"] for p in sel)
        c = [sum(p["kg"] * getattr(p["s"].Center(), k) for p in sel) / kg for k in "xyz"]
        return {"m": kg, "x": c[0], "y": c[1], "z": c[2]}
    by = {}
    for p in own:
        by[p["n"]] = by.get(p["n"], 0) + p["kg"]
    return {"robot": lump(own), "up": lump([p for p in own if p["g"] in ("Lift", "LevF", "LevR", "Rod")]), "body": lump([p for p in own if p["g"] in ("Base", "Steer", "Skin", "Slot")]),
            "parts": {k: round(v, 2) for k, v in sorted(by.items(), key=lambda t: -t[1])}}


if __name__ == "__main__":
    if "clash" in sys.argv:
        for r in [float(v) for v in sys.argv[2:]] or [0, 15, 60, s.RISE]:
            print("kalkış", r, clash(r) or "çakışma yok", flush=True)
    else:
        q = mass()
        (HERE / "data/mass.json").write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
        out = []
        for p in parts:
            v, t = p["s"].tessellate(p["tol"], p["ang"])
            out.append({"n": p["n"], "m": p["m"], "g": p["g"], "v": [round(c, 1) for a in v for c in a.toTuple()], "i": [k for a in t for k in a]})
        (HERE / "model.json").write_text("[\n" + ",\n".join(json.dumps(p, separators=(",", ":"), ensure_ascii=False) for p in out) + "\n]\n")
        print(len(out), "parts", sum(len(p["i"]) for p in out) // 3, "triangles")
        for k in ("robot", "up", "body"):
            print(k, {a: round(b, 1) for a, b in q[k].items()})
        print(list(q["parts"].items())[:22])
