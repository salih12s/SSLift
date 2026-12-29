"""SSLift with one body: every part as a solid, weighed, checked for clashes and written for the viewer.
parca.py            builds it and writes model.json and data/mass.json
cakisma.py          part against part and against the pallet, at several lift heights and steering angles
Groups: Base stands on the wheels, Skin are its covers, Arm carries the drive, Steer turns with it, CasL and CasR are the swivels of the castors, Lift goes up, LevF and LevR turn, Rod is pulled, Pair are the load wheels.
The bought devices are in cihaz.py, the cables in kablo.py, the bolts in civata.py."""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s
from cizim import FONT, add, bx, cyl, join, parts, put, slab, span, tube

L, W, R, CX = s.X1 - s.X0, s.W, 105, (s.X0 + s.X1) / 2
FOOT, SLOT, RED, TOP = s.FOOT, s.SLOT, s.RED, s.TOP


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
SEAM = 868  # the lower covers come off in three pieces: a rear shell that slides on from behind and two front corners
CHARGE = bx((s.X1 - 40, s.X1 + 10), (168, 262), (46, 108))
low = block(FOOT, FOOT + 24, -7, **DN).cut(block(FOOT - 1, FOOT + 25, -11, **DN)).cut(open_front).cut(CHARGE)
wall = block(FOOT + 24, SLOT, 0, **DN).cut(block(FOOT + 23, SLOT + 1, -4, **DN)).cut(open_front).cut(CHARGE)
rear, corner = bx((SEAM + 0.3, 1600), (-500, 500), (0, 200)), lambda q: bx((600, SEAM - 0.3), span(q, 0, 500), (0, 200))
hook = block(42, 80, -2, **DN)
SIDE_TABS, REAR_TABS = ((1150, 1), (1420, 1), (1300, -1)), (-150, 128)  # x and side, y. Each has one M5 into the floor plate
tabs = [join(bx((x - 14, x + 14), span(q, 350, 381), (42, 46)), bx((x - 14, x + 14), span(q, 377, 381), (42, 72)), bx((x - 14, x + 14), span(q, 377, 394), (62, 72)).intersect(hook)) for x, q in SIDE_TABS]
tabs += [join(bx((1450, 1481), (y - 14, y + 14), (42, 46)), bx((1477, 1481), (y - 14, y + 14), (42, 72)), bx((1477, 1494), (y - 14, y + 14), (62, 72)).intersect(hook)) for y in REAR_TABS]
put("arka etek", "rubber", "Skin", low.intersect(rear), rho="plastic")
put("arka alt kapak", "graphite", "Skin", join(wall.intersect(rear), *tabs), rho="plastic")
for q in (1, -1):
    lap = block(FOOT + 26, SLOT - 2, -4.2, **DN).cut(block(FOOT + 25, SLOT, -7, **DN)).intersect(bx((SEAM - 20, SEAM + 22), span(q, 300, 500), (0, 200)))  # tongue behind the rear shell
    boss = bx((707, 717), span(q, 264, 310), (68, 86)).intersect(block(60, 90, -2, **DN))
    put("ön etek", "rubber", "Skin", low.intersect(corner(q)), rho="plastic")
    put("ön köşe kapağı", "graphite", "Skin", join(wall.intersect(corner(q)), lap, boss), rho="plastic")
KNOB = (1438, -289)  # battery switch, its red knob comes up through the cover
up = block(RED, TOP, 0, **UP).edges(">Z").fillet(18).cut(block(RED - 1, TOP - 5, -4, **UP).edges(">Z").fillet(17)).cut(open_front)
put("üst kapak", "red", "Skin", up.cut(bx((CX - 300, CX + 300), (-320, 320), (TOP - 3, TOP + 5), "|Z", 55)).cut(cyl(31, (*KNOB, TOP), 30, "Z")).cut(add(*[bx((716, 743), span(q, 221, 253), (304, 317)) for q in (1, -1)])), rho="plastic")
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

# ---- chassis
D, C = s.DRIVE, s.CASTOR

def tie(q):
    """Arm that holds the rear levers back. It runs through the front wall and is welded along the side plate, which sits in its groove."""
    b = slab(*span(q, s.MID - 15, s.MID + 15), [(545, 13), (705, 13), (800, 36), (800, 60), (780, 68), (545, 68)])
    b = b.cut(bx((540, 660), span(q, s.MID - 4, s.MID + 4), (63.5, 70)))  # shallow groove for the cable of the fork tip sensor
    return b.cut(bx((559, 652), span(q, 150, 230), (s.WHEEL_R - 15.5, s.WHEEL_R + 15.5), "|Y", 15)).cut(bx((717, 810), span(q, 178, 188), (FOOT, 90)))


see = add(*[bx((1000, 1100), span(q, 332, 400), (125, 176)) for q in (1, -1)])  # the light planes run through here
HOLD_X = s.HOLD_X
for q in (1, -1):
    web = bx((717, 1080), span(q, 178, 188), (FOOT, 306)).cut(bx((985, 1075), span(q, 170, 195), (190, 252)))  # window for the ear of the drive arm, room for 7 mm of wheel travel
    web = web.cut(bx((735, 768), span(q, 170, 195), (105, 162), "|Y", 12))  # cables from the lift frame go out here
    web = web.cut(bx((862, 938), span(q, 170, 195), (290, 320))) if q < 0 else web.cut(cyl(8, (735, 183, 82), 20))  # motor cables on the right, oil pipe on the left
    put("şasi yan sacı", "gunmetal", "Base", web.cut(cyl(10, (s.PRESS["pivot"], q * 178, 283), 13)).cut(tie(q)).cut(bx((C["x"] - 48, C["x"] + 48), span(q, 170, 195), (20, 112), "|Y", 12)))  # the castor swings through this recess
    put("ön köşe sacı", "gunmetal", "Base", bx((717, 729), span(q, 188, 384), (62, 95.5)).intersect(block(50, 110, -9, **DN)).cut(tie(q)))
    put("teker rafı", "gunmetal", "Base", bx((866, 1080), span(q, 188, 384), (161, 173)).cut(bx((860, 1090), span(q, 326, 400), (155, 165))).cut(bx((874, 912), span(q, 194, 232), (150, 180), "|Z", 10)))  # cables come up through the opening. Thinner outside, the scanner needs 14 mm above its light plane
    put("raf ucu", "gunmetal", "Base", bx((1068, 1080), span(q, 188, 376), (FOOT + 10, 161)).cut(see).cut(cyl(11, (1074, q * 232, 143), 20, "X")))
    put("akü yan sacı", "gunmetal", "Base", join(bx((1090, 1428), span(q, 250, 258), (FOOT + 8, 200)).cut(bx((1210, 1264), (240, 270), (62, 126), "|Y", 8)), *[join(bx((x - 20, x + 20), span(q, 250, 258), (200, 284)), bx((x - 20, x + 20), span(q, 250, 292), (276, 284))) if q > 0 else bx((x - 23, x + 23), (-258, -250), (200, 297)).cut(bx((x - 18.5, x + 18.5), (-260, -248), (283.5, 290.5))) for x in HOLD_X]).cut(bx((1365, 1445), (-262, -246), (92, 176))))
    put("kızak rayı", "black", "Base", bx((650, 705), span(q, s.RAIL["y"][0], s.RAIL["y"][1]), (40, 316)).cut(bx((659, 695), span(q, 200, 247), (30, 330))))
    put("ray kolu yatağı", "gunmetal", "Base", tie(q))
for x in HOLD_X:
    put("akü tutucu", "gunmetal", "Base", bx((x - 18, x + 18), (-259, 290), (284, 290)))
    put("akü tutucu lastiği", "rubber", "Base", bx((x - 18, x + 18), (-200, 230), (278, 284)), rho="rubber")
put("ön duvar", "black", "Base", bx((705, 717), (-258, 258), (FOOT, 306)).cut(add(tie(1), tie(-1))).cut(add(cyl(8, (711, 78, 82), 20, "X"), *[bx((700, 720), (y - 18, y + 18), (76, 104), "|X", 13) for y in (135, -135)])))
put("orta duvar", "gunmetal", "Base", bx((1080, 1090), (-380, 380), (FOOT + 28, 300)).union(bx((1080, 1090), (-370, 370), (FOOT, FOOT + 28))).cut(see).cut(add(cyl(11, (1085, 232, 143), 20, "X"), *[bx((1070, 1100), span(q, 196, 334), (289, 320)) for q in (1, -1)], *[bx((1070, 1100), span(q, 196, 262), (236, 320), "|X", 10) for q in (1, -1)])))
put("akü tabanı", "gunmetal", "Base", bx((1090, 1490), (-384, 384), (FOOT, FOOT + 8)).intersect(block(20, 60, -19, **DN)))
put("arka duvar", "gunmetal", "Base", join(bx((1428, 1438), (-258, 258), (62, 230)).cut(bx((1420, 1450), (-300, 300), (128, 176))), bx((1426.5, 1432), (-250, 250), (FOOT + 8, 62))).cut(bx((1420, 1445), (178, 252), (54, 102), "|X", 8)).cut(bx((1420, 1445), (-262, -246), (92, 130))))
foot = join(bx((634, 705), (-62, 62), (28, 40)), *[bx((634, 705), (y, y + 12), (40, 120)) for y in (-62, 50)]).edges("<X and |Y").chamfer(5)
put("silindir ayağı", "gunmetal", "Base", foot.cut(cyl(8, (668, 56, 82), 12)))

# ---- drive HW210 on its arm
x, ax = D["x"], D["r"]
pz, px = 283, s.PRESS["pivot"]
arm = join(bx((px, x + 150), (-150, 150), (277, 289)), bx((x + 90, 1062), (-172, 172), (277, 289)), cyl(18, (px, 0, pz), 165), *[bx((998, 1062), span(q, 160, 172), (204, 277)) for q in (1, -1)])
put("tahrik kolu", "gunmetal", "Arm", arm.cut(cyl(11.5, (px, 0, pz), 170)).cut(cyl(56, (x, 0, 283), 20, "Z")))
for q in (1, -1):
    put("tahrik kolu burcu", "brass", "Arm", tube(11.5, 10, (px, q * 155, pz), 10, "Y"))
    put("tahrik kolu mili", "steel", "Base", join(cyl(10, (px, q * 165.5, pz), 22.5), bx((px - 23, px + 23), span(q, 188, 193), (pz - 12, pz + 12), "|Y", 11)))
    put("kol kulağı", "gunmetal", "Arm", join(bx((998, 1062), span(q, 172, 182), (204, 240)), bx((998, 1062), span(q, 182, 256), (204, 216)).edges("|Z").edges(">X").edges(">Y" if q > 0 else "<Y").chamfer(16)))  # the cut corner lets the supply cable of the drive go down
    put("yay üstü", "gunmetal", "Base", join(bx((976, 1074), span(q, 188, 262), (300, 306)), *[bx(v, span(q, 188, 196), (256, 306)) for v in ((976, 996), (1052, 1074))]))
for q in (1, -1):  # two small oil rams on the lift pressure and two springs press the drive wheel down
    put("baskı silindiri", "chrome", "Base", join(cyl(11, (1010, q * 204, 262), 37, "Z"), cyl(5, (1010, q * 204, 222), 6, "Z")), 0.3)
    turns = cq.Workplane(cq.Plane(origin=(17.5, 0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))).circle(2.5).sweep(cq.Workplane(obj=cq.Wire.makeHelix(78 / 8.5, 78, 17.5)), isFrenet=True).translate((1030, q * 236, 219))
    put("baskı yayı", "steel", "Base", turns, 0.35, tol=0.8, ang=0.5)
    put("yay göbeği", "steel", "Arm", cyl(11, (1030, q * 236, 224), 8, "Z"))
    put("yay göbeği", "steel", "Base", cyl(11, (1030, q * 236, 292), 8, "Z"))

# ---- castors, drawn from the data sheet
for q in (1, -1):
    x, y, R_ = C["x"], q * C["y"], C["r"]
    put("yan teker takozu", "gunmetal", "Base", add(*[bx((x - 50, x + 50), (y + t * 30 - 12.5, y + t * 30 + 12.5), (C["h"], 161)) for t in (1, -1)]))
    put("yan teker tablası", "steel", "Base", join(bx((x - 50, x + 50), (y - 42.5, y + 42.5), (C["h"] - 5, C["h"]), "|Z", 6), cyl(33, (x, y, C["h"] - 8), 3, "Z")), 0.45)
    g = "CasL" if q > 0 else "CasR"
    crown = cyl(35, (x, y, C["h"] - 14), 3, "Z")
    legs = [slab(y + t * 27 - 1.75, y + t * 27 + 1.75, [(x - 24, 119), (x + 28, 119), (x + 60, 58), (x + 54, 38), (x + 38, 38), (x + 26, 58)]) for t in (1, -1)]
    put("yan teker çatalı", "steel", g, join(crown, *[bx((x - 24, x + 28), (y + t * 27 - 1.75, y + t * 27 + 1.75), (112, 119)) for t in (1, -1)], *legs).cut(cyl(7.5, (x + C["off"], y, R_), 40)), 0.35)
    put("yan teker", "orange", g, tube(R_, 40, (x + C["off"], y, R_), C["w"] / 2, "Y").edges("%CIRCLE").fillet(3), 0.25)
    put("yan teker göbeği", "alloy", g, tube(40, 7.5, (x + C["off"], y, R_), 19, "Y").cut(add(*[tube(35, 16, (x + C["off"], y + t * 18, R_), 7, "Y") for t in (1, -1)])), 0.3)
    put("yan teker aksı", "steel", g, join(cyl(7.5, (x + C["off"], y, R_), 28.75), *[cyl(9, (x + C["off"], y + t * 31, R_), 2.6) for t in (1, -1)]), 0.1)

# ---- lift: ram, guide, frame, runners
m = s.RAM
put("kaldırma silindiri", "steel", "Base", join(tube(34, 27, (m["x"], 0, 127.5), 77.5), tube(34, m["d"] / 2 + 0.3, (m["x"], 0, 212.5), 7.5), cyl(34, (m["x"], 0, 45), 5, "Z")).cut(cyl(4, (m["x"], 30, 82), 10)))
put("kaldırma mili", "chrome", "Lift", cyl(m["d"] / 2, (m["x"], 0, 138.5), 87.5, "Z"))
gap = add(*[bx((600, 720), span(q, s.MID - 72.2, s.MID + 72.2), (0, s.SKIN - 8)) for q in (1, -1)])  # room for the rear levers and their slot
plate = bx((620, 632), (-212, 212), (s.UNDER, 246)).cut(bx((615, 640), (-66, 66), (-40, 130), "|X", 9)).cut(gap).cut(bx((615, 640), (-88, -60), (92, 122), "|X", 5))  # the notch lets the plug of the pallet camera out
cap = bx((632, 698), (-206, 206), (226, 246)).cut(bx((690, 700), (-300, 300), (200, 250)))
arms = [bx((632, 648), span(q, y0, y0 + 12), (90, 226)) for q in (1, -1) for y0 in (110, 194)]
arms_ = add(*arms)
put("kaldırma kızağı", "graphite", "Lift", join(plate, cap, *arms, *[bx((632, 690), span(q, 86, 98), (130, 226)) for q in (1, -1)]))
put("kızak kapağı", "black", "Lift", bx((612, 620), (-214, 214), (92, 256), "|X", 14).cut(bx((600, 613.1), (-151, 151), (231, 241))).cut(bx((600, 630), (-64, 64), (90, 126.5))).cut(bx((612.9, 621), (-70, -62), (110, 236))).cut(bx((615, 621), (-79, -62), (105, 115))), rho="plastic")
put("kızak ışığı", "led", "Lift", bx((610.5, 613), (-150, 150), (232, 240), "|X", 3.9), 0.05)
for q in (1, -1):
    put("kızak makarası", "steel", "Lift", add(*[tube(s.ROLLER, 7.5, (677, q * 234, z), 9.5, "Y") for z in s.RAIL["z"]]), 0.2)
    put("makara mili ucu", "steel", "Lift", add(*[cyl(7.5, (677, q * 234, z), 10) for z in s.RAIL["z"]]))  # one turned piece with the pin
    put("makara mili", "steel", "Lift", add(*[cyl(9, (677, q * 218, z), 6) for z in s.RAIL["z"]]))
    put("kızak yan pabucu", "white", "Lift", add(*[cyl(15, (677, q * 245.4, z), 1.4) for z in s.RAIL["z"]]), 0.01)  # takes the load that lies off the middle to the side
    put("makara plakası", "graphite", "Lift", join(bx((632, 692), span(q, 196, 212), (70, 226)), bx((632, 692), span(q, 202, 212), (51, 71))).cut(bx((630, 648), span(q, 190, 206), (90, 226))))
    y0, y1 = s.IN, s.OUT
    run = bx((s.TIP, s.ROOT + 12), span(q, y0, y1), (s.UNDER, s.SKIN))
    nose = cq.Workplane("XY").polyline([(s.TIP, q * (y0 + 28)), (s.TIP + 50, q * y0), (700, q * y0), (700, q * y1), (s.TIP + 50, q * y1), (s.TIP, q * (y1 - 28))]).close().extrude(200)
    prow = cq.Workplane("XZ").polyline([(s.TIP, 36), (s.TIP, 60), (s.TIP + 50, s.SKIN), (700, s.SKIN), (700, s.UNDER), (s.TIP + 12, s.UNDER)]).close().extrude(400, both=True)
    run = run.intersect(nose).intersect(prow)
    run = run.cut(bx((s.TIP + 48, s.ROOT), span(q, y0 + 8, y1 - 8), (0, s.SKIN - 8))).cut(bx((-411, -259), span(q, s.MID - 39, s.MID + 39), (60, 100), "|Z", 10))
    lips = [bx((a, b), span(q, u, v), (s.UNDER, s.UNDER + h)) for a, b, w, h in ((-200, 440, 30, 8), (-305, 462, 22, 12)) for u, v in ((y0 + 7, y0 + w), (y1 - w, y1 - 7))]  # bottom flanges, clear of the pull bars above them
    root = [bx((s.ROOT, 648), span(q, 100, y1), (s.UNDER, 98)), bx((604, 648), span(q, 100, y1), (s.SKIN - 8, 91)), bx((s.ROOT, 648), span(q, 100, y1), (90, 108))]  # beam that carries both walls to the lift frame
    ribs = [slab(*span(1, q * s.MID + t * 18, q * s.MID + t * 35), [(360, 75), (430, s.UNDER), (475, 17), (520, 17), (545, 30), (612, 51), (648, 51), (648, 80), (360, 80)]) for t in (1, -1)]
    boss = [cyl(18, (x, q * s.MID + t * (s.MID - s.IN - 4), s.PIV_Z), 4) for x in (s.PIV_X, s.REAR_X) for t in (1, -1)]  # closes the pin hole at the bottom
    boss += [slab(*span(1, q * s.MID + t * 72, q * s.MID + t * 80), pts) for t in (1, -1) for pts in ([(420, 31), (475, 17), (525, 17), (580, 31)], [(-497, 31), (-482, 19), (-455, 19), (-385, 31)])]
    slots = add(*[bx((x - 33, x + 34), span(1, q * s.MID + t * 43.5, q * s.MID + t * 72), (60, 81)) for x in (s.PIV_X, s.REAR_X) for t in (1, -1)])  # room for the eyes of levers and pull bars, 1 mm skin stays
    fade = cq.Workplane("XY").polyline([(624, q * 222.1), (649, q * 222.1), (649, q * 212)]).close().extrude(74)  # no step where the rib ends beside the roller plate
    drop, back, _ = s.bar_arm(s.RISE)
    door = cyl(7, (s.REAR_X + s.ARM * math.cos(math.radians(90) + (s.lever(0)[0] + s.lever(s.RISE)[0]) / 2 - s.lever(0)[0]) + back, q * s.MID, s.PIV_Z + drop), 40)  # the bar pins go in through these holes while the forks are up
    ribs = [v.cut(fade).cut(door) for v in ribs]
    pocket = slab(*span(1, q * s.MID - 34, q * s.MID + 34), [(s.TIP + 4, 20), (s.TIP + 4, 54), (s.TIP + 38, 69), (s.TIP + 49, 69), (s.TIP + 49, 20)]).union(bx((s.TIP - 5, s.TIP + 10), span(1, q * s.MID - 10, q * s.MID + 10), (40, 54)))  # fork tip sensor
    put("çatal", "graphite", "Lift", join(join(run, *lips, *root, *boss).cut(gap), *ribs, *[cyl(18, (s.REAR_X, q * s.MID + t * 27, s.PIV_Z), 9) for t in (1, -1)]).cut(plate).cut(arms_).cut(bx((632, 692), span(q, 202, 212), (51, 71))).cut(bx((632, 692), span(q, 196, 212), (70, 226))).cut(slots).cut(add(*[cyl(s.PIN, (x, q * s.MID, s.PIV_Z), 100) for x in (s.PIV_X, s.REAR_X)])).cut(pocket))
    put("çatal kırmızı şeridi", "red", "Lift", add(*[bx((-480, 606), span(q, a, b), (44, 56)) for a, b in ((y0 - 0.8, y0), (y1, y1 + 0.8))]), 0.05)
    put("çatal lastiği", "rubber", "Lift", add(bx((-248, 600), span(q, y0 + 16, y1 - 16), (s.SKIN, s.LOW), "|Z", 10), bx((-490, -422), span(q, y0 + 16, y1 - 16), (s.SKIN, s.LOW))), rho="rubber")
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
            keep = slab(*yy(41.4, 44.4), [(p[0] - 9, p[1] + 1), (p[0] - 9, p[1] + 8), (p[0] + 12, p[1] + 8), (px + 54, s.PIV_Z + 7), (px + 54, s.PIV_Z - 7), (px + 40, s.PIV_Z - 7), (px + 20, s.PIV_Z + 17), (p[0] + 8, p[1] + 1)])
            put("çubuk pimi", "chrome", g, disc(s.BOLT, *p, 41, 71.4).cut(keep))
            put("pim kilidi", "steel", g, keep)
            put("çubuk burcu", "brass", "Rod", tube(s.HOLE, s.BOLT, (p[0], c + t * 58.5, p[1]), 6.5, "Y"))
            put("kol burcu", "brass", g, tube(s.HUB, s.PIN, (px, c + t * 58.5, s.PIV_Z), 12.5, "Y"))
            if g == "LevF":
                put("teker mafsal mili", "chrome", g, disc(8, *e, 36.4, 71.4))
        pin = cyl(s.PIN, (px, q * s.MID, s.PIV_Z), s.MID - s.IN - 0.4)
        holes = add(cyl(s.HUB, (px, c, s.PIV_Z), 90), *[cyl(s.BOLT, (p[0], c + t * 58, p[1]), 16) for t in (1, -1)], cyl(8, (e[0], c, e[1]), 73))
        put("kaldırma kolu", "steel", g, (join(cyl(15.5, (px, c, s.PIV_Z), 46), *solids) if g == "LevF" else join(*solids)).cut(holes))
        put("kol mili", "graphite", "Lift", pin)
        if g == "LevR":
            put("arka kol makarası", "steel", "Slot", tube(15, 9, (e[0], q * s.MID, s.WHEEL_R), 17, "Y"))
            put("makara burcu", "brass", "Slot", tube(9, 8, (e[0], q * s.MID, s.WHEEL_R), 17, "Y"))
            put("arka makara mili", "chrome", "LevR", cyl(8, (e[0], q * s.MID, e[1]), 71.4))
        else:
            for t in (1, -1):
                put("teker yan sacı", "steel", "Pair", bx((e[0] - 58, e[0] + 58), (q * s.MID + t * 40.5 - 3.5, q * s.MID + t * 40.5 + 3.5), (26, 54), "|Y", 13).cut(cyl(8.2, (e[0], q * s.MID, s.WHEEL_R), 60)))
            for t in (1, -1):
                w = (e[0] + t * s.PAIR / 2, q * s.MID, s.WHEEL_R)
                put("yük tekeri", "orange", "Pair", tube(s.WHEEL_R, 33, w, s.WHEEL_W / 2, "Y").edges("%CIRCLE").fillet(2), 0.35)
                put("yük tekeri göbeği", "steel", "Pair", tube(33, 23.5, w, 34, "Y"), 0.45)
                put("yük tekeri rulmanı", "chrome", "Pair", add(*[tube(23.5, 10, (w[0], w[1] + k * 27.5, w[2]), 6.9, "Y") for k in (1, -1)]), 0.2)
                put("teker aksı", "chrome", "Pair", cyl(10, w, 36.9))
                put("teker ara halkası", "steel", "Pair", add(*[tube(13, 10, (w[0], w[1] + k * 35.7, w[2]), 1.2, "Y") for k in (1, -1)]))
    pz = s.PIV_Z + s.ARM * math.sin(th)
    px0 = s.PIV_X + s.ARM * math.cos(th)
    px1 = s.REAR_X + s.ARM * math.cos(th)
    for t in (1, -1):
        a, b = span(1, q * s.MID + t * s.BAR[0], q * s.MID + t * s.BAR[1])
        c, h = (a + b) / 2, (b - a) / 2
        bar = join(slab(a, b, [(px0 + 7, pz + 12.12), (px0 + 18, pz + 6.5), (px1 - 18, pz + 6.5), (px1 - 7, pz + 12.12), (px1 - 7, pz - 12.12), (px1 - 14, pz - 9), (px0 + 14, pz - 9), (px0 + 7, pz - 12.12)]), cyl(s.EYE, (px0, c, pz), h), cyl(s.EYE, (px1, c, pz), h)).cut(cyl(s.HOLE, (px0, c, pz), 9)).cut(cyl(s.HOLE, (px1, c, pz), 9))
        put("çekme çubuğu", "chrome", "Rod", bar)

# ---- feet that carry the top cover
for q in (1, -1):
    put("kapak ayağı", "gunmetal", "Base", join(bx((717, 721), span(q, 222, 252), (305, 317)), bx((717, 742), span(q, 222, 252), (311, 317))))
    put("kapak ayağı", "gunmetal", "Base", join(bx((1080, 1090), span(q, 340, 370), (300, 317)), bx((1090, 1108), span(q, 340, 370), (311, 317))))
    put("kapak ayağı", "gunmetal", "Base", join(bx((1438, 1442), span(q, 130, 170), (190, 317)), bx((1438, 1466), span(q, 130, 170), (311, 317))))

sys.modules.setdefault("model", sys.modules[__name__])  # cihaz.py uses the cover shapes from here
import cihaz
cihaz.build()
if not hasattr(s, "NO_BOLTS"):  # the solid model check works without the small holes
    import civata
    civata.fit(parts, put)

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
