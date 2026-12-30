"""The bought devices of SSLift with their real outline, sockets and type plates, and the shelves and brackets that carry them.
Sizes come from the data sheets listed in elektrik.py. Where a sheet does not show a socket, its place is our assumption, see the open points there.
model.py calls build(). Each device adds its solids to parts, its printed faces to faces and its sockets to ports. The cables in kablo.py start and end at these sockets."""
import math

import cadquery as cq

import civata
import spec as s
from cizim import Unit, add, bx, cyl, join, put, slab, span, tube

UP, REAR, RIGHT, LEFT = (0, 0, 1), (1, 0, 0), (0, -1, 0), (0, 1, 0)
SHELF = 185  # top of the two front shelves
K_SHELF = 224


def steel(name, *shapes, bolts=None, **more):
    put(name, "gunmetal", "Base", join(*shapes) if len(shapes) > 1 else shapes[0], **more)


def rail(n, origin, long, x, normal):
    """Top hat rail 35 x 7.5, its back on the origin."""
    u = Unit("ray35", "taşıma rayı", 0, origin, x, normal, electric=0)
    w = cq.Workplane("YZ").polyline([(-17.5, 6.5), (-12.5, 6.5), (-12.5, 0), (12.5, 0), (12.5, 6.5), (17.5, 6.5), (17.5, 7.5), (11.5, 7.5), (11.5, 1), (-11.5, 1), (-11.5, 7.5), (-17.5, 7.5)]).close().extrude(long / 2, both=True)
    u.add("", "steel", w)
    from cizim import parts
    parts[-1]["kg"] = parts[-1]["s"].Volume() * 7.85e-6


SLOT = bx((-200, 200), (-18, 18), (-3, 8))  # room for the rail in the back of a device


def din(uid, name, kg, origin, x, n, w, h, d, mat, r=1.0):
    u = Unit(uid, name, kg, origin, x, n)
    u.add("kasa", mat, bx((-w / 2, w / 2), (-h / 2, h / 2), (0, d), "|Z", r).cut(SLOT))
    return u


def clamps(u, rows, d, names=None):
    """Terminals with four clamps, 5.2 mm wide, side by side along X. A is the upper end, D the lower."""
    for i in range(rows):
        no = names[i] if names else i + 1
        for n, y in (("A", 30), ("B", 21), ("C", -21), ("D", -30)):
            u.port(f"{no}{n}", ((i + 0.5 - rows / 2) * 5.2, y, d), (0, 0, 1), "klemens")


def lens(u, x, y, z, r, d=1.2):
    u.add("mercek", "lens", cyl(r, (x, y, z), d, "Z"))


def scanners():
    for k, (cx, cy, turn) in enumerate(s.EYES):
        a = math.radians(turn)
        out, side = (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)
        # own axes: X to the left of the light, Y towards the light, Z up
        u = Unit(f"tarayıcı{k + 1}", "güvenlik tarayıcısı", 0.67, (cx, cy, s.EYE_Z - 50.5), (out[1], -out[0], 0), UP)
        base = bx((-50.3, 50.3), (-50.3, 52.2), (0, 35), "|Z", 9).cut(bx((-24, 24), (49.6, 60), (7, 30)))
        ears = add(*[cyl(9, (q * 51.4, y, 19), 1.9, "X") for q in (1, -1) for y in (-24, 20)])
        u.add("gövde", "yellow", base.union(ears))
        u.add("camı", "glass", cyl(37.5, (0, 0, 47.5), 12.5, "Z"))
        u.add("üstü", "black", tube(45, 41, (0, 0, 61), 2.5, "Z").union(cyl(43, (0, 0, 70.1), 10.1, "Z").edges(">Z").fillet(2.5)))
        u.add("fişi", "black", bx((-32.5, 32.5), (-65.3, -50.3), (2, 35), "|Z", 2))
        u.face("tarayıcı", (0, 49.6, 18.5), 46, 22, "y+")
        u.port("güç", (-14, -65.3, 18), (0, -1, 0), "çıkış").port("ağ", (14, -65.3, 18), (0, -1, 0), "çıkış").done()
        # bracket: a base plate and two cheeks that hold the scanner at its four M5 threads
        at = lambda w: w.rotate((0, 0, 0), (0, 0, 1), turn - 90).translate((cx, cy, 0))
        z0 = s.EYE_Z - 50.5
        cheeks = [at(bx(span(q, 53.4, 56.4), (-34, 30), (z0 - 4, z0 + 26))) for q in (1, -1)]
        plate = at(bx((-56.4, 56.4), (-52, 46), (z0 - 4, z0)))
        for q in (1, -1):
            w = (q * out[1], -q * out[0], 0)
            pts = [tuple(c + w[j] * 56.4 + out[j] * y for j, c in enumerate((cx, cy, 0)))[:2] + (z0 + 19,) for y in (-24, 20)]
            civata.bolt("tarayıcı", ("tarayıcı braketi", "güvenlik tarayıcısı, gövde"), 5, pts, tuple(-v for v in w), 3.1, 7, head="button")
        if k < 2:
            q = 1 if cy > 0 else -1
            shape = join(plate, bx((717, 760), span(q, 205, 300), (z0 - 4, z0)).cut(bx((710, 729), span(q, 223, 239), (80, 110))), *cheeks)
            from model import DN, block
            steel("tarayıcı braketi", shape.intersect(block(80, 130, -6, **DN)))
            civata.bolt("tarayıcı braketi", ("tarayıcı braketi", "ön köşe sacı"), 6, [(723, q * y, z0) for y in (215, 258)], (0, 0, -1), 4, 12)
        else:
            foot = [bx((1340, 1344), (-346, -278), (42, z0)), bx((1324, 1344), (-346, -278), (42, 46)), bx((1340, 1368), (-346, -278), (z0 - 4, z0)), *[bx((1344, 1380), (y - 2, y + 2), (z0 - 40, z0 - 4)).intersect(slab(-400, 0, [(1344, z0 - 40), (1380, z0 - 4), (1344, z0 - 4)])) for y in (-344, -280)]]
            steel("tarayıcı braketi", join(plate, *cheeks, *foot))
            civata.bolt("tarayıcı braketi", ("tarayıcı braketi", "akü tabanı"), 6, [(1332, y, 46) for y in (-330, -294)], (0, 0, -1), 4, 8, head="button")


def battery():
    u = Unit("akü", "akü", s.BATTERY["kg"], (1259, 15, 43), electric=1)
    u.add("kasa", "black", bx((-150, 150), (-200, 200), (0, 225.5), "|Z", 6))
    u.add("ayaklar", "black", *[bx((q * 105 - 25, q * 105 + 25), t, (0, 4)) for q in (1, -1) for t in ((200, 230), (-230, -200))])
    u.add("kapak", "graphite", bx((-167, 167), (-217, 217), (225.5, 234.5), "|Z", 6))
    grip = lambda y: join(bx((-42, 42), (y - 4, y + 4), (238.5, 243.5), "|X", 2), *[bx((q * 38 - 5, q * 38 + 5), (y - 12, y + 12), (234.5, 239)) for q in (1, -1)])
    u.add("kulplar", "chrome", grip(-112), grip(112))
    u.add("kapak vidaları", "chrome", *[cyl(3.6, (x, y, 235.6), 1.1, "Z") for x in (-159, 159) for y in (-200, -100, 0, 100, 200)])
    u.add("ön kutu", "black", bx((-70, 70), (-260, -200), (33, 174), "|Y", 4))
    for q, n in ((-1, "eksi"), (1, "artı")):
        u.add("çıkış " + n, "graphite", tube(21, 13, (q * 109, -204, 193), 4, "Y").union(cyl(15, (q * 109, -211, 193), 9, "Y").cut(cyl(9, (q * 109, -216, 193), 5, "Y"))))
        u.port(n, (q * 109, -220, 193), (0, -1, 0), "akü")
    u.face("akü yüz", (0, -200, 200), 56, 16, "y-").face("akü", (0, 0, 234.5), 128, 55, "z").done()


def hold_label():
    from cizim import faces
    f = [f for f in faces if f["key"] == "akü"][0]  # turned a quarter so it stays readable between the two bars
    c = [sum(p[k] for p in f["q"]) / 4 for k in range(3)]
    f["q"] = [(c[0] + a * 27, c[1] + b * 62, c[2]) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def servo(uid, name, kg, origin, long, wide, body, high, key, plug):
    """Kinco drive lying on its back, bus sockets to the front of the robot, all other sockets to the middle."""
    u = Unit(uid, name, kg, origin, (0, 1, 0), UP)
    h, w = long / 2, wide / 2
    back = bx((-w, -w + body + 5), (-h, h), (0, 3))
    u.add("taban", "alloy", back)
    u.add("kasa", "black", bx((-w, -w + body), (-h + 9, h - 9), (3, high), "|Z", 1.5))
    f = lambda k: h - k * long
    u.add("güç klemensi", "motor" if False else "graphite", bx((-w + body, w), (f(0.955), f(0.56)), (4, high - 5)))
    u.add("X4", "steel", bx((-w + body, -w + body + 5), (f(0.52), f(0.40)), (high / 2 - 6, high / 2 + 6), "|X", 2))
    u.add("X3", "green", bx((-w + body, -w + body + 11), (f(0.375), f(0.22)), (high / 2 - 7, high / 2 + 7)))
    u.face(key + " üst", (-w + body / 2, 0, high), long - 20, body - 4, "z")
    from cizim import faces
    q = faces[-1]["q"]
    c = [sum(p[k] for p in q) / 4 for k in range(3)]
    faces[-1]["q"] = [(c[0] + a * (long - 20) / 2, c[1] + b * (body - 4) / 2, c[2]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u.face(key + " yan", (-w + body, 0, high / 2 + 1), long - 20, high - 5, "x+")
    u.face("fd bus", (5, h - 9, high / 2 + 1), 46, 20, "y+")
    for n, x in (("x1a", 19), ("x1b", 2)):
        u.port(n, (x, h - 9, high / 2), (0, 1, 0), plug)
    u.port("x2", (-w + body, f(0.14), high / 2), (1, 0, 0), "rj45")
    for i in range(12):  # X3: 1 to 6 above, 7 to 12 below
        u.port(f"x3-{i + 1}", (-w + body + 11, f(0.2975) + (2.5 - i % 6) * 3.5, high / 2 + (3.5 if i < 6 else -3.5)), (1, 0, 0), "klemens")
    u.port("x4", (-w + body + 5, f(0.46), high / 2), (1, 0, 0), "dsub")
    for i, n in enumerate(("pe", "w", "v", "u", "rb-", "dc-", "dc+")):
        u.port(n, (w, f(0.59 + 0.056 * i), high / 2), (1, 0, 0), "klemens")
    u.done()


def front():
    # right: computer on a shelf over the scanner, the two motor drives on the wheel shelf
    steel("bilgisayar rafı", bx((722, 866), (-322, -190), (183, SHELF), "|Z", 6).union(bx((864, 866), (-322, -192), (161, 184))).union(bx((742, 862), (-190.1, -188), (183, 205))))
    civata.bolt("bilgisayar rafı", ("bilgisayar rafı", "şasi yan sacı"), 5, [(x, -190, 196) for x in (755, 848)], (0, 1, 0), 2, 10, head="button")
    civata.bolt("bilgisayar rafı", ("bilgisayar rafı", "teker rafı"), 5, [(864, y, 169) for y in (-300, -214)], (1, 0, 0), 2, 14, head="button")
    u = Unit("bilgisayar", "bilgisayar", 1.1, (793, -317, SHELF + 1))
    box = bx((-65, 65), (1.5, 125), (0, 40), "|Z", 3)
    u.add("kasa", "alloy", box)
    u.add("ön yüz", "black", bx((-65, 65), (0, 1.5), (1, 40)))
    lid = bx((-65, 65), (0, 125), (40, 65), "|Z", 3).cut(cyl(48, (0, 62.5, 60), 9, "Z")).cut(add(*[bx((x - 1.1, x + 1.1), (-1, 6), (43, 66)) for x in range(-58, 60, 5)], *[bx((x - 1.1, x + 1.1), (119, 126), (43, 66)) for x in range(-58, 60, 5)], *[bx(span(q, 60, 66), (y - 1.1, y + 1.1), (43, 66)) for q in (1, -1) for y in range(10, 118, 5)]))
    u.add("kapak", "black", lid)
    fan = [cyl(17, (0, 62.5, 55), 3, "Z")] + [bx((-5, 5), (17, 45), (-1.2, 1.2)).rotate((0, 0, 0), (0, 1, 0), 25).rotate((0, 0, 0), (0, 0, 1), 40 * i).translate((0, 62.5, 55)) for i in range(9)]
    u.add("fan", "graphite", *fan)
    u.add("ızgara", "black", *[tube(r, r - 1.4, (0, 62.5, 63.4), 0.8, "Z") for r in (20, 29, 38, 47)], bx((-47, 47), (61.5, 63.5), (62.6, 64.2)), bx((-1, 1), (15.5, 109.5), (62.6, 64.2)))
    u.add("ayaklar", "rubber", *[cyl(6, (x, y, -0.5), 0.5, "Z") for x in (-52, 52) for y in (15, 110)])
    u.add("USB ve ağ yuvaları", "steel", *[bx((x - 7, x + 7), (-0.8, 1), (z - 3.2, z + 3.2)).cut(bx((x - 6, x + 6), (-2, 2), (z - 2.2, z + 2.2))) for x in (-18, -1) for z in (12.6, 20.6)], *[bx((x - 8, x + 8), (-0.8, 1), (10.5, 23.5)).cut(bx((x - 6, x + 6), (-2, 2), (12.4, 21.4))) for x in (23, 43)])
    u.face("j4012 ön", (0, 0, 20.5), 126, 36, "y-")
    u.port("can0", (-51, 0, 30), (0, -1, 0), "xt30").port("güç", (-31, 0, 30), (0, -1, 0), "xt30").port("can1", (-15.8, 0, 32), (0, -1, 0), "ince").port("can1b", (-1, 0, 32), (0, -1, 0), "ince")
    for n, x, z in (("usb1", -18, 20.6), ("usb2", -18, 12.6), ("usb3", -1, 20.6), ("usb4", -1, 12.6)):
        u.port(n, (x, 0, z), (0, -1, 0), "usb")
    u.port("lan1", (23, 0, 17), (0, -1, 0), "rj45").port("lan2", (43, 0, 17), (0, -1, 0), "rj45").done()
    civata.bolt("bilgisayar", ("bilgisayar rafı", "bilgisayar, kasa"), 4, [(793 + x, -317 + y, 183) for x in (-56, 56) for y in (28, 97)], UP, 3, 6, head="button")

    servo("fd144", "yürüme sürücüsü", 1.09, (978, -331, 173), 200, 106, 95.5, 37, "fd144", "rj45k")
    civata.bolt("yürüme sürücüsü", ("yürüme sürücüsü, taban", "teker rafı"), 5, [(978 + 98 - 1.2, -331 - 53 + 95.5 * 0.3, 176), (978 - 98 + 1.2, -331 - 53 + 95.5 * 0.62, 176)], (0, 0, -1), 3, 8)
    bridge = join(bx((864, 1080), (-386, -292), (224, 226), "|Z", 3), bx((864, 866), (-384, -358), (162, 225)), bx((1078, 1080), (-376, -300), (224, 250)))
    steel("sürücü köprüsü", bridge)
    civata.bolt("sürücü köprüsü", ("sürücü köprüsü", "teker rafı"), 4, [(864, y, 169) for y in (-377, -365)], (1, 0, 0), 2, 10, head="button")
    civata.bolt("sürücü köprüsü", ("sürücü köprüsü", "orta duvar"), 5, [(1078, y, 241) for y in (-368, -308)], (1, 0, 0), 2, 9, head="button")
    servo("fd124", "yön sürücüsü", 0.5, (938.5, -339.7, 226), 141, 88.5, 75.5, 25.4, "fd124", "rj45k")
    civata.bolt("yön sürücüsü", ("yön sürücüsü, taban", "sürücü köprüsü"), 5, [(938.5 + 69.3, -339.7 - 44.25 + 75.5 * 0.3, 229), (938.5 - 69.3, -339.7 - 44.25 + 75.5 * 0.62, 229)], (0, 0, -1), 5, 5, head="button")
    u = Unit("ebx3", "kodlayıcı ayırıcı", 0.25, (1045, -339, 226), UP and (1, 0, 0), UP)
    u.add("kasa", "alloy", bx((-31, 31), (-46, 46), (0, 28), "|Z", 3)).face("ebx3", (0, 0, 28), 60, 90)
    u.add("klemensler", "green", *[bx((-28, 28), (y - 2.6, y + 2.6), (28, 34)) for y in (-15, -7)])
    u.port("giriş", (-24, 46, 14), (0, 1, 0), "kelepçe").port("sürücüye", (-10, 46, 20), (0, 1, 0), "kelepçe").port("moc", (16, 46, 14), (0, 1, 0), "dsubd").done()

    # left: switch and router over the scanner
    shelf = bx((722, 866), (190, 362), (183, SHELF), "|Z", 6).intersect(bx((700, 900), (0, 400), (0, 400)).edges("|Z and <X and >Y").fillet(70).translate((22, -38, 0)))
    steel("ağ rafı", shelf.cut(bx((796, 852), (196, 232), (170, 190), "|Z", 10)), bx((864, 866), (192, 340), (161, 184)), bx((772, 862), (188, 190.1), (183, 205)))  # the opening lets the scanner cables up
    civata.bolt("ağ rafı", ("ağ rafı", "şasi yan sacı"), 5, [(x, 190, 196) for x in (785, 848)], (0, -1, 0), 2, 10, head="button")
    civata.bolt("ağ rafı", ("ağ rafı", "teker rafı"), 5, [(864, y, 169) for y in (300, 214)], (1, 0, 0), 2, 14, head="button")
    for uid, name, kg, z, d, k in (("tsw100", "ağ anahtarı", 0.35, SHELF + 1, 101.2, "tsw"), ("rutx10", "kablosuz yönlendirici", 0.355, SHELF + 34.5, 95.2, "rut")):
        u = Unit(uid, name, kg, (839, 297.5, z), (0, 1, 0), UP)
        fins = add(*[bx((-49, 49), (d - 13 - 3.4 * i, d - 11.6 - 3.4 * i), (31, 34)) for i in range(9)])
        u.add("kasa", "black", bx((-57.5, 57.5), (1.5, d - 1.5), (0, 32.2), "|Y", 2).cut(fins))
        u.add("uç kapakları", "graphite", bx((-57.5, 57.5), (0, 1.5), (0, 32.2), "|Y", 2), bx((-57.5, 57.5), (d - 1.5, d), (0, 32.2), "|Y", 2))
        u.face(k + " ön", (0, 0, 16.1), 113, 30, "y-").face(k + " üst", (0, d / 2, 32.2), 113, d - 2, "z")
        u.port("güç", (-40, 0, 17), (0, -1, 0), "ince")
        for i in range(5 if k == "tsw" else 4):
            u.port(f"lan{i + 1}", ((-23.5 if k == "tsw" else -15.5) + 17 * i, 0, 17), (0, -1, 0), "rj45")
        if k == "rut":
            for x in (-25, 20):
                u.add("anten", "black", join(cyl(3.6, (x, d + 5, 16), 5, "Y"), cyl(5, (x, d + 12, 16), 5, "Z"), cyl(4.6, (x, d + 12, 42), 24, "Z")))
        u.done()
    steel("ağ kelepçesi", bx((776, 792), (238, 357), (SHELF, 254)).cut(bx((770, 800), (239.5, 355.5), (SHELF - 1, 252.2))).union(bx((776, 792), (222, 239), (SHELF, SHELF + 2))).union(bx((776, 792), (355.6, 361.5), (SHELF, SHELF + 2))).union(bx((776, 792), (239, 356), (SHELF + 33.3, SHELF + 34.4))))
    civata.bolt("ağ kelepçesi", ("ağ kelepçesi", "ağ rafı"), 4, [(784, 230, SHELF + 2)], (0, 0, -1), 4, 0, head="button")
    # left wheel shelf: one rail with the small devices, their faces up
    rail("ray", (986.5, 322, 173), 181, (1, 0, 0), UP)
    civata.bolt("sol ray", ("taşıma rayı", "teker rafı"), 5, [(904, 322, 174)], (0, 0, -1), 1, 10, head="button", washer=False)
    civata.bolt("sol ray", ("taşıma rayı", "teker rafı"), 5, [(1018.5, 322, 174)], (0, 0, -1), 1, 10, head="button", washer=False)
    x = 897  # 58 mm in front of the switch: its network plugs need room to turn
    for uid, name, kg, w, h, d, mat, key in (("e1242", "giriş çıkış modülü", 0.2, 27.8, 124, 84, "graphite", "e1242"), ("e1214", "röle modülü", 0.2, 27.8, 124, 84, "graphite", "e1214"), ("rly3", "emniyet rölesi", 0.2, 28, 124.6, 85.5, "yellow", "rly3"),
                                               ("ddr15", "5 V çevirici", 0.068, 17.5, 90, 54.5, "white", "ddr15"), ("dra1a", "vana rölesi", 0.06, 10, 89.6, 61, "graphite", "dra1"), ("dra1b", "pompa rölesi", 0.06, 10, 89.6, 61, "graphite", "dra1"), ("x9", "X9 klemensi", 0.12, 52.6, 69.9, 39.5, "graphite", "x9")):
        u = din(uid, name, kg, (x + w / 2, 322, 174), (1, 0, 0), UP, w, h, d, mat)
        u.face(key, (0, 0, d), w - 0.6, h - 2)
        if uid[0] == "e":
            for i in range(20):
                u.port(f"{i + 1}", (6.4, 56 - 4.9 * i, d), (0, 0, 1), "klemens")
            for i, n in enumerate(("V+", "V-", "PE")):  # A: where on the face the power plug sits
                u.port(n, (-6.3, -41 - 5 * i, d), (0, 0, 1), "klemens")
            u.port("lan1", (-6.3, -3, d), (0, 0, 1), "rj45").port("lan2", (-6.3, -23, d), (0, 0, 1), "rj45")
        elif uid == "x9":
            clamps(u, 10, d)
        elif uid == "rly3":
            for y, *two in ((10.5, "13", "14"), (1.2, "23", "24"), (-8.1, "33", "34"), (-17.4, "43", "44"), (-33, "51", "52"), (-40.7, "61", "62"), (-48.4, "I1", "I2"), (-56.1, "", "A2")):
                for n, side in zip(two, (3.4, 10.2)):
                    if n:
                        u.port(n, (side, y, d), (0, 0, 1), "klemens")
        else:
            c = 3.5
            for plus, minus, y in (("4" if w > 12 else "3", "3" if w > 12 else "4", h / 2 - (6 if w > 12 else 9)), ("1", "2", -h / 2 + 6)):
                u.port(plus, (-c if w > 12 else 0, y if w > 12 else y + 3.5, d), (0, 0, 1), "klemens").port(minus, (c if w > 12 else 0, y if w > 12 else y - 3.5, d), (0, 0, 1), "klemens")
        u.done()
        x += w + 0.8


def rear():
    # safety controller on the middle wall, face to the rear
    rail("ray", (1090, -329, 238), 118, LEFT, REAR)
    civata.bolt("ray", ("taşıma rayı", "orta duvar"), 5, [(1091, -329 + k, 238) for k in (-56.5, 56.5)], (-1, 0, 0), 1, 9, head="button", washer=False)
    for k, (uid, key, kg, d) in enumerate((("cpu", "fx3 cpu", 0.12, 113), ("moc", "fx3 moc", 0.12, 113), ("xtio1", "fx3 xtio", 0.164, 113), ("xtio2", "fx3 xtio", 0.164, 113), ("xtio3", "fx3 xtio", 0.164, 113))):
        u = Unit(uid, "güvenlik kontrolcüsü", kg, (1091, -329 - 45 + 22.5 * k, 238), LEFT, REAR)
        u.add("kasa", "yellow", bx((-11.15, 11.15), (-48.2, 48.2), (0, 92), "|Z", 0.8).union(bx((-11.15, 11.15), (-30, 30), (92, d))).cut(SLOT))
        u.add("klemensler", "black", *[bx((-10.6, 10.6), span(q, 31, 48), (92, d - 2)) for q in (1, -1)])
        u.face(key, (0, 0, d), 22, 94)
        if uid[0] == "x":
            for names, y in (("X1 X2 A1 A2", 42.5), ("I1 I2 I3 I4", 35), ("I5 I6 I7 I8", -35), ("Q1 Q2 Q3 Q4", -42.5)):
                for i, n in enumerate(names.split()):
                    u.port(n, (-8.1 + 5.4 * i, y, d), (0, 0, 1), "klemens")
        if uid == "moc":
            u.add("fiş yuvası", "steel", bx((-4.4, 4.4), (-4, 16), (d, d + 4), "|Z", 2))
            u.port("enc", (0, 6, d), (0, 0, 1), "dsubk").port("enc2", (0, -1.8, d + 27), (0, 0, 1), "çıkış")  # two cables in one hood
        if uid == "cpu":
            u.port("rs232", (0, 13, d), (0, 0, 1), "m8").port("A1", (-2.6, 42.5, d), (0, 0, 1), "klemens").port("A2", (2.6, 42.5, d), (0, 0, 1), "klemens")
        u.done()
    # 24 V supply and its fuses, on a rail below
    rail("ray", (1090, -305, 120), 90, LEFT, REAR)
    civata.bolt("ray", ("taşıma rayı", "orta duvar"), 5, [(1091, y, 120) for y in (-264.5, -302)], (-1, 0, 0), 1, 9, head="button", washer=False)
    u = din("ddr240", "48/24 V çevirici", 0.76, (1091, -281.5, 120), LEFT, REAR, 40, 125.2, 113.5, "alloy")
    u.face("ddr240", (0, 0, 113.5), 38, 122)
    for n, x, y in (("48+", -13, 54.6), ("48-", -4.4, 54.6), ("pe", 12.8, 54.6), ("24+", -14.4, -54.6), ("24+2", -7.2, -54.6), ("24-", 0, -54.6), ("24-2", 7.2, -54.6)):
        u.port(n, (x, y, 113.5), (0, 0, 1), "klemens")
    u.done()
    u = Unit("f24", "24 V sigortaları", 0.2, (1091, -326, 120), LEFT, REAR)
    u.add("", "graphite", *[bx((-23 + 5.75 * i, -17.4 + 5.75 * i), (-29, 29), (0, 50)).cut(SLOT) for i in range(8)]).face("f24", (0, 0, 50), 46, 58)
    for i in range(8):
        u.port(f"g{i + 1}", (-20.2 + 5.75 * i, 23, 50), (0, 0, 1), "klemens").port(f"ç{i + 1}", (-20.2 + 5.75 * i, -23, 50), (0, 0, 1), "klemens")
    u.done()
    # terminals for the safety side, under the fuses: their rail stands upright
    rail("ray", (1090, -348, 66.4), 48, UP, REAR)
    civata.bolt("ray", ("taşıma rayı", "orta duvar"), 5, [(1091, -348, 50), (1091, -348, 84)], (-1, 0, 0), 1, 9, head="button", washer=False)
    u = din("x8", "X8 klemensi", 0.11, (1091, -348, 66), UP, REAR, 47.2, 69.9, 39.5, "graphite").face("x8", (0, 0, 39.5), 46.8, 69)
    clamps(u, 9, 39.5, ("PE", *range(1, 9)))  # the lowest one is green and yellow, its foot joins the rail
    u.done()
    # 48 V side: fuses on the battery plate, bars on the floor
    rail("ray", (1256, -258, 151), 56, (1, 0, 0), RIGHT)
    civata.bolt("ray", ("taşıma rayı", "akü yan sacı"), 5, [(1256 + k, -259, 151) for k in (-25, 25)], (0, 1, 0), 1, 7, head="button", washer=False)
    u = Unit("f3", "10x38 sigortalar", 0.21, (1256, -259, 151), (1, 0, 0), RIGHT)
    u.add("", "white", *[bx((-26 + 17.5 * i, -9 + 17.5 * i), (-40, 40), (0, 44)).union(bx((-26 + 17.5 * i, -9 + 17.5 * i), (-22, 22), (44, 62))).cut(SLOT).cut(add(*[bx((23, 32), (-20, 20), (-1, 5)), bx((-32, -23), (-20, 20), (-1, 5))])) for i in range(3)])
    u.face("f3", (0, 0, 62), 52, 44)
    for i in range(3):
        u.port(f"g{i + 1}", (-17.5 + 17.5 * i, 31, 44), (0, 0, 1), "klemens").port(f"ç{i + 1}", (-17.5 + 17.5 * i, -31, 44), (0, 0, 1), "klemens")
    u.done()
    for uid, name, key, o, n, wall in (("f1", "ana sigorta", "f1", (1301, -258, 131), RIGHT, "akü yan sacı"), ("f2", "yürüme sigortası", "f2", (957, -188, 238), RIGHT, "şasi yan sacı")):
        u = Unit(uid, name, 0.33, o, (1, 0, 0), n)
        u.add("taban", "black", bx((-15, 15), (-60, 60), (0, 12), "|Z", 2))
        u.add("çeneler", "brass", *[join(bx((-9, 9), span(q, 29, 57), (12, 15)), *[bx(span(t, 3.2, 4.8), span(q, 30, 40), (12, 36)) for t in (1, -1)]) for q in (1, -1)])
        u.add("bıçaklar", "chrome", *[bx((-3, 3), span(q, 24, 39.5), (20, 35)) for q in (1, -1)])
        u.add("gövde", "white", bx((-10.5, 10.5), (-24, 24), (16, 66), "|Z", 2))
        u.face(key, (0, 0, 66), 18, 46)
        low, high = ("ç", "g") if uid == "f1" else ("g", "ç")
        u.add("somunlar", "chrome", *[cyl(5.5, (0, q * 50, 18.4 + (1.6 if uid == "f1" and q < 0 else 0)), 1.8, "Z") for q in (1, -1)])
        u.port(high, (0, 50, 15), (0, 0, 1), "pabuç").port(low, (0, -50, 15), (0, 0, 1), "pabuç").done()
        civata.bolt(name, (f"{name}, taban", wall), 5, [(o[0], o[1] - 12, o[2] + k) for k in (-12, 12)], (0, 1, 0), 12, 7.5, head="flat")
    # the plus bar stands 14 mm higher, so that its cables pass over the minus bar
    for uid, key, y, up in (("bara+", "bara", -284, 14), ("bara-", "bara eksi", -322, 0)):
        u = Unit(uid, "artı bara" if uid[-1] == "+" else "eksi bara", 0.18, (1274, y, 42 + up), electric=1)
        u.add("taban", "black", bx((-44, 44), (-11, 11), (-up, 18), "|Z", 2)).add("bakır", "copper", bx((-42, 42), (-8, 8), (18, 22)))
        u.add("vidalar", "chrome", *[cyl(4.5, (-35 + 14 * i, 0, 25.2), 1.5, "Z") for i in range(6)])
        u.face(key, (0, -11, 9), 50, 14, "y-")
        for i in range(6):
            u.port(str(i + 1), (-35 + 14 * i, 0, 22), (0, 0, 1), "pabuç")
        u.done()
    # battery switch: its knob is reached from outside
    kx, ky = 1438, -289
    steel("şalter braketi", join(bx((1412, 1465), (-320, -260), (276, 279), "|Z", 5), bx((1438, 1465), (-262, -186), (276, 279)), bx((1438, 1441), (-256, -186), (184, 279)), slab(-190, -186, [(1441, 230), (1441, 277), (1464, 277)])).cut(cyl(13, (kx, ky, 278), 10, "Z")))
    civata.bolt("şalter braketi", ("şalter braketi", "arka duvar"), 6, [(1441, y, z) for y in (-244, -202) for z in (196, 218)], (-1, 0, 0), 3, 10, head="button")
    u = Unit("ed125", "akü şalteri", 0.35, (kx, ky, 276), (0, 1, 0), UP)
    u.add("gövde", "black", bx((-28, 28), (-21.5, 21.5), (-52, 0), "|Z", 2)).face("ed125", (0, -21.5, -20), 40, 20, "y-")
    u.add("boyun", "black", cyl(12.3, (0, 0, 7), 7, "Z").union(cyl(16, (0, 0, 20), 9, "Z")))
    u.add("düğme", "stop", cyl(22, (0, 0, 27), 6, "Z").union(cyl(29, (0, 0, 38), 7, "Z").edges("%CIRCLE").fillet(4)))
    for q, n in ((-1, "ç"), (1, "g")):
        u.add("saplama " + n, "brass", cyl(6.5, (q * 29, 0, -38), 1.2, "X"))
        u.port(n, (q * 30.2, 0, -38), (q, 0, 0), "pabuç")
    u.add("yardımcı kontak", "white", bx((-15, 15), (-8, 8), (-71, -52), "|Y", 1.5))
    for q in (1, 2):
        w = 2 * q - 3
        u.add("yardımcı uç", "brass", bx(span(w, 15, 23), (-3.1, 3.1), (-64.4, -63.6)))
        u.port(f"yardımcı/{q}", (w * 23, 0, -64), (w, 0, 0), "çatal")
    u.done()
    # contactors for travel over the pump, for pump and charging behind the battery
    steel("kontaktör rafı", join(bx((1090, 1408), (266, 380), (K_SHELF - 2, K_SHELF), "|Z", 4), bx((1090, 1092), (270, 376), (K_SHELF - 1, 250)), *[bx((1404, 1406), (y, y + 26), (42, K_SHELF - 1)) for y in (268, 314)], *[bx((1384, 1406), (y, y + 26), (42, 44)) for y in (268, 314)]).cut(cyl(17, (1124, 307, K_SHELF), 9, "Z")))
    civata.bolt("kontaktör rafı", ("kontaktör rafı", "orta duvar"), 6, [(1092, y, 238) for y in (282, 364)], (-1, 0, 0), 2, 9, head="button")
    civata.bolt("kontaktör rafı", ("kontaktör rafı", "akü tabanı"), 6, [(1393, y + 13, 44) for y in (268, 314)], (0, 0, -1), 2, 8, head="button")
    for uid, x in (("k1", 1171), ("k2", 1327)):
        u = Unit(uid, "yürüme kontaktörü", 0.55, (x, 336.5, K_SHELF))
        u.add("taban", "black", bx((-35, 35), (-40.5, 40.5), (0, 30), "|Z", 3).cut(add(*[cyl(5.5, (0, q * 34.15, 22), 15, "Z") for q in (1, -1)])))
        u.add("gövde", "graphite", bx((-33, 33), (-28, 28), (30, 72.6), "|Z", 3)).face(uid, (0, 0, 72.6), 62, 38)
        u.add("ana uçlar", "copper", *[bx(span(q, 33, 73.1), (-10, 10), (34, 38)) for q in (1, -1)])
        u.add("M8 somunlar", "chrome", *[cyl(7.5, (q * 62, 0, 43.2), 3.5, "Z") for q in (1, -1)])
        u.add("bobin uçları", "brass", *[bx((x0 - 3.1, x0 + 3.1), (-48, -40.5), (12, 12.8)) for x0 in (-14, 14)])
        u.add("yardımcı kontak", "white", bx((-14, 14), (28, 40), (30, 48)))
        u.port("g", (-62, 0, 38), (0, 0, 1), "pabuç").port("ç", (62, 0, 38), (0, 0, 1), "pabuç")
        for n, x0 in (("+", -14), ("-", 14)):  # the second plug sits on the back of the first
            u.port("bobin/" + n, (x0, -48, 12.4), (0, -1, 0), "çatal").port("bobin2/" + n, (x0, -48, 17.6), (0, -1, 0), "çatal")
        u.port("yardımcı", (-14, 34, 40), (-1, 0, 0), "ince").done()
        civata.bolt("yürüme kontaktörü", ("yürüme kontaktörü, taban", "kontaktör rafı"), 5, [(x, 336.5 + q * 34.15, K_SHELF + 7) for q in (1, -1)], (0, 0, -1), 9, 0)
    put("kontaktör köprüsü", "copper", "Base", bx((1226, 1272), (327, 346), (K_SHELF + 38, K_SHELF + 41)).cut(add(*[cyl(8, (x, 336.5, K_SHELF + 40), 9, "Z") for x in (1233, 1265)])), u="k1", e=1)
    steel("arka kontaktör rafı", join(bx((1438, 1484), (206, 316), (186, 188), "|Z", 4), bx((1438, 1440), (206, 256), (187, 226))))
    civata.bolt("arka kontaktör rafı", ("arka kontaktör rafı", "arka duvar"), 5, [(1440, y, 207) for y in (218, 244)], (-1, 0, 0), 2, 10, head="button")
    for uid, name, y, key in (("k3", "pompa kontaktörü", 289, "k3"), ("k4", "şarj kontaktörü", 234, "k4")):
        u = Unit(uid, name, 0.19, (1464, y, 188), LEFT, UP)
        u.add("gövde", "black", join(bx((-19, 19), (-20.5, 20.5), (0, 45), "|Z", 5), bx((-27, 27), (-7, 7), (0, 4))))
        u.add("ara duvar", "black", bx((-1.2, 1.2), (-20, 20), (45, 58)))
        u.add("uçlar", "brass", *[cyl(5, (q * 10, 0, 47), 2, "Z") for q in (1, -1)])
        u.face(key, (0, -20.5, 22), 34, 22, "y-")
        u.port("g", (-10, 0, 49), (0, 0, 1), "pabuç").port("ç", (10, 0, 49), (0, 0, 1), "pabuç")
        if uid == "k3":
            u.port("bobin", (0, 14.5, 45), (0, 0, 1), "çıkış").done()
        else:  # its two wires go different ways
            u.port("bobin/+", (-5, 14.5, 45), (0, 0, 1), "çıkış").port("bobin/-", (5, 14.5, 45), (0, 0, 1), "çıkış").done()
        civata.bolt(name, (f"{name}, gövde", "arka kontaktör rafı"), 4, [(1464, y + q * 23.1, 192) for q in (1, -1)], (0, 0, -1), 6, 0)
    # hydraulic unit
    u = Unit("pompa", "hidrolik ünite", 9, (1094, 264, 46), electric=1)
    u.add("yağ deposu", "white", bx((0, 119), (3, 83), (0, 146), None, 0).edges("|X").fillet(12).edges("<X").fillet(6))
    u.add("depo kapağı", "black", cyl(13, (30, 43, 150), 5, "Z").union(cyl(17, (30, 43, 162), 9, "Z")))
    u.add("blok", "alloy", bx((120, 155), (0, 86), (0, 86)).cut(add(cyl(6.8, (137, 0, 35), 13), cyl(6.8, (137, 0, 62), 13))))
    u.add("iniş vanası", "black", bx((122, 153), (28, 59), (92, 124), "|Z", 3)).add("vana gövdesi", "chrome", cyl(8, (137.5, 43.5, 107), 21, "Z")).add("vana fişi", "graphite", bx((153, 172), (33, 54), (98, 120)))
    u.add("motor", "black", cyl(41, (225, 43, 44), 69, "X"))
    u.add("motor bandı", "steel", tube(42, 41, (225, 43, 44), 12, "X"))
    u.add("motor rölesi", "black", cyl(22, (235, 43, 110), 22, "Z").union(bx((222, 248), (32, 54), (84, 90))))
    u.add("motor uçları", "brass", *[cyl(4, (302, 43, z), 9, "X") for z in (30, 58)])
    u.add("röle uçları", "brass", *[cyl(4, (235 + k, 43, 136), 6, "Z") for k in (-9, 9)])
    u.add("röle köprüsü", "copper", bx((244, 262), (39, 47), (138, 141)).union(bx((260, 263), (39, 47), (92, 141))).union(bx((260, 309), (39, 47), (90, 93))).union(bx((306, 309), (39, 47), (54, 93))))
    u.face("pompa", (60, 3, 78), 62, 34, "y-")
    u.port("+", (226, 43, 132.5), (0, 0, 1), "pabuç").port("-", (295, 43, 30), (1, 0, 0), "pabuç").port("vana", (172, 43.5, 109), (1, 0, 0), "çıkış").port("vana2", (172, 43.5, 102), (1, 0, 0), "çıkış").port("röle bobini", (231, 65, 104), (0, 1, 0), "çatal").port("röle bobini 2", (239, 65, 104), (0, 1, 0), "çatal").done()
    steel("pompa ayağı", join(bx((1216, 1248), (350, 356), (42, 122)), bx((1216, 1248), (350, 376), (42, 48))))
    civata.bolt("pompa ayağı", ("pompa ayağı", "hidrolik ünite, blok"), 8, [(1231, 356, z) for z in (63, 114)], (0, -1, 0), 6, 12)
    civata.bolt("pompa ayağı", ("pompa ayağı", "akü tabanı"), 6, [(1232, 366, 48)], (0, 0, -1), 6, 8, head="button")
    u = Unit("basınç", "basınç sensörü", 0.08, (1231, 237, 108), electric=1)
    u.add("dirsek", "steel", join(cyl(10, (0, 14, 0), 12.8), bx((-10, 13), (-11, 9), (-10, 10), "|Z", 3)))
    u.add("altı köşe", "steel", cq.Workplane("YZ").polygon(6, 27).extrude(11).translate((13, 0, 0))).add("gövde", "chrome", cyl(12.5, (45, 0, 0), 21, "X")).add("fiş yuvası", "brass", cyl(6, (72, 0, 0), 6, "X"))
    u.port("fiş", (78, 0, 0), (1, 0, 0), "m12").done()
    u = Unit("fren direnci", "fren direnci", 0.2, (1332, 362, 42), electric=1)
    u.add("", "brass", bx((-50, 50), (-14, 14), (2, 20)).union(bx((-70, 70), (-20, 12), (0, 2))).cut(add(*[bx((x - 1, x + 1), (-20, 20), (15, 21)) for x in range(-45, 50, 6)]))).face("fren direnci", (0, -14, 9), 60, 12, "y-")
    u.port("uç1", (50, -5, 9), (1, 0, 0), "çıkış").port("uç2", (50, 5, 9), (1, 0, 0), "çıkış").done()
    civata.bolt("fren direnci", ("fren direnci", "akü tabanı"), 5, [(1332 + k, 358, 44) for k in (-62.5, 62.5)], (0, 0, -1), 2, 7, head="button")
    # gyro, charge contacts, cameras
    u = Unit("jiro", "dönüş ölçer", 0.071, (1462, -40, 42), LEFT, UP)
    u.add("", "alloy", bx((-25, 25), (-21, 21), (0, 25), "|Z", 4).edges(">Z").fillet(2)).add("fiş yuvası", "brass", cyl(6, (31, 0, 12.5), 6, "X")).face("jiro", (0, 0, 25), 40, 32)
    u.port("fiş", (37, 0, 12.5), (1, 0, 0), "m12").done()
    civata.bolt("dönüş ölçer", ("dönüş ölçer", "akü tabanı"), 3, [(1462 + a, -40 + b, 67) for a in (-17, 17) for b in (-21, 21)], (0, 0, -1), 25, 6)
    steel("şarj braketi", join(bx((1452, 1456), (166, 264), (42, 106)), bx((1452, 1480), (150, 280), (42, 46))).cut(bx((1440, 1460), (185, 245), (59.5, 98))))
    civata.bolt("şarj braketi", ("şarj braketi", "akü tabanı"), 5, [(1468, y, 46) for y in (158, 272)], (0, 0, -1), 4, 8, head="button")
    u = Unit("robopad", "şarj kontakları", 0.3, (1456, 215, 78), LEFT, REAR)
    u.add("gövde", "white", bx((-45, 45), (-28, 28), (0, 32), "|Z", 4).cut(add(*[bx((x - 7, x + 7), (-22, 22), (25, 40)) for x in (-16, 16)])))
    u.add("bakırlar", "copper", *[bx((x - 6.5, x + 6.5), (-21, 21), (30, 42), "|X", 5) for x in (-16, 16)])
    u.add("arka plaka", "black", bx((-28, 28), (-17, 17), (-1.5, 0))).add("saplamalar", "brass", *[cyl(3, (x, 0, -7), 6.5, "Z") for x in (-16, 16)])
    u.port("+", (16, 0, -1.5), (0, 0, -1), "dirsek").port("-", (-16, 0, -1.5), (0, 0, -1), "dirsek").port("hal", (0, 12, -1.5), (0, 0, -1), "çıkış").done()
    civata.bolt("şarj kontakları", ("şarj braketi", "şarj kontakları, gövde"), 4, [(1452, 215 + a, 78 + b) for a in (-39, 39) for b in (-22, 22)], (1, 0, 0), 4, 8, head="button")
    for uid, name, o, x, n, g in (("arka kamera", "arka kamera", (1462.5, 0, 246.5), LEFT, REAR, "Base"), ("palet kamerası", "palet kamerası", (631, 0, 110), (0, -1, 0), (-1, 0, 0), "Lift")):
        u = Unit(uid, name, 0.133, o, x, n, g)
        u.add("gövde", "alloy", bx((-62, 62), (-14.5, 14.5), (0, 25.5), "|X", 6))
        u.add("ön cam", "black", bx((-59, 59), (-11.5, 11.5), (25.5, 27), "|Z", 6))
        for a, b in ((-46, 5), (0, 7), (24, 4), (46, 5)):
            u.add("mercek", "lens", cyl(b, (a, 0, 27.1), 0.5, "Z"))
        u.port("usb", (62, 0, 9), (1, 0, 0), "usbc" if g == "Lift" else "usbd").done()
    steel("kamera braketi", join(bx((1438, 1441), (-25, 25), (190, 232)), bx((1438, 1489), (-25, 25), (229, 232), "|Z", 4)))
    civata.bolt("kamera braketi", ("kamera braketi", "arka duvar"), 5, [(1441, y, 210) for y in (-15, 15)], (-1, 0, 0), 3, 9, head="button")
    civata.bolt("arka kamera", ("kamera braketi", "arka kamera, gövde"), 6, [(1475.5, 0, 229)], UP, 3, 4.5, head="button", washer=False)
    u = Unit("kapak fişi", "üst kapak fişi", 0.12, (1438, 95, 208), LEFT, REAR)
    u.add("yuva", "graphite", bx((-28, 28), (-15, 15), (0, 16), "|Z", 3)).port("alt1", (-28, -7, 8), (-1, 0, 0), "çıkış").port("alt2", (28, -7, 8), (1, 0, 0), "çıkış").port("alt2/11", (28, 4, 8), (1, 0, 0), "çıkış").done()
    u = Unit("kapak fişi", "üst kapak fişi", 0.1, (1454.2, 95, 208), LEFT, REAR, "Skin")
    u.add("fiş", "black", bx((-26, 26), (-14, 14), (0, 22), "|Z", 4).cut(add(*[cyl(4.3, (q * 24, 0, 0), 5, "Z") for q in (1, -1)]))).port("üst1", (-26, 6, 11), (-1, 0, 0), "çıkış").port("üst2", (-26, -6, 11), (-1, 0, 0), "çıkış").port("üst3", (26, 8.5, 11), (1, 0, 0), "çıkış").port("üst4", (26, 0, 11), (1, 0, 0), "çıkış").port("üst5", (26, -8.5, 11), (1, 0, 0), "çıkış").done()
    civata.bolt("kapak fişi", ("üst kapak fişi, yuva", "arka duvar"), 4, [(1454, y, 208) for y in (71, 119)], (-1, 0, 0), 16, 8, washer=False)


def cover():
    """What sits in the top cover: stop buttons, buzzer, reset, light line."""
    from model import skin, UP as TILT
    for q, uid in ((1, "stop sol"), (-1, "stop sağ")):
        sq = bx((1387, 1453), span(q, 300, 450), (211, 277), "|Y", 12)
        put("acil stop plakası", "yellow", "Skin", skin(sq, 2, 2, **TILT).cut(cyl(11.2, (1420, q * 395, 244), 30)), 0.05, u=uid, e=1)
        u = Unit(uid, "acil stop düğmesi", 0.13, (1420, q * 393.7, 244), (-q, 0, 0), (0, q, 0), "Skin")
        u.add("halka", "chrome", cyl(14.5, (0, 0, 5), 3, "Z")).add("düğme", "stop", cyl(12, (0, 0, 12), 5, "Z").union(cyl(20, (0, 0, 20), 5, "Z").edges("%CIRCLE").fillet(3)))
        u.add("boyun", "steel", cyl(11, (0, 0, -6), 8, "Z")).add("somun", "steel", tube(14.5, 11, (0, 0, -9), 3, "Z"))
        u.add("kontaklar", "black", bx((-15, 15), (-20, 20), (-30, -14), "|Z", 2), *[bx((-14.5 + 15 * k, -0.5 + 15 * k), (-19, 19), (-56, -30)) for k in (0, 1)])
        u.port("uç", (0, -10, -56), (0, 0, -1), "klemens").done()
    for uid, name, y, red in (("buzzer", "sesli uyarı", 90, True), ("reset", "yeniden başlatma düğmesi", -90, False)):
        x0 = s.X1 - math.tan(math.radians(4)) * (247 - s.RED) + 1.2
        u = Unit(uid, name, 0.05, (x0, y, 247), LEFT, REAR, "Skin")
        u.add("baş", "stop" if red else "blue", cyl(15 if red else 9.5, (0, 0, 5), 3.5, "Z").edges(">Z").fillet(1.5)).add("halka", "black" if red else "chrome", tube(15.5, 9.6, (0, 0, 2.6), 1.6, "Z") if not red else cyl(15.5, (0, 0, 1), 1, "Z"))
        u.add("gövde", "black", cyl(10.8, (0, 0, -21), 20.5, "Z")).port("uç", (0, 0, -41.5), (0, 0, -1), "klemens").done()
    # the shafts of the buttons go through the cover and the rear panel
    holes = add(*[cyl(11.2, (1420, q * 395, 244), 30) for q in (1, -1)], *[cyl(11.2, (s.X1, y, 247), 40, "X") for y in (90, -90)],
                *[cyl(15.2, (1420, q * 384.7, 244), 3.2) for q in (1, -1)], *[cyl(15.7, (x0 + 1.2, y, 247), 1.2, "X") for y in (90, -90)])  # flat seats for the nuts and the rings
    from cizim import parts
    for p in parts:
        if p["n"] in ("üst kapak", "arka panel"):
            before = p["s"].Volume()
            x = cq.Workplane(obj=p["s"]).cut(holes)
            p["s"] = x.val() if x.size() == 1 else cq.Compound.makeCompound(x.vals())
            p["kg"] *= p["s"].Volume() / before


def lift():
    for q in (1, -1):
        c = q * s.MID
        uid = "uç sol" if q > 0 else "uç sağ"
        u = Unit(uid, "çatal ucu sensörü", 0.0005, (s.TIP + 5, c, 47), (0, -1, 0), (-1, 0, 0), "Lift")
        u.add("", "board", bx((-9, 9), (-6.5, 6.5), (0, 1.4))).add("göz", "black", bx((-3.2, 3.2), (-1.5, 1.5), (1.4, 3))).done()
        put("çatal ucu camı", "glass", "Lift", bx((s.TIP + 0.2, s.TIP + 1.7), span(1, c - 9.9, c + 9.9), (40.2, 53.8)), 0.002, u=uid, e=1)
        u = Unit(uid, "çatal ucu düğümü", 0.0065, (s.TIP + 33, c, 47), (0, 1, 0), UP, "Lift")
        u.add("", "bluepcb", bx((-26.1, 26.1), (-11.4, 11.4), (0, 1.6))).face("uç kart", (0, 0, 1.6), 50, 21)
        u.add("klemens", "green", bx((-24, -14), (-9, 9), (1.6, 10))).add("parçalar", "black", bx((-6, 2), (-4, 4), (1.6, 3.2)), bx((8, 13), (-3, 3), (1.6, 3)))
        u.port("hat", (-14, 0, 6), (1, 0, 0), "klemens" if False else "ince").done()
        put("çatal ucu kapağı", "graphite", "Lift", bx((s.TIP + 14, s.TIP + 47), span(1, c - 33, c + 33), (36.2, 38.2)), u=uid)
    b = bx((-26, 26), (-23, 23), (0, 33), "|Z", 4)
    u = Unit("çizgi", "kaldırma yüksekliği sensörü", 0.045, (704.5, 150, 138), (0, -1, 0), (-1, 0, 0))
    u.add("gövde", "black", b).add("yay evi", "graphite", cyl(17, (0, 0, 34), 1.3, "Z")).face("çizgi", (0, 0, 35.4), 28, 12).port("uç", (-26, -8, 16), (-1, 0, 0) if False else (0, 0, 0), "yok")
    u.port("uç", (5, -23, 10), (0, -1, 0), "ince").add("tel çıkışı", "steel", cyl(3, (17, 25, 16), 2.4)).done()
    civata.bolt("yükseklik sensörü", ("ön duvar", "kaldırma yüksekliği sensörü, gövde"), 3, [(717, 150 + a, 138 + b_) for a, b_ in ((21, 18), (-21, 18), (-21, -18))], (-1, 0, 0), 12.6, 8, washer=False)


def drive():
    """HW210 after the maker's drawing. The steering turns everything in the group Steer about (900, 0)."""
    x, R = s.DRIVE["x"], s.DRIVE["r"]
    teeth = []
    n = 84
    for i in range(n):
        for f, r in ((-0.3, 117.5), (-0.16, 120.5), (0.16, 120.5), (0.3, 117.5)):
            a = 2 * math.pi * (i + f) / n
            teeth.append((r * math.cos(a), r * math.sin(a)))
    ring = cq.Workplane("XY").polyline(teeth).close().extrude(28).translate((x, 0, 247))
    ring = ring.intersect(cyl(114, (x, 0, 276), 1, "Z").union(cyl(130, (x, 0, 261), 14, "Z"))).cut(cyl(60, (x, 0, 260), 40, "Z"))
    put("yön dişlisi", "graphite", "Arm", ring, 5, u="tahrik", e=0)
    u = Unit("tahrik", "tahrik", 30, (x, 0, 0), group="Steer", electric=0)
    u.add("tekeri", "orange", tube(R, 88, (0, 0, R), 37.5, "Y").edges("%CIRCLE").fillet(4))
    u.add("jantı", "graphite", tube(88, 30, (0, 0, R), 30, "Y")).add("göbeği", "steel", cyl(29.5, (0, 0, R), 39, "Y"))
    case = join(cyl(62, (0, -51, R), 11), cyl(40, (0, -51, 192), 11), slab(-62, -40, [(-62, R), (62, R), (40, 196), (-40, 196)]), bx((-40, 40), (-62, -40), (190, 232)))
    u.add("dişli kutusu", "black", case)
    u.add("kapak vidaları", "chrome", *[cyl(2.6, (54 * math.cos(a), -62.8, R + 54 * math.sin(a)), 1) for a in (math.radians(k) for k in (200, 230, 260, 290, 320, 350, 170, 10))])
    plate = join(cyl(112, (0, 0, 239), 7, "Z"), *[bx((70, 166), (-28, 28), (232, 246), "|Z", 12).rotate((0, 0, 0), (0, 0, 1), -42)])
    u.add("döner tabla", "black", plate.cut(cyl(56, (0, 0, 239), 20, "Z")))
    u.add("yürüme motoru", "black", bx((-40, 40), (39, 118), (R - 40, R + 40), "|Y", 7)).add("motor kapağı", "graphite", bx((-39, 39), (118, 129), (R - 39, R + 39), "|Y", 12))
    u.add("motor fişleri", "graphite", bx((-26, -4), (88, 112), (R + 40, R + 56)), bx((6, 26), (88, 110), (R + 40, R + 54)))
    u.add("freni", "black", cyl(38, (0, -83, R), 21)).add("fren kapağı", "steel", tube(34, 12, (0, -105, R), 1.4, "Y"))
    a = math.radians(-42)
    m = Unit("tahrik", "yön motoru", 2.5, (x + 137 * math.cos(a), 137 * math.sin(a), 0), (math.cos(a), math.sin(a), 0), UP, "Steer", 0)
    m.add("dişli kutusu", "black", bx((-28, 28), (-28, 28), (168, 232), "|Z", 6)).add("", "black", bx((-28, 28), (-28, 28), (84, 168), "|Z", 6)).add("arka kapak", "graphite", bx((-27, 27), (-27, 27), (62, 84), "|Z", 8))
    m.add("pinyon", "steel", cyl(16.4, (0, 0, 261), 13, "Z").cut(add(*[cyl(1.6, (17 * math.cos(b), 17 * math.sin(b), 261), 14, "Z") for b in (2 * math.pi * i / 16 for i in range(16))])))
    m.port("yön güç", (-28, -10, 76), (-1, 0, 0), "çıkış").port("yön kodlayıcı", (-28, 10, 76), (-1, 0, 0), "çıkış").done()
    u.face("tahrik", (0, 129, R), 60, 30, "y+")
    u.port("motor", (-15, 100, R + 56), UP, "çıkış").port("kodlayıcı", (16, 99, R + 54), UP, "çıkış").port("fren", (30, -90, R + 24), (0.6, 0, 0.8), "çıkış").done()
    # steering angle on the fixed gear, travel speed on the tyre
    a = math.radians(135)
    u = Unit("ahm36", "yön açısı kodlayıcısı", 0.12, (x + 131.5 * math.cos(a), 131.5 * math.sin(a), 0), (math.cos(a), math.sin(a), 0), UP, "Steer")
    u.add("gövde", "chrome", cyl(18, (0, 0, 212), 18, "Z").union(cyl(14, (0, 0, 192), 3, "Z"))).add("fiş yuvası", "brass", cyl(6, (-22, 0, 202), 6, "X"))
    u.add("dişli", "steel", cyl(10.6, (0, 0, 255), 7, "Z").cut(add(*[cyl(1.4, (11.2 * math.cos(b), 11.2 * math.sin(b), 255), 9, "Z") for b in (2 * math.pi * i / 12 for i in range(12))]))).add("mili", "steel", cyl(4, (0, 0, 239), 9.2, "Z"))
    u.add("braketi", "gunmetal", bx((-34, 18), (-15, 15), (230, 232)).cut(cyl(9, (0, 0, 231), 4, "Z")))
    u.port("fiş", (-28, 0, 202), (-1, 0, 0), "m12").done()
    u = Unit("dbv50", "hız ölçüm tekeri", 0.3, (x + 136.7, 0, R), group="Steer")  # the spring presses it 0.1 mm into the tyre
    u.add("teker", "graphite", tube(31.8, 26, (0, 0, 0), 3.1, "Y")).add("göbek", "alloy", cyl(26, (0, 0, 0), 2.5, "Y"))
    u.add("gövde", "chrome", cyl(25, (0, 14, 0), 9, "Y").union(cyl(18.5, (0, 32, 0), 9, "Y")))
    u.add("yaylı kol", "alloy", slab(-10, -5, [(-12, 0), (12, 0), (11, 63), (-11, 63)]).union(cyl(15, (0, -7.5, 63), 2.5)).union(cyl(4, (0, -3.5, 0), 2)))
    u.add("tutucu", "gunmetal", join(bx((-11, 11), (-5, 0), (48, 127)), bx((-40, 11), (-5, 30), (124.5, 127))).cut(cyl(3, (0, 0, 63), 20)))
    u.add("mil vidası", "chrome", cyl(3, (0, -3, 63), 8)).port("kablo", (0, 41, 0), (0, 1, 0), "çıkış").done()


def build():
    scanners()
    battery()
    hold_label()
    front()
    rear()
    cover()
    lift()
    drive()
