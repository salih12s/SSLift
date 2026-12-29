"""Printed faces of the devices: type plates, sockets, terminals, lamps. Drawn from the data sheets, only type codes, no maker logos.
etiket.py           writes etiket.webp and is/etiket.json with the place of every picture"""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PX = 6  # per mm
INK, WHITE, GREY, DARK, YEL, BLK = (22, 24, 27), (236, 237, 235), (120, 124, 128), (34, 37, 41), (240, 190, 20), (12, 13, 15)
GREEN, AMBER, RED, BLUE, METAL = (60, 230, 100), (250, 170, 30), (205, 45, 35), (35, 95, 200), (176, 182, 187)
made = {}


class Plate:
    """Small drawing board in mm, origin top left, drawn double size and shrunk."""

    def __init__(self, key, w, h, ground):
        from PIL import Image, ImageDraw
        self.k, self.w, self.h = PX * 2, w, h
        self.im = Image.new("RGB", (round(w * self.k), round(h * self.k)), ground)
        self.d = ImageDraw.Draw(self.im)
        made[key] = self

    def box(self, x, y, w, h, fill=None, line=None, r=0.0, thick=0.25):
        k = self.k
        self.d.rounded_rectangle([x * k, y * k, (x + w) * k, (y + h) * k], r * k, fill=fill, outline=line, width=max(1, round(thick * k)))
        return self

    def text(self, x, y, words, high, fill=INK, at="mm", turn=0):
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(str(HERE / "font/Manrope-Bold.ttf"), max(4, round(high * 1.35 * self.k)))
        if turn:
            l, t, r, b = f.getbbox(words)
            im = Image.new("L", (r + 4, b + 4), 0)
            ImageDraw.Draw(im).text((2, 2), words, font=f, fill=255)
            im = im.rotate(turn, expand=True)
            self.im.paste(fill, (round(x * self.k - im.width / 2), round(y * self.k - im.height / 2)), im)
        else:
            self.d.text((x * self.k, y * self.k), words, font=f, fill=fill, anchor=at)
        return self

    def dot(self, x, y, r, fill, line=None):
        k = self.k
        self.d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill, outline=line, width=round(0.3 * k))
        return self

    def code(self, x, y, side, seed):
        r, n = random.Random(seed), 16
        self.box(x - 0.6, y - 0.6, side + 1.2, side + 1.2, WHITE)
        for i in range(n):
            for j in range(n):
                if i == 0 or j == n - 1 or r.random() < 0.5:
                    self.box(x + i * side / n, y + j * side / n, side / n, side / n, INK)
        return self

    def terminals(self, x, y, n, step, down=False, screw=True, body=BLK):
        """Row of terminals: wire opening and screw."""
        for i in range(n):
            a, b = (x, y + i * step) if down else (x + i * step, y)
            self.box(a - step * 0.45, b - step * 0.45, step * 0.9, step * 0.9, body, (70, 74, 78), 0.3, 0.15)
            (self.dot(a, b, step * 0.3, METAL, GREY), self.box(a - step * 0.24, b - step * 0.05, step * 0.48, step * 0.1, INK)) if screw else self.box(a - step * 0.22, b - step * 0.28, step * 0.44, step * 0.56, (60, 64, 68), GREY, 0.2, 0.12)
        return self

    def lan(self, x, y, up=True):
        self.box(x - 7.6, y - 6.2, 15.2, 12.4, METAL, GREY, 0.5).box(x - 5.9, y - 4.4, 11.8, 8.4, BLK)
        s = -1 if up else 1
        self.box(x - 3, y + s * 4.2 - 1, 6, 2.2, BLK).box(x - 6.2, y - s * 5.6 - 0.6, 3, 1.4, GREEN).box(x + 3.2, y - s * 5.6 - 0.6, 3, 1.4, AMBER)
        for i in range(8):
            self.box(x - 3.9 + i * 1.02, y - s * 3.4 - 0.9, 0.45, 1.8, (214, 170, 70))
        return self

    def usb(self, x, y):
        return self.box(x - 7, y - 3.2, 14, 6.4, METAL, GREY, 0.4).box(x - 6, y - 2.2, 12, 4.4, BLK).box(x - 5.4, y - 1.9, 10.8, 1.8, BLUE)

    def round(self, x, y, r, n, body=METAL):
        self.dot(x, y, r, body, GREY).dot(x, y, r * 0.72, BLK)
        for i in range(n):
            a = 2 * math.pi * i / n + 0.6
            self.dot(x + r * 0.42 * math.cos(a), y + r * 0.42 * math.sin(a), r * 0.1, (214, 170, 70))
        return self


def rating(p, x, y, w, h, title, rows, seed=1, code=True):
    p.box(x, y, w, h, WHITE, GREY, 0.8)
    a = min(h * 0.19, 6.0, (w - 4) / len(title) * 1.12)
    p.text(x + 2, y + a * 1.5, title, a, at="ls")
    for k, row in enumerate(rows):
        p.text(x + 2, y + a * 1.5 + (k + 1) * a * 1.25, row, a * 0.68, (60, 62, 65), "ls")
    if code:
        s = min(h * 0.4, w * 0.22)
        p.code(x + w - s - 2, y + h - s - 2, s, seed)


def draw():
    P = Plate
    p = P("j4012 ön", 126, 36, DARK)
    p.box(4, 4, 16, 9, (40, 150, 70), None, 0.6).text(12, 8.5, "CAN0", 3, WHITE).box(24, 4, 16, 9, (225, 170, 30), None, 0.6).text(32, 8.5, "19-54 V", 2.8)
    for i, t in enumerate(("CAN1", "CAN1", "CAN1", "UART", "I2C", "I2C")):
        p.box(44 + 7.4 * i, 4, 6.4, 5, WHITE, GREY, 0.2).text(47.2 + 7.4 * i, 11.2, t, 1.6, WHITE)
    p.box(4, 20, 5, 5, METAL, None, 1).text(6.5, 28, "REC", 1.8, WHITE)
    for x, t in ((16, "DEBUG"), (29, "USB-C")):
        p.box(x - 4.6, 21, 9.2, 3.4, METAL, GREY, 1.6).box(x - 3.6, 21.9, 7.2, 1.6, BLK, None, 0.8).text(x, 28, t, 1.8, WHITE)
    for x in (45, 62):
        p.usb(x, 18.5).usb(x, 26.5)
    p.lan(86, 23).lan(106, 23).text(86, 32.5, "LAN 1", 2.2, WHITE).text(106, 32.5, "LAN 2", 2.2, WHITE).text(110, 6, "J4012", 4, WHITE).text(110, 12, "Orin NX 16 GB", 1.9, WHITE)
    for key, w, h, name, rows, long in (("fd144 üst", 198, 95, "FD144S-CB-000", ["AC SERVO  CANopen", "24-70 V DC   30 A", "1 kW"], True), ("fd124 üst", 139, 72, "FD124S-CB-000", ["AC SERVO  CANopen", "24-70 V DC   12 A", "200 W"], False)):
        p = P(key, w, h, (30, 32, 35))  # seen with the bus sockets to the left
        p.box(3, 3, w - 6, h - 6, None, (70, 74, 79), 1, 0.3)
        p.text(12, h - 12 - (3.2 * 6.4 if long else 3.2 * 5.4), name, 7 if long else 5.6, WHITE, "ls")  # the connectors lie along the upper edge
        for k, r in enumerate(rows):
            p.text(12, h - 23 + 6.4 * k if long else h - 21 + 5.4 * k, r, 3.6 if long else 3, (190, 194, 198), "ls")
        t = w * 0.34
        for i in range(7):
            p.box(w * 0.55 + i * t / 6 * 0.98, h * 0.6, t / 6 * 0.94, h * 0.3, (44, 47, 51), (110, 114, 118), 0, 0.12)
        q = [("X2", 0.14), ("X3", 0.3), ("X4", 0.46)] + [(n, 0.59 + 0.056 * i) for i, n in enumerate(("PE", "W", "V", "U", "RB-", "DC-", "DC+"))]
        for n, f in q:
            p.text(w * f, 5, n, 2.6 if long else 2.2, WHITE)
        p.text(6, h * 0.5, "X1A  X1B", 2.6, WHITE, turn=90)
    for key, w, h in (("fd144 yan", 198, 35), ("fd124 yan", 139, 23.5)):
        p = P(key, w, h, (38, 41, 45))
        c = h / 2
        p.lan(w * 0.14, c).box(w * 0.22, c - 8, w * 0.15, 16, (40, 140, 75), GREY, 0.4)
        for i in range(6):
            for s in (-1, 1):
                p.box(w * 0.232 + i * w * 0.0235, c + s * 4 - 1.8, w * 0.014, 3.6, BLK)
        p.box(w * 0.46 - 15 * w / 198, c - 6, 30 * w / 198, 12, METAL, GREY, 2).box(w * 0.46 - 11 * w / 198, c - 4, 22 * w / 198, 8, BLK, None, 2)
        p.terminals(w * 0.59, c, 7, w * 0.056)
        p.im = p.im.transpose(0)  # seen from the side the bus end lies on the right
    p = P("fd bus", 46, 22, (38, 41, 45))
    p.lan(9, 11).lan(26, 11).box(36, 6, 9, 9, RED, None, 0.4)
    for i in range(4):
        p.box(37 + 2 * i, 8, 1.4, 5, WHITE)
    for key, name, rows in (("tsw ön", "TSW100", "12345"), ("rut ön", "RUTX10", "1234")):
        p = P(key, 113, 30, (28, 30, 33))
        for x in (5, 108):
            for y in (5, 25):
                p.dot(x, y, 2.4, (90, 94, 98), GREY)
        p.box(12, 10, 9, 9, BLK, GREY, 0.4)
        for a in (14.3, 18.7):
            for b in (12.4, 16.7):
                p.dot(a, b, 1.1, (214, 170, 70))
        p.text(16.5, 23, "PWR", 2, WHITE)
        for i, t in enumerate(rows):
            x = 33 + 17 * i if name[0] == "T" else 41 + 17 * i
            p.lan(x, 14).text(x, 23.5, t if name[0] == "T" else ("LAN1", "LAN2", "LAN3", "WAN")[i], 2, WHITE)
    for key, name, sub, d in (("tsw üst", "TSW100", "5 PORT GIGABIT", 101), ("rut üst", "RUTX10", "Wi-Fi  4 PORT GIGABIT", 95)):
        p = P(key, 113, d - 2, (26, 28, 31))
        for i in range(9):
            p.box(6, 8 + 3.4 * i, 101, 1.1, BLK)
        p.text(9, d - 32, name, 10, WHITE, "ls").text(9, d - 23, sub, 3.4, (170, 174, 178), "ls")
    for key, title, n in (("cpu", "CPU1", 2), ("moc", "MOC1", 0), ("xtio", "XTIO", 8)):  # yellow boxes with black terminals above and below
        p = P("fx3 " + key, 22.1, 94, YEL)
        p.box(0, 0, 22.1, 17, BLK).box(0, 77, 22.1, 17, BLK)
        for y in ((4.5, 12, 82, 89.5) if key == "xtio" else (4.5, 89.5) if key == "cpu" else ()):
            p.terminals(2.9, y, 4, 5.4, screw=False)
        p.text(11, 22, "FX3", 3.4).text(11, 60, "FLEXI soft", 2.6).text(11, 65, title, 3.4)
        if key == "cpu":
            p.dot(11, 34, 5, BLK).box(4, 43, 3, 2, GREEN).text(12, 44, "MS", 2).box(4, 47, 3, 2, GREEN).text(12, 48, "CV", 2).box(3, 69, 16, 5, WHITE, GREY).text(11, 71.5, "EFI", 2.4)
        elif key == "moc":
            p.box(5, 30, 12, 22, METAL, GREY, 1.5).box(7.5, 33, 7, 16, BLK, None, 1).text(11, 26.8, "ENC 1/2", 2).box(4, 70, 3, 2, GREEN).text(12, 71, "MS", 2)
        else:
            for i in range(4):
                p.box(2.6 + 4.6 * i, 28, 3, 2, (GREEN, GREEN, GREY, GREEN)[i]).text(4.1 + 4.6 * i, 32, f"I{i + 1}", 1.8)
                p.box(2.6 + 4.6 * i, 37, 3, 2, (GREEN, GREY, GREEN, GREEN)[i]).text(4.1 + 4.6 * i, 41, f"I{i + 5}", 1.8)
                p.box(2.6 + 4.6 * i, 46, 3, 2, (GREEN, GREEN, GREY, GREEN)[i]).text(4.1 + 4.6 * i, 50, f"Q{i + 1}", 1.8)
    p = P("rly3", 27.4, 122, YEL)
    p.text(13.7, 14, "RLY3", 4.6).text(13.7, 20, "OSSD4", 3)
    for i, t in enumerate(("PWR", "IN", "OUT")):
        p.box(4, 26 + 5 * i, 3, 2, GREEN).text(11.5, 27 + 5 * i, t, 2)
    p.box(13.6, 46, 13.2, 75, BLK)
    for y in (50.5, 59.8, 69.1, 78.4, 94, 101.7, 109.4, 117.1):
        p.dot(17.1, y, 1.7, METAL, GREY).dot(23.9, y, 1.7, METAL, GREY)
    for key, name, a, b in (("e1242", "E1242", "AI DI DIO", 16), ("e1214", "E1214", "DI RELAY", 18)):
        p = P(key, 27, 122, (62, 66, 70))
        p.box(0, 0, 14, 20, (190, 194, 197)).text(7, 7, name, 3.6).text(7, 14, a, 1.9)
        for i in range(8):
            p.box(3, 24 + 3.2 * i, 2.4, 1.6, GREEN if i in (0, 1, 3, 4) else GREY).text(9, 24.8 + 3.2 * i, ("PWR", "RDY", "P1", "P2", "0", "1", "2", "3")[i], 1.6, WHITE)
        p.box(14.5, 1.5, 11.8, 99, (40, 140, 75), GREY, 0.3)
        for i in range(20):
            p.dot(20, 5 + 4.9 * i, 1.5, BLK, GREY)
            if i % 2 == 0:
                p.text(24.4, 5 + 4.9 * i, str(i + 1), 1.6, WHITE)
        p.lan(7.4, 64).lan(7.4, 84, False)
        for i, n in enumerate(("V+", "V-", "PE")):
            p.dot(7.2, 102 + 5 * i, 1.5, BLK, GREY).text(3, 102 + 5 * i, n, 1.7, WHITE)
    p = P("ddr240", 38, 122, (170, 174, 178))
    p.terminals(6, 7, 4, 8.6, body=(40, 140, 75)).terminals(4.6, 115, 5, 7.2, body=(40, 140, 75))
    rating(p, 2, 32, 34, 30, "DDR-240C-24", ["IN 33,6-67,2 V", "OUT 24 V 10 A", "240 W"], 2, False)
    p.box(4, 74, 3, 3, GREEN).text(15, 75.5, "DC OK", 2.4).dot(29, 76, 2.4, (230, 160, 40), GREY).text(19, 90, "+V  +V  -V  -V", 2.4).text(19, 20, "Vin+  Vin-  FG", 2.4).code(24, 96, 10, 4)
    p = P("ddr15", 17, 88, (214, 217, 214))
    p.terminals(5, 5, 2, 7, screw=True, body=(40, 140, 75)).terminals(5, 83, 2, 7, body=(40, 140, 75)).text(8.5, 24, "DDR-15", 2.8).text(8.5, 30, "24 / 5 V", 2.5).text(8.5, 35, "3 A", 2.6).box(6, 60, 4, 2.4, GREEN)
    p = P("dra1", 9.6, 87, (52, 56, 60))
    p.terminals(4.8, 5, 2, 7, True).terminals(4.8, 75, 2, 7, True).text(4.8, 40, "DRA1  100 V 6 A", 2.6, WHITE, turn=90).box(3.6, 60, 2.4, 2.4, GREEN)
    for key, rows in (("x8", "PE 24 24 0 0 0 BR+ BR- FR+"), ("x9", "H L 5V 5V 0 0 0 0 24 24")):
        rows = rows.split()
        p = P(key, 5.2 * len(rows), 69, (62, 66, 71))
        for i, t in enumerate(rows):
            c, x = {"24": (150, 60, 40), "0": (50, 80, 160), "5V": (190, 110, 40), "PE": (90, 150, 50)}.get(t, (150, 154, 158)), 5.2 * (i + 0.5)
            p.box(x - 2.5, 0, 5, 69, c).text(x, 32, "PE" if t == "PE" else str(i + (key == "x9")), 2.8, WHITE).text(x, 37, t, 1.8, WHITE)
            for y in (4.5, 13.5, 55.5, 64.5):
                p.dot(x, y, 1.5, BLK, METAL)
    p = P("ebx3", 60, 90, (196, 200, 203))
    rating(p, 6, 8, 48, 26, "FX3-EBX3", ["ENCODER SPLIT", "MOC + DRIVE"], 9)
    p.terminals(6, 52, 9, 6, body=(40, 140, 75)).terminals(6, 60, 9, 6, body=(40, 140, 75)).box(18, 72, 24, 10, METAL, GREY, 2).box(21, 74, 18, 6, BLK, None, 2)
    p = P("akü", 150, 64, (236, 237, 233))
    p.box(0, 0, 150, 13, (24, 96, 60)).text(5, 9.6, "S51105L-B   LiFePO4", 6.4, WHITE, "ls").text(5, 28, "51,2 V   105 Ah   5,37 kWh", 7.5, at="ls").text(5, 39, "50 kg   IP65", 5, at="ls").text(5, 56, "KISA DEVRE YAPMAYIN", 4.6, (170, 25, 20), "ls").code(124, 38, 21, 7)
    p = P("akü yüz", 56, 16, (30, 32, 35))
    p.round(9, 8, 6, 5).dot(28, 8, 5, METAL, GREY).dot(28, 8, 3.4, (40, 170, 90)).round(47, 8, 6, 4)
    for key, t in (("k1", "K1"), ("k2", "K2")):
        p = P(key, 66, 40, (224, 226, 223))
        p.text(4, 13, t, 9, RED, "ls").text(24, 9, "C310S/150", 4.6, at="ls").text(24, 16, "24I-V1", 3.6, at="ls").text(4, 25, "60 V DC  150 A", 3.8, at="ls").text(4, 33, "13 - 14   21 - 22", 3.2, at="ls").code(52, 24, 11, 12)
    for key, t, u in (("k3", "K3", "100 A  C"), ("k4", "K4", "100 A  CN")):
        p = P(key, 34, 22, WHITE)
        p.text(3, 9, t, 6, RED, "ls").text(14, 8.5, "ALEV100", 3.4, at="ls").text(3, 16, u + "  24 V", 2.8, at="ls")
    for key, t in (("f1", "63 A"), ("f2", "50 A")):
        p = P(key, 19, 48, (228, 229, 224))
        p.text(9.5, 8, "NH000", 3.6).text(9.5, 22, t, 6.4, RED).text(9.5, 31, "gG", 4).text(9.5, 38, "500 V", 3)
    p = P("f3", 52, 78, (222, 224, 220))
    for i, t in enumerate(("F3 30A", "F4 10A", "F5 10A")):
        x = 17.5 * i + 8.6
        p.box(17.5 * i + 0.3, 0, 16.9, 78, None, GREY).dot(x, 6, 3.2, METAL, GREY).dot(x, 72, 3.2, METAL, GREY).box(x - 6, 22, 12, 34, (60, 64, 68), GREY, 1).text(x, 16, t, 2.7).box(x - 1.6, 50, 3.2, 3.2, RED if False else (90, 20, 20)).text(x, 36, "10x38", 2.4, WHITE)
    p = P("f24", 46, 58, (150, 154, 158))
    for i in range(8):
        x = 5.75 * i
        p.box(x, 0, 5.6, 58, (62, 66, 71) if i % 2 else (150, 154, 158)).box(x + 0.6, 17, 4.4, 24, (205, 60, 40) if i < 6 else (60, 90, 160)).dot(x + 2.8, 6, 1.9, METAL).dot(x + 2.8, 52, 1.9, METAL).text(x + 2.8, 13, f"{i + 1}", 2.4, WHITE)
    p = P("bara", 50, 14, WHITE)
    p.text(25, 7, "+ 48 V", 5.5, RED)
    p = P("bara eksi", 50, 14, WHITE)
    p.text(25, 7, "- 48 V", 5.5, BLUE)
    p = P("pompa", 62, 34, WHITE)
    rating(p, 0, 0, 62, 34, "YBZ5-E1.0W9T2", ["48 V DC  0,8 kW", "160 bar  1,0 ml", "S3 %10"], 21)
    p = P("tarayıcı", 46, 22, BLK)
    p.box(5, 4, 24, 13, (40, 110, 160), GREY, 0.8).text(17, 10.5, "RUN", 4, WHITE).dot(35, 7, 1.6, GREEN).dot(35, 13, 1.6, AMBER).dot(41, 7, 1.6, GREY).dot(41, 13, 1.6, GREY)
    p = P("tahrik", 60, 30, WHITE)
    rating(p, 0, 0, 60, 30, "HW210-SM1000", ["48 V DC  1 kW", "27,43:1   6 Nm"], 5)
    p = P("ed125", 40, 20, WHITE)
    p.text(20, 6, "ED125AB", 4.6).text(20, 13.5, "125 A  96 V DC", 3.2)
    p = P("jiro", 40, 32, METAL)
    p.text(20, 9, "LPMS-CANAL3", 3.6).text(20, 16, "5-18 V  CAN", 3).d.line([(8 * p.k, 26 * p.k), (18 * p.k, 26 * p.k)], fill=INK, width=8)
    p.text(23, 26, "X", 3)
    p = P("wika", 26, 14, WHITE)
    p.text(13, 4.5, "A-10  0-250 bar", 2.6).text(13, 9.5, "4-20 mA", 2.4)
    p = P("ahm", 24, 14, WHITE)
    p.text(12, 4.5, "AHM36I", 3.4).text(12, 10, "CANopen", 2.6)
    p = P("fren direnci", 60, 14, (196, 150, 52))
    p.text(30, 7, "T-10R-100  100 W", 4.4)
    p = P("çizgi", 40, 16, WHITE)
    p.text(20, 5, "WPS-150-MK30", 3.6).text(20, 11.5, "0-150 mm", 3)
    p = P("uç kart", 48, 21, (24, 60, 110))
    p.box(4, 3, 9, 15, (40, 140, 75), GREY).box(20, 6, 8, 8, BLK).box(33, 7, 5, 5, BLK).box(42, 7, 6, 7, METAL).text(27, 18.5, "RP2040 CAN", 2, WHITE)
    p = P("uç göz", 16, 12, (20, 90, 60))
    p.box(4.6, 3.4, 6.4, 4, BLK, GREY).dot(2.6, 9.6, 0.8, (214, 170, 70)).dot(13.4, 9.6, 0.8, (214, 170, 70)).text(8, 10, "VL53L5CX", 1.2, WHITE)


def pack():
    """Rows of pictures on one sheet, highest first. Returns the corners in texture units."""
    from PIL import Image
    draw()
    wide, x, y, row, spot = 2048, 0, 0, 0, {}
    ims = {k: p.im.resize((round(p.w * PX), round(p.h * PX)), Image.LANCZOS) for k, p in made.items()}
    for k, im in sorted(ims.items(), key=lambda t: -t[1].height):
        if x + im.width + 4 > wide:
            x, y, row = 0, y + row + 4, 0
        spot[k] = x, y, im.width, im.height
        x, row = x + im.width + 4, max(row, im.height)
    high = y + row
    sheet = Image.new("RGB", (wide, high), (128, 128, 128))
    for k, (a, b, _, _) in spot.items():
        sheet.paste(ims[k], (a, b))
    sheet.save(HERE / "etiket.webp", quality=90)
    uv = {k: [a / wide, 1 - (b + h) / high, (a + w) / wide, 1 - b / high] for k, (a, b, w, h) in spot.items()}
    (HERE / "is/etiket.json").write_text(json.dumps(uv, ensure_ascii=False))
    return uv, (wide, high)


if __name__ == "__main__":
    uv, size = pack()
    print(len(uv), "pictures", size)
