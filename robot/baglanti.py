"""Where every wire of SSLift plugs in: device, socket, number of the terminal, colour and size of each core, and a check that all of it fits together.
Terminal numbers and wire ranges come from the documents of the makers (urunler.py and KAYNAK). Where a document does not say it, the text says "belgede yok".
kablo.py draws the cables of this list, elektrik.py and the page print it.
baglanti.py    checks everything and writes data/baglanti.json"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
AD = {"akü": "Akü", "ed125": "Akü şalteri", "f1": "Ana sigorta 63 A", "f2": "Yürüme sigortası 50 A", "f3": "48 V sigortaları", "bara+": "Artı bara", "bara-": "Eksi bara", "k1": "K1 kontaktörü", "k2": "K2 kontaktörü", "k3": "K3 kontaktörü", "k4": "K4 kontaktörü",
      "ddr240": "48/24 V çevirici", "f24": "24 V sigortaları", "x8": "X8 klemensi", "x9": "X9 klemensi", "fd144": "Yürüme sürücüsü", "fd124": "Yön sürücüsü", "fren direnci": "Fren direnci", "robopad": "Şarj kontakları", "pompa": "Hidrolik ünite", "cpu": "Güvenlik ana modülü", "moc": "Güvenlik hız modülü",
      "xtio1": "Güvenlik modülü 1", "xtio2": "Güvenlik modülü 2", "xtio3": "Güvenlik modülü 3", "rly3": "Emniyet rölesi", "tarayıcı1": "Ön sol tarayıcı", "tarayıcı2": "Ön sağ tarayıcı", "tarayıcı3": "Arka tarayıcı", "tsw100": "Ağ anahtarı", "rutx10": "Kablosuz yönlendirici", "e1242": "Giriş çıkış modülü", "e1214": "Röle modülü",
      "bilgisayar": "Bilgisayar", "ebx3": "Kodlayıcı ayırıcı", "jiro": "Dönüş ölçer", "arka kamera": "Arka kamera", "palet kamerası": "Palet kamerası", "ddr15": "5 V çevirici", "dra1a": "Vana rölesi", "dra1b": "Pompa rölesi", "basınç": "Basınç sensörü", "çizgi": "Yükseklik sensörü", "kapak fişi": "Üst kapak fişi",
      "uç sol": "Sol çatal ucu", "uç sağ": "Sağ çatal ucu", "tahrik": "Tahrik ünitesi", "ahm36": "Yön açısı kodlayıcısı", "dbv50": "Hız ölçüm tekeri", "stop sol": "Sol acil stop", "stop sağ": "Sağ acil stop", "reset": "Başlatma düğmesi", "buzzer": "Sesli uyarı", "ışık": "Işık çizgisi", "kızak ışığı": "Kızak ışığı"}
KAYNAK = {"Emniyet rölesi uçları": "https://cdn.sick.com/media/docs/0/20/020/operating_instructions_rely_ossd4_en_im0087020.pdf", "Kodlayıcı ayırıcı uçları": "https://cdn.sick.com/media/docs/9/59/559/mounting_instructions_fx3_ebx3_und_fx3_ebx4_de_en_fr_im0067559.pdf",
          "Moxa klemens sırası": "https://pct.wiki.uib.no/images/2/29/Moxa-iologik-e1200-series-manual-v15.10.pdf", "Yükseklik sensörü uçları": "https://www.micro-epsilon.com/download/manuals/man--wireSENSOR-WPS--en.pdf", "Dönüş ölçer uçları": "https://lp-research.atlassian.net/wiki/spaces/LKB/pages/1952546817"}

PIN = {}  # "device.socket" or "device.socket/pin": name on the device, what it gives, what it accepts, mm² (lowest, highest) or None
LINK = []  # joined inside a device: with all contacts closed and all fuses whole


def pin(key, name, gives=None, takes=None, mm=None, note=""):
    PIN[key] = dict(ad=name, verir=gives, ister=set(takes.split("|")) if takes else None, mm=mm, not_=note)


def link(*keys):
    LINK.append(keys)


def awg(a, b):
    """Range of a terminal from AWG numbers, mm²"""
    return tuple(round(0.012668 * 92 ** ((36 - n) / 19.5), 2) for n in (a, b))


M_IO, M_POWER, X3 = awg(26, 16), awg(24, 12), awg(24, 16)
FLEXI, RELY, WAGO, STUD, NONE = (0.2, 1.5), (0.14, 1.5), (0.25, 4), (0.5, 25), None


def devices():
    pin("akü.artı", "+ kutbu", "48+", mm=STUD), pin("akü.eksi", "- kutbu", "48-", mm=STUD)
    for k in ("ed125", "f1", "f2", "k3", "k4"):
        pin(k + ".g", {"ed125": "saplama 1", "f1": "üst uç", "f2": "alt uç", "k3": "ana uç +A1", "k4": "ana uç A1 (yönsüz tip)"}[k], mm=STUD), pin(k + ".ç", {"ed125": "saplama 2", "f1": "alt uç", "f2": "üst uç", "k3": "ana uç -A2", "k4": "ana uç A2 (yönsüz tip)"}[k], mm=STUD), link(k + ".g", k + ".ç")
    pin("ed125.yardımcı/1", "yardımcı kontak NO, 1. uç", mm=(0.5, 1.5)), pin("ed125.yardımcı/2", "yardımcı kontak NO, 2. uç", mm=(0.5, 1.5)), link("ed125.yardımcı/1", "ed125.yardımcı/2")
    pin("f2.ç2", "üst uç, ikinci pabuç", mm=STUD), link("f2.ç", "f2.ç2")
    pin("k1.g", "ana uç 1, M8", mm=STUD), pin("k1.ç", "ana uç 2, M8", mm=STUD), pin("k2.g", "ana uç 1, M8", mm=STUD), pin("k2.ç", "ana uç 2, M8", mm=STUD), pin("k2.ç2", "ana uç 2, ikinci pabuç", mm=STUD)
    link("k1.g", "k1.ç", "k2.g", "k2.ç", "k2.ç2")  # a copper strip joins K1 and K2
    for q in "+-":
        for i in range(1, 7):
            pin(f"bara{q}.{i}", f"{i} numaralı vida", mm=STUD)
        link(*[f"bara{q}.{i}" for i in range(1, 7)])
    link("f1.ç", "bara+.1")  # copper strip
    for k in ("k1", "k2"):
        pin(k + ".bobin/+", "bobin +", takes="24+", mm=(0.5, 2.5)), pin(k + ".bobin/-", "bobin -", takes="0", mm=(0.5, 2.5)), pin(k + ".bobin2/+", "bobin +, ikinci fiş", mm=(0.5, 2.5)), pin(k + ".bobin2/-", "bobin -, ikinci fiş", mm=(0.5, 2.5))
        link(k + ".bobin/+", k + ".bobin2/+"), link(k + ".bobin/-", k + ".bobin2/-")
        pin(k + ".yardımcı/COM", "ayna kontağı ortak", mm=(0.3, 1)), pin(k + ".yardımcı/NC", "ayna kontağı NC", mm=(0.3, 1)), link(k + ".yardımcı/COM", k + ".yardımcı/NC")
    for k in ("k3", "k4"):
        pin(k + ".bobin/+", "beyaz bobin teli (yönsüz)", takes="24+|Q3", mm=(0.3, 1.5)), pin(k + ".bobin/-", "öbür beyaz bobin teli (yönsüz)", takes="0", mm=(0.3, 1.5))
    for i in (1, 2, 3):
        pin(f"f3.g{i}", f"{i}. yuva giriş"), pin(f"f3.ç{i}", f"{i}. yuva çıkış"), link(f"f3.g{i}", f"f3.ç{i}")
    pin("f3.ç3b", "3. yuva çıkış, ikinci tel"), link("f3.ç3", "f3.ç3b")
    pin("ddr240.48+", "TB1-3 (+Vin)", takes="48+"), pin("ddr240.48-", "TB1-2 (-Vin)", takes="48-")
    pin("ddr240.pe", "TB1-1 (FG, gövde)"), pin("ddr240.24+", "TB2-1 (+Vo)", "24+"), pin("ddr240.24-", "TB2-3 (-Vo)", "0")
    for i in range(1, 9):
        pin(f"f24.g{i}", f"{i} üst"), pin(f"f24.ç{i}", f"{i} alt")
    link(*[f"f24.{q}{i}" for q in "gç" for i in range(1, 7)]), link("f24.g7", "f24.ç7", "f24.g8", "f24.ç8")
    pin("robopad.+", "+ saplama", takes="48+", mm=STUD), pin("robopad.-", "- saplama", takes="48-", mm=STUD)
    pin("robopad.hal/kırmızı", "hall beslemesi", takes="24+|5+"), pin("robopad.hal/siyah", "hall eksi", takes="0"), pin("robopad.hal/beyaz", "hall çıkışı (açık kolektör)", "NPN")
    pin("fren direnci.uç1", "1. tel", takes="RB-", mm=(1, 4)), pin("fren direnci.uç2", "2. tel", takes="48+", mm=(1, 4))
    # motor drives
    for k, rng in (("fd144", awg(20, 8)), ("fd124", NONE)):
        for u in "uvw":
            pin(f"{k}.{u}", "X5 " + u.upper(), k + u.upper(), mm=rng)
        pin(k + ".pe", "X5 PE", "PE" + k, mm=rng), pin(k + ".dc+", "X5 DC+/RB+", takes="48+", mm=rng), pin(k + ".dc-", "X5 DC-", takes="48-", mm=rng), pin(k + ".rb-", "X5 RB-", "RB-", mm=rng)
        for n, name, t in ((1, "24 V", "24+"), (2, "0 V", "0"), (6, "BR+", None), (11, "BR-", None), (7, "COMI", "0"), (8, "IN1", "Q4")):
            pin(f"{k}.x3-{n}", f"X3-{n} ({name})", {6: "BR+", 11: "BR-"}.get(n), t, X3)
        for x in ("x1a", "x1b"):
            pin(f"{k}.{x}/1", f"{x.upper()}, uç 1 (CAN H)", "CAN0 H"), pin(f"{k}.{x}/2", f"{x.upper()}, uç 2 (CAN L)", "CAN0 L"), pin(f"{k}.{x}/3", f"{x.upper()}, uç 3 (GND)")
            link(f"{k}.x1a/1", f"{k}.x1b/1"), link(f"{k}.x1a/2", f"{k}.x1b/2"), link(f"{k}.x1a/3", f"{k}.x1b/3")
        e = "E1" if k == "fd144" else "E2"
        for n, t in ((8, "A+"), (13, "A-"), (7, "B+"), (12, "B-"), (6, "Z+"), (11, "Z-"), (4, "U+"), (5, "U-"), (10, "V+"), (15, "V-"), (9, "W+"), (14, "W-")):
            pin(f"{k}.x4/{n}", f"X4-{n} ({t.replace('+', '').replace('-', ' ters')})", takes=e + t)
        pin(k + ".x4/2", "X4-2 (GND)", *((None, "0") if e == "E1" else ("E20V", None))), pin(k + ".x4/1", "X4-1 (5 V)", e + "5V")
    for k, e, w in (("motor", "fd144", "yürüme motoru"), ("yön güç", "fd124", "yön motoru")):
        for u in ("U", "V", "W"):
            pin(f"tahrik.{k}/{u}", f"{w} {u}", takes=e + u)
        pin(f"tahrik.{k}/PE", f"{w} gövde", takes="PE" + e)
    for k, e, w in (("kodlayıcı", "E1", "yürüme kodlayıcısı"), ("yön kodlayıcı", "E2", "yön kodlayıcısı")):
        for t in "ABZUVW":
            pin(f"tahrik.{k}/{t}", f"{w} {t}", e + t + "+"), pin(f"tahrik.{k}/{t}-", f"{w} {t} ters", e + t + "-")
        pin(f"tahrik.{k}/5V", f"{w} 5 V", takes=e + "5V"), pin(f"tahrik.{k}/0V", f"{w} 0 V", takes=e + "0V|0")
    pin("tahrik.fren/+", "fren bobini +", takes="BR+"), pin("tahrik.fren/-", "fren bobini -", takes="BR-")
    # encoder splitter: every terminal of C1 and C2 is double, the second one goes on to the drive
    C1 = {10: "A+", 9: "A-", 8: "Z+", 7: "Z-", 6: "B+", 5: "B-", 4: "0V", 3: "5V"}  # an RS-422 encoder has its B pair on the C pins of the speed module, Z only passes on to the drive
    SICK_NAME = {8: "B+", 7: "B-", 6: "C+", 5: "C-"}
    for n, t in C1.items():
        name = {"0V": "0 V", "5V": "Uout, 5 V'a ayarlı"}.get(t, SICK_NAME.get(n, t))
        pin(f"ebx3.giriş/C1-{n}", f"C1-{n} ({name})", {"0V": "0", "5V": "E15V"}.get(t), None if t[1:] == "V" else "E1" + t, FLEXI), pin(f"ebx3.sürücüye/C1-{n}", f"C1-{n}, ikinci delik ({name})", mm=FLEXI), link(f"ebx3.giriş/C1-{n}", f"ebx3.sürücüye/C1-{n}")
    for n, t in enumerate(("U", "U-", "V", "V-", "W", "W-"), 1):
        pin(f"ebx3.giriş/C2-{n}", f"C2-{n} (geçiş)", mm=FLEXI), pin(f"ebx3.sürücüye/C2-{n}", f"C2-{n}, ikinci delik", mm=FLEXI), link(f"ebx3.giriş/C2-{n}", f"ebx3.sürücüye/C2-{n}")
    C3 = {1: ("ENC1 A+", 10), 2: ("ENC1 A-", 9), 6: ("ENC1 B+", 8), 7: ("ENC1 B-", 7), 11: ("ENC1 C+", 6), 12: ("ENC1 C-", 5)}
    for n, (t, c) in C3.items():
        pin(f"ebx3.moc/{n}", f"C3-{n} ({t})"), link(f"ebx3.moc/{n}", f"ebx3.giriş/C1-{c}")
    pin("ebx3.moc/3", "C3-3 (24 V)", takes="24+"), pin("ebx3.moc/13", "C3-13 (kimlik, 24 V)", takes="24+"), pin("ebx3.moc/8", "C3-8 (0 V)", takes="0"), link("ebx3.moc/8", "ebx3.giriş/C1-4")
    for n, t, w in ((1, "ENC1 A+", "E1A+"), (9, "ENC1 A-", "E1A-"), (2, "ENC1 B+", None), (10, "ENC1 B-", None), (3, "ENC1 C+", "E1B+"), (11, "ENC1 C-", "E1B-"), (8, "ENC2 A+", "E3A+"), (15, "ENC2 A-", "E3A-"), (7, "ENC2 B+", "E3B+"), (14, "ENC2 B-", "E3B-"), (6, "ENC2 C+", "E3Z+"), (13, "ENC2 C-", "E3Z-")):
        pin(f"moc.enc/{n}", f"uç {n} ({t})", takes=w)
    pin("moc.enc/4", "uç 4 (ENC1 24 V)", "24+"), pin("moc.enc/5", "uç 5 (ENC2 24 V)", "24+"), pin("moc.enc/12", "uç 12 (0 V)", "0")
    for c, n, t in (("beyaz", "A", "A+"), ("kahverengi", "A ters", "A-"), ("pembe", "B", "B+"), ("siyah", "B ters", "B-"), ("mor", "Z", "Z+"), ("sarı", "Z ters", "Z-")):
        pin("dbv50.kablo/" + c, n + " çıkışı", "E3" + t)
    pin("dbv50.kablo/kırmızı", "+Us, 7-30 V", takes="24+"), pin("dbv50.kablo/mavi", "GND", takes="0")
    pin("ahm36.fiş/2", "uç 2 (besleme 10-30 V)", takes="24+"), pin("ahm36.fiş/3", "uç 3 (GND)", takes="0"), pin("ahm36.fiş/4", "uç 4 (CAN H)", "CAN0 H"), pin("ahm36.fiş/5", "uç 5 (CAN L)", "CAN0 L"), pin("ahm36.fiş/1", "uç 1 (ekran)")
    # safety
    pin("cpu.A1", "A1 (24 V)", takes="24+", mm=FLEXI), pin("cpu.A2", "A2 (0 V)", takes="0", mm=FLEXI)
    for k in (1, 2, 3):
        x = f"xtio{k}"
        pin(x + ".A1", "A1 (24 V)", takes="24+", mm=FLEXI), pin(x + ".A2", "A2 (0 V)", takes="0", mm=FLEXI), pin(x + ".X1", "X1 (test çıkışı)", x + "X1", mm=FLEXI), pin(x + ".X2", "X2 (test çıkışı)", x + "X2", mm=FLEXI)
        for i in range(1, 9):  # test output X1 belongs to the odd inputs, X2 to the even ones, of the same module
            pin(f"{x}.I{i}", f"I{i} (giriş)", takes=f"OSSDA|24+|{x}X1" if i % 2 else f"OSSDB|24+|{x}X2", mm=FLEXI)
        for i in range(1, 5):
            pin(f"{x}.Q{i}", f"Q{i} (çıkış)", f"Q{i}" if k == 1 else f"alan{k}{i}", mm=FLEXI)
    for r in ("13", "23", "33", "43", "61"):  # four safe contacts and the feedback contact
        pin("rly3." + r, r, mm=RELY), pin(f"rly3.{r[0]}{int(r[1]) + 1}", f"{r[0]}{int(r[1]) + 1}", mm=RELY), link("rly3." + r, f"rly3.{r[0]}{int(r[1]) + 1}")
    pin("rly3.I1", "I1 (giriş)", takes="Q1", mm=RELY), pin("rly3.I2", "I2 (giriş)", takes="Q2", mm=RELY), pin("rly3.A2", "A2 (0 V)", takes="0", mm=RELY)
    for k in (1, 2, 3):
        t, f = f"tarayıcı{k}.güç/", 3 if k == 3 else 2
        pin(t + "kahverengi", "24 V", takes="24+"), pin(t + "mavi", "0 V", takes="0"), pin(t + "beyaz", "OSSD 1.A", "OSSDA"), pin(t + "yeşil", "OSSD 1.B", "OSSDB")
        for i, (c, n) in enumerate((("kırmızı", "giriş C1"), ("mor", "giriş C2"), ("gri/pembe", "giriş D1"), ("kırmızı/mavi", "giriş D2")), 1):
            pin(t + c, n + " (alan seçimi)", takes=f"alan{f}{i}")
    for q in ("sol", "sağ"):
        for a, b in (("21", "22"), ("11", "12")):
            pin(f"stop {q}.uç/{a}", f"kontak {a}", mm=(0.22, 1.5)), pin(f"stop {q}.uç/{b}", f"kontak {b}", mm=(0.22, 1.5)), link(f"stop {q}.uç/{a}", f"stop {q}.uç/{b}")
    pin("reset.uç/13", "kontak 13", mm=(0.22, 1.5)), pin("reset.uç/14", "kontak 14", mm=(0.22, 1.5)), link("reset.uç/13", "reset.uç/14")
    pin("buzzer.uç/+", "+", takes="24+", mm=NONE), pin("buzzer.uç/-", "-", takes="0", mm=NONE), pin("ışık.uç/+", "şerit +", takes="24+"), pin("ışık.uç/-", "şerit -", takes="0"), pin("kızak ışığı.uç/+", "şerit +", takes="24+"), pin("kızak ışığı.uç/-", "şerit -", takes="0")
    for i in range(1, 17):
        low = "alt1" if i <= 8 else "alt2"
        up = {1: "üst1", 2: "üst1", 3: "üst1", 4: "üst1", 5: "üst5", 6: "üst5", 7: "üst2", 8: "üst5", 9: "üst3", 10: "üst4", 11: "üst3", 12: "üst4", 13: "üst5", 14: "üst2"}.get(i, "üst1")
        pin(f"kapak fişi.{low}/{i}", f"uç {i}", mm=(0.2, 0.5)), pin(f"kapak fişi.{up}/{i}", {1: "uç 1 (ek klemens A)", 13: "uç 1 (ek klemens A)", 14: "uç 1 (ek klemens A)", 2: "uç 2 (ek klemens B)", 8: "uç 2 (ek klemens B)", 11: "uç 11 (ek klemens C)", 12: "uç 11 (ek klemens C)"}.get(i, f"uç {i}"), mm=(0.2, 0.5) if i in (3, 4, 5, 6, 7, 9, 10) else (0.2, 4)), link(f"kapak fişi.{low}/{i}", f"kapak fişi.{up}/{i}")
    link("kapak fişi.alt1/1", "kapak fişi.üst5/13", "kapak fişi.üst2/14"), link("kapak fişi.alt1/2", "kapak fişi.üst5/8"), link("kapak fişi.alt2/11", "kapak fişi.üst4/12")  # bridges in the upper half of the plug
    # network
    for k in (1, 2, 3):
        pin(f"tarayıcı{k}.ağ/M12", "M12 ağ fişi, 4 uçlu D", "ethernet")
    for k, n in (("tsw100", 5), ("rutx10", 4), ("e1242", 2), ("e1214", 2), ("bilgisayar", 2)):
        for i in range(1, n + 1):
            pin(f"{k}.lan{i}/RJ45", f"LAN{i}, RJ45", "ethernet")
    for k in ("tsw100", "rutx10"):
        pin(k + ".güç/kırmızı", "+ (kırmızı)", takes="24+"), pin(k + ".güç/siyah", "- (siyah)", takes="0")
    # computer
    pin("bilgisayar.güç/+", "XT30(2+2), + ucu", takes="24+"), pin("bilgisayar.güç/-", "XT30(2+2), - ucu", takes="0")
    pin("bilgisayar.can0/H", "CAN0 yuvası, H", "CAN0 H"), pin("bilgisayar.can0/L", "CAN0 yuvası, L", "CAN0 L"), pin("bilgisayar.can0/G", "CAN0 yuvası, GND", "0")
    pin("bilgisayar.can1/H", "CAN1 yuvası, H", "CAN1 H"), pin("bilgisayar.can1/L", "CAN1 yuvası, L", "CAN1 L"), pin("bilgisayar.can1/G", "CAN1 yuvası, GND", takes="0")
    for i in (1, 2, 3, 4):
        pin(f"bilgisayar.usb{i}/A", f"USB {i}, tip A 3.0", "usb")
    pin("arka kamera.usb/C", "USB-C, dirsekli fiş", "usb"), pin("palet kamerası.usb/C", "USB-C", "usb")
    pin("jiro.fiş/1", "uç 1 (5-18 V)", takes="5+"), pin("jiro.fiş/2", "uç 2 (GND)", takes="0"), pin("jiro.fiş/8", "uç 8 (CAN H)", "CAN1 H"), pin("jiro.fiş/5", "uç 5 (CAN L)", "CAN1 L")
    for q in ("sol", "sağ"):
        pin(f"uç {q}.hat/H", "klemens CAN H", "CAN1 H"), pin(f"uç {q}.hat/L", "klemens CAN L", "CAN1 L"), pin(f"uç {q}.hat/5V", "5 V girişi", takes="5+"), pin(f"uç {q}.hat/G", "GND", takes="0")
    # input and output modules
    for i in range(1, 21):
        name = ("AI0+", "AI0-", "AI1+", "AI1-", "AI2+", "AI2-", "AI3+", "AI3-", "COM0", "DI0", "DI1", "DI2", "DI3", "GND", "COM1", "DIO0", "DIO1", "DIO2", "DIO3", "GND")[i - 1]
        pin(f"e1242.{i}", f"{i} ({name})", takes={1: "4-20 mA", 2: "0", 3: "0-5 V", 4: "0"}.get(i), mm=M_IO)
        name = ("COM0", *[f"DI{k}" for k in range(6)], "GND", *[f"R{k // 2}_{'C' if k % 2 else 'NO'}" for k in range(12)])[i - 1]
        pin(f"e1214.{i}", f"{i} ({name})", takes={1: "24+", 2: "NPN", 8: "0"}.get(i), mm=M_IO)
    for k in range(6):
        link(f"e1214.{9 + 2 * k}", f"e1214.{10 + 2 * k}")
    for k in ("e1242", "e1214"):
        pin(k + ".V+", "güç fişi V+", takes="24+", mm=M_POWER), pin(k + ".V-", "güç fişi V-", takes="0", mm=M_POWER)
    pin("basınç.fiş/1", "uç 1 (U+)", takes="24+"), pin("basınç.fiş/3", "uç 3 (U-)", "4-20 mA")
    pin("çizgi.uç/beyaz", "besleme +", takes="5+"), pin("çizgi.uç/kahverengi", "GND", takes="0"), pin("çizgi.uç/yeşil", "sinyal", "0-5 V")
    pin("ddr15.4", "4 (+Vin)", takes="24+"), pin("ddr15.3", "3 (-Vin)", takes="0"), pin("ddr15.1", "1 (+Vo)", "5+"), pin("ddr15.2", "2 (-Vo)", "0")
    for k in ("dra1a", "dra1b"):
        pin(k + ".1", "1 (yük +)", takes="48+"), pin(k + ".2", "2 (yük -)"), pin(k + ".3", "3 (kontrol +)", takes="24+"), pin(k + ".4", "4 (kontrol -)", takes="0"), link(k + ".1", k + ".2")
    pin("pompa.+", "röle girişi", takes="48+", mm=STUD), pin("pompa.-", "motor -", takes="48-", mm=STUD), pin("pompa.-2", "motor -, ikinci pabuç", mm=STUD), pin("pompa.-3", "motor -, üçüncü pabuç", mm=STUD), link("pompa.-", "pompa.-2", "pompa.-3")
    pin("pompa.vana", "iniş vanası 1", takes="48+"), pin("pompa.vana2", "iniş vanası 2", takes="48-"), pin("pompa.röle bobini", "motor rölesi bobini 1", takes="48+"), pin("pompa.röle bobini 2", "motor rölesi bobini 2", takes="48-")
    # WAGO terminals with four clamps, neighbours joined by a comb
    for k, rows in (("x8", ("24 V", "24 V", "0 V", "0 V", "0 V", "fren BR+", "fren BR-", "fren +")), ("x9", ("CAN1 H", "CAN1 L", "5 V", "5 V", "0 V", "0 V", "0 V", "0 V", "24 V", "24 V"))):
        same = defaultdict(list)
        for i, t in enumerate(rows, 1):
            for c in "ABCD":
                pin(f"{k}.{i}{c}", f"{i}{c} ({t})", takes={"24 V": "24+", "0 V": "0", "5 V": "5+", "CAN1 H": "CAN1 H", "CAN1 L": "CAN1 L"}.get(t), mm=WAGO)
                same[t].append(f"{k}.{i}{c}")
        for keys in same.values():
            link(*keys)
    for c in "ABCD":
        pin("x8.PE" + c, f"PE {c} (toprak, raya basar)", mm=WAGO)
    link(*["x8.PE" + c for c in "ABCD"])


CABLES = []


def C(name, kind, dia, *cores, note="", main=(None, None)):
    """name, colour group, outer diameter, cores as (colour, from, to, mm²). The cable is drawn between the sockets of its first core, or of the terminals named in main."""
    CABLES.append(dict(ad=name, tür=kind, çap=dia, damar=cores, not_=note, ana=main))


def one(name, kind, dia, a, b, mm, color=None, note=""):
    C(name, kind, dia, (color or {"48": "kırmızı", "0": "siyah", "24": "kahverengi", "motor": "turuncu"}.get(kind, "gri"), a, b, mm), note=note)


def net(name, a, b, dia=6, note=""):
    C(name, "ağ", dia, ("8 damar, düz", a, b, 0.14), note=note)


def cables():
    P = ("kahverengi", "beyaz", "mavi", "siyah", "gri", "pembe", "mor", "yeşil")
    # 48 V, thick ones first: the thin ones find room beside them
    one("Akü artı", "48", 9, "akü.artı", "ed125.g", 16), one("Şalter çıkışı", "48", 9, "ed125.ç", "f1.g", 16), one("Akü eksi", "0", 9, "akü.eksi", "bara-.1", 16)
    one("Yürüme hattı K1'e", "48", 9, "bara+.2", "k1.g", 16), one("Yürüme hattı K2'den", "48", 9, "k2.ç", "f2.g", 16)
    one("Çevirici sigortasına", "48", 3.6, "bara+.3", "f3.g3", 2.5), one("Çevirici artı", "48", 3.6, "f3.ç3", "ddr240.48+", 2.5), one("Çevirici eksi", "0", 3.6, "bara-.3", "ddr240.48-", 2.5)
    one("Şarj eksi", "0", 8, "robopad.-", "bara-.6", 10), one("Şarj artı", "48", 8, "robopad.+", "k4.g", 10), one("Şarj, K4'ten baraya", "48", 8, "k4.ç", "bara+.5", 10)
    one("Yürüme sürücüsü artı", "48", 6.5, "f2.ç", "fd144.dc+", 8.37), one("Yürüme sürücüsü eksi", "0", 6.5, "bara-.2", "fd144.dc-", 8.37)
    one("Pompa eksi", "0", 5.5, "bara-.4", "pompa.-", 6), one("Pompa artı", "48", 5.5, "k3.ç", "pompa.+", 6), one("Pompa sigortasından K3'e", "48", 5.5, "f3.ç1", "k3.g", 6), one("Pompa sigortasına", "48", 5.5, "bara+.1", "f3.g1", 6)
    one("Yön hattı sigortası", "48", 3.6, "k2.ç2", "f3.g2", 2.5), one("Yön sürücüsü artı", "48", 3.6, "f3.ç2", "fd124.dc+", 2.5), one("Yön sürücüsü eksi", "0", 3.6, "bara-.5", "fd124.dc-", 2.5)
    one("Fren direnci", "motor", 3.2, "fren direnci.uç1", "fd144.rb-", 1.5), one("Fren direnci artı", "48", 3.6, "f2.ç2", "fren direnci.uç2", 2.5, note="Sürücünün DC+ ucuna ikinci tel sığmıyor. Aynı hattaki sigorta çıkışına bağlandı.")
    # scanners: the core pair for the supply leaves the jacket at the safety module and goes on to X8
    for k, (name, x) in enumerate((("Ön sol tarayıcı", 1), ("Ön sağ tarayıcı", 2), ("Arka tarayıcı", 3)), 1):
        t, q = f"tarayıcı{k}.güç/", 3 if k == 3 else 2
        C(name, "güvenlik", 7.5, ("beyaz", t + "beyaz", f"xtio{x}.I1", 0.25), ("yeşil", t + "yeşil", f"xtio{x}.I2", 0.25), ("kırmızı", t + "kırmızı", f"xtio{q}.Q1", 0.25), ("mor", t + "mor", f"xtio{q}.Q2", 0.25), ("gri/pembe", t + "gri/pembe", f"xtio{q}.Q3", 0.25), ("kırmızı/mavi", t + "kırmızı/mavi", f"xtio{q}.Q4", 0.25),
          note="17 damarlı hazır SICK kablosu. Kalan 9 damar boşta, uçları yalıtılır." + (" Alan seçimi telleri öbür ön tarayıcıyla aynı uca, ikili yüksükle girer." if k < 3 else ""))
    for k, s in ((1, "Ön sol"), (2, "Ön sağ"), (3, "Arka")):
        net(s + " tarayıcı ağı", f"tarayıcı{k}.ağ/M12", f"tsw100.lan{k}/RJ45", note="Hazır kablo: bir ucu M12-D, bir ucu RJ45.")
    net("Giriş çıkış modülü ağı", "e1242.lan1/RJ45", "tsw100.lan4/RJ45", 5.5), net("Modüller arası ağ", "e1214.lan1/RJ45", "e1242.lan2/RJ45", 5.5), net("Anahtar ile yönlendirici", "tsw100.lan5/RJ45", "rutx10.lan1/RJ45", 5.5), net("Bilgisayar ağı", "bilgisayar.lan1/RJ45", "rutx10.lan2/RJ45")
    # encoders: C1 and C2 of the splitter pass everything on to the drive
    enc = [("A", "C1-10", 8), ("A-", "C1-9", 13), ("B", "C1-6", 7), ("B-", "C1-5", 12), ("Z", "C1-8", 6), ("Z-", "C1-7", 11), ("U", "C2-1", 4), ("U-", "C2-2", 5), ("V", "C2-3", 10), ("V-", "C2-4", 15), ("W", "C2-5", 9), ("W-", "C2-6", 14)]
    C("Kodlayıcı, sürücüye", "ölçü", 6.5, *[(f"çift {i // 2 + 1}{'b' if i % 2 else 'a'}", "ebx3.sürücüye/" + c, f"fd144.x4/{x}", 0.22) for i, (_, c, x) in enumerate(enc)], ("0 V", "ebx3.sürücüye/C1-4", "fd144.x4/2", 0.22), note="Sürücünün 5 V ucu boş bırakılır, kodlayıcı 5 V'u ayırıcıdan alır. X4 uç sırası Kinco el kitabında ve satıcının FD144S sayfasında farklı. El kitabı alındı, Kinco'ya sorulacak.")
    C("Kodlayıcı, hız modülüne", "ölçü", 6.5, *[(c, f"ebx3.moc/{a}", f"moc.enc/{b}", 0.22) for c, a, b in (("beyaz", 1, 1), ("kahverengi", 2, 9), ("gri", 11, 3), ("pembe", 12, 11), ("kırmızı", 3, 4), ("yeşil", 13, 5), ("mavi", 8, 12))], note="Hız modülünün fişine iki kablo girer: bu ve hız ölçüm tekerininki. RS-422 kodlayıcının B hattı modülün C uçlarına girer. Yeşil damar ayırıcının kimliğini taşır.")
    C("CAN, bilgisayardan yön sürücüsüne", "can", 5.5, ("sarı", "bilgisayar.can0/H", "fd124.x1a/1", 0.25), ("yeşil", "bilgisayar.can0/L", "fd124.x1a/2", 0.25), ("mavi", "bilgisayar.can0/G", "fd124.x1a/3", 0.25), note="Bilgisayarın CAN0 fişindeki uç sırası belgede okunamadı, Seeed'e sorulacak. İçindeki 120 ohm uç direnci anahtarla (SW1) açılır.")
    C("CAN, sürücüler arası", "can", 5.5, ("sarı", "fd124.x1b/1", "fd144.x1a/1", 0.25), ("yeşil", "fd124.x1b/2", "fd144.x1a/2", 0.25), ("mavi", "fd124.x1b/3", "fd144.x1a/3", 0.25))
    C("CAN, bilgisayardan X9'a", "can", 5, ("sarı", "bilgisayar.can1/H", "x9.1A", 0.25), ("yeşil", "bilgisayar.can1/L", "x9.2A", 0.25), ("mavi", "bilgisayar.can1/G", "x9.5A", 0.25), note="Bilgisayarın içindeki 120 ohm uç direnci anahtarla (SW1) açılır. Hat X9'da dallanıyor, bu yüzden düşük hızda (125 kbit/s) denenecek.")
    C("Dönüş ölçer", "can", 5.5, ("kırmızı", "jiro.fiş/8", "x9.1B", 0.25), ("gri", "jiro.fiş/5", "x9.2B", 0.25), ("beyaz", "jiro.fiş/1", "x9.3B", 0.25), ("kahverengi", "jiro.fiş/2", "x9.5B", 0.25), note="Belge fişe 5 uçlu diyor ama 8 uç sayıyor. Üreticiye sorulacak.", main=(None, "x9.3B"))
    C("Arka kamera", "ölçü", 5.5, ("USB 3.0", "arka kamera.usb/C", "bilgisayar.usb1/A", 0.1))
    # 24 V
    one("24 V giriş", "24", 3.6, "ddr240.24+", "f24.ç1", 2.5), one("24 V eksi", "0", 3.6, "ddr240.24-", "f24.ç8", 2.5), one("Çevirici gövde hattı", "toprak", 2.8, "ddr240.pe", "x8.PEA", 1.5, "sarı/yeşil", note="Toprak klemensi taşıma rayına, ray da şasiye basar.")
    one("Güvenlik 24 V", "24", 2.8, "f24.g1", "x8.1A", 1.5), one("Güvenlik 0 V", "0", 2.8, "f24.ç7", "x8.3A", 1.5)
    C("Güvenlik ana modülü beslemesi", "24", 3.6, ("kahverengi", "x8.1B", "cpu.A1", 0.5), ("mavi", "x8.3B", "cpu.A2", 0.5))
    one("Emniyet rölesi 24 V", "24", 2.4, "f24.g2", "rly3.13", 0.5)
    C("Bilgisayar beslemesi", "24", 5, ("kahverengi", "f24.g6", "bilgisayar.güç/+", 1.5), ("mavi", "f24.g7", "bilgisayar.güç/-", 1.5), main=("f24.g6", None))
    C("Ağ anahtarı beslemesi", "24", 4.5, ("kırmızı", "f24.g3", "tsw100.güç/kırmızı", 0.5))
    C("Yönlendirici beslemesi", "24", 4.5, ("kırmızı", "f24.g4", "rutx10.güç/kırmızı", 0.5))
    C("X9 beslemesi", "24", 4.5, ("kahverengi", "f24.g5", "x9.9A", 1.5), ("mavi", "f24.g8", "x9.7A", 1.5), main=("f24.g5", "x9.9A"))
    C("5 V çevirici girişi", "24", 3.6, ("kahverengi", "x9.9D", "ddr15.4", 0.75), ("mavi", "x9.6D", "ddr15.3", 0.75))
    one("5 V, X9'a", "24", 2.4, "ddr15.1", "x9.3A", 0.75, "turuncu"), one("5 V eksisi", "0", 2.4, "ddr15.2", "x9.6C", 0.75)
    C("Giriş çıkış modülü beslemesi", "24", 3.6, ("kahverengi", "x9.9B", "e1242.V+", 0.5), ("mavi", "x9.6B", "e1242.V-", 0.5))
    C("Röle modülü beslemesi", "24", 3.6, ("kahverengi", "x9.9C", "e1214.V+", 0.5), ("mavi", "x9.7B", "e1214.V-", 0.5))
    one("Röle ortak ucu 24 V", "24", 2.4, "x9.10A", "e1214.20", 0.75), one("Analog eksi", "0", 2.4, "x9.6A", "e1242.2", 0.5), one("Emniyet rölesi 0 V", "0", 2.4, "x9.8B", "rly3.A2", 0.5), one("Yarı iletken röle 0 V", "0", 2.4, "x9.7C", "dra1b.4", 0.5)
    # cover, stop buttons
    C("Acil stop ve başlatma", "güvenlik", 7, *[(c, f"kapak fişi.alt1/{i}", f"xtio2.{t}", 0.5) for i, (c, t) in enumerate(zip(P, ("X1", "X2", "I3", "I4", "I5", "I6", "I7")), 1)])
    C("Uyarı ve ışık", "sinyal", 5.5, ("kahverengi", "kapak fişi.alt2/9", "e1214.9", 0.5), ("beyaz", "kapak fişi.alt2/10", "e1214.11", 0.5))
    one("Uyarı ve ışık eksisi", "0", 2.4, "kapak fişi.alt2/11", "x9.7D", 0.5)
    # contactors
    C("Emniyet rölesine", "güvenlik", 5, ("kahverengi", "xtio1.Q1", "rly3.I1", 0.5), ("beyaz", "xtio1.Q2", "rly3.I2", 0.5))
    one("K1 bobini", "güvenlik", 2.4, "rly3.14", "k1.bobin/+", 1, "kahverengi"), one("K1 bobini eksisi", "0", 2.4, "x9.8C", "k1.bobin/-", 1, "mavi")
    one("K2 bobini", "güvenlik", 2.4, "rly3.24", "k2.bobin/+", 1, "kahverengi", note="K1'den ayrı bir röle kontağından gelir. Tellerden biri 24 V'a değse bile öbür kontaktör açılır."), one("K2 bobini eksisi", "0", 2.4, "k1.bobin2/-", "k2.bobin/-", 1, "mavi")
    C("K1 geri bildirimi", "güvenlik", 4, ("kahverengi", "k1.yardımcı/COM", "xtio3.X1", 0.5), ("beyaz", "k1.yardımcı/NC", "xtio3.I3", 0.5)), C("K2 geri bildirimi", "güvenlik", 4, ("kahverengi", "k2.yardımcı/COM", "xtio3.X2", 0.5), ("beyaz", "k2.yardımcı/NC", "xtio3.I4", 0.5))
    one("Röle geri bildirimi", "güvenlik", 2.4, "rly3.62", "xtio3.I5", 0.5)
    C("K3 bobini", "güvenlik", 4, ("beyaz", "k3.bobin/+", "xtio1.Q3", 0.5))
    one("K4 izni, akü şalterine", "sinyal", 2.4, "e1214.13", "ed125.yardımcı/1", 0.5, "beyaz", note="Akü şalterine basılınca K4 de bırakır, şarj cihazı robotu beslemeye devam edemez."), one("K4 bobini", "sinyal", 2.4, "ed125.yardımcı/2", "k4.bobin/+", 0.5, "beyaz"), one("K4 bobini eksisi", "0", 2.4, "k4.bobin/-", "x9.8A", 0.5, "mavi")
    # brake: its current passes the safety relay, so it closes even if the drive fails
    C("Yürüme sürücüsü kumandası", "güvenlik", 5, ("beyaz", "x8.6A", "fd144.x3-6", 0.75), ("siyah", "x8.7A", "fd144.x3-11", 0.75), ("kahverengi", "x8.2B", "fd144.x3-1", 0.75), ("mavi", "x8.4B", "fd144.x3-2", 0.75))
    C("Fren, emniyet rölesinden", "güvenlik", 4.5, ("kahverengi", "x8.6B", "rly3.33", 0.75), ("beyaz", "x8.8B", "rly3.34", 0.75), main=("x8.8B", None), note="Röle bırakınca fren akımı kesilir, yay freni kapatır. Sürücü bozulsa da çalışır.")
    one("Sürücü izni", "güvenlik", 2.4, "xtio1.Q4", "fd144.x3-8", 0.5), C("Yön sürücüsü kumandası", "24", 3.6, ("kahverengi", "x8.2C", "fd124.x3-1", 0.5), ("mavi", "x8.4C", "fd124.x3-2", 0.5))
    # sensors and valve
    C("Şarj algılama", "sinyal", 3.6, ("siyah", "robopad.hal/siyah", "e1214.8", 0.25), ("beyaz", "robopad.hal/beyaz", "e1214.2", 0.25), ("kırmızı", "robopad.hal/kırmızı", "e1214.1", 0.25), main=(None, "e1214.2"))
    C("Basınç sensörü", "sinyal", 5, ("mavi", "basınç.fiş/3", "e1242.1", 0.34), ("kahverengi", "basınç.fiş/1", "e1242.V+", 0.34), note="Modülün içindeki köprü 1. kanalda akım (4-20 mA) konumuna alınır.", main=(None, "e1242.1"))
    one("Vana ve pompa rölesi 48 V", "48", 2.8, "f3.ç3b", "rly3.43", 1.5, note="Emniyet rölesinin dördüncü kontağından geçer. Röle bırakınca iniş vanası kapanır, pompanın rölesi de açılır."), one("48 V, yarı iletken rölelere", "48", 2.8, "rly3.44", "dra1a.1", 1.5), one("Vana rölesi komutu", "24", 2.4, "e1214.15", "dra1a.3", 0.5), one("Pompa rölesi komutu", "24", 2.4, "e1214.17", "dra1b.3", 0.5)
    one("İniş vanası", "48", 2.4, "pompa.vana", "dra1a.2", 1, note="Vana iki ucundaki ters diyotla korunur."), one("Pompa rölesi", "48", 2.4, "pompa.röle bobini", "dra1b.2", 1, note="Bobin voltajı belgede yok, Bucher'e sorulacak. Bobinin iki ucunda ters diyot var.")
    one("Vana eksisi", "0", 2.4, "pompa.vana2", "pompa.-2", 1), one("Pompa rölesi eksisi", "0", 2.4, "pompa.röle bobini 2", "pompa.-3", 1)
    # branches: single cores that leave the jacket of another cable at its end and go on to a terminal block
    for of, end, dia, *q in (("Ön sol tarayıcı", "b", 2.8, ("kahverengi", "tarayıcı1.güç/kahverengi", "x8.1C", 0.5), ("mavi", "tarayıcı1.güç/mavi", "x8.3C", 0.5)), ("Ön sağ tarayıcı", "b", 2.8, ("kahverengi", "tarayıcı2.güç/kahverengi", "x8.1D", 0.5), ("mavi", "tarayıcı2.güç/mavi", "x8.3D", 0.5)),
                             ("Arka tarayıcı", "b", 2.8, ("kahverengi", "tarayıcı3.güç/kahverengi", "x8.2A", 0.5), ("mavi", "tarayıcı3.güç/mavi", "x8.4A", 0.5)), ("Yön açısı", "b", 2.4, ("kırmızı", "ahm36.fiş/2", "x8.2D", 0.25), ("mavi", "ahm36.fiş/3", "x8.5C", 0.25)),
                             ("Ağ anahtarı beslemesi", "a", 1.7, ("siyah", "tsw100.güç/siyah", "x8.5A", 0.5)), ("Yönlendirici beslemesi", "a", 1.7, ("siyah", "rutx10.güç/siyah", "x8.5B", 0.5)), ("K3 bobini", "b", 1.7, ("beyaz", "k3.bobin/-", "x8.4D", 0.5)),
                              ("Kızak ışığı", "b", 1.7, ("mavi", "kızak ışığı.uç/-", "x9.8D", 0.5)), ("Kaldırma yüksekliği", "b", 1.7, ("beyaz", "çizgi.uç/beyaz", "x9.4A", 0.25))):
        C(of + ", besleme damarı" if len(q) > 1 else of + ", " + q[0][0].strip(" -") + " damar", "24" if len(q) > 1 or "yük" in of else "0", dia, *q, note=f"\"{of}\" kablosunun damarı, kılıfın ucunda ayrılır.", main=(f"dal:{of}:{end}", None))
    # laid by hand in kablo.py: fork frame, steering, top cover
    for q, c in (("sol", "C"), ("sağ", "D")):
        C(f"{q.capitalize()} çatal ucu sensörü", "can", 4.8, ("sarı", f"uç {q}.hat/H", f"x9.1{c}", 0.25), ("yeşil", f"uç {q}.hat/L", f"x9.2{c}", 0.25), ("kahverengi", f"uç {q}.hat/5V", f"x9.3{c}", 0.25), ("mavi", f"uç {q}.hat/G", f"x9.5{c}", 0.25), main=(None, f"x9.{2 if c == 'C' else 3}{c}"))
    C("Palet kamerası", "ölçü", 5, ("USB 3.0", "palet kamerası.usb/C", "bilgisayar.usb2/A", 0.1))
    C("Kızak ışığı", "sinyal", 3.4, ("kahverengi", "kızak ışığı.uç/+", "e1214.19", 0.5))
    C("Kaldırma yüksekliği", "sinyal", 4, ("yeşil", "çizgi.uç/yeşil", "e1242.3", 0.25), ("kahverengi", "çizgi.uç/kahverengi", "e1242.4", 0.25), note="Sensör bir potansiyometre, 5 V ile 0-5 V sinyal verir.", main=(None, "e1242.3"))
    C("Yürüme motoru", "motor", 10, ("1", "tahrik.motor/U", "fd144.u", 6), ("2", "tahrik.motor/V", "fd144.v", 6), ("3", "tahrik.motor/W", "fd144.w", 6), ("sarı/yeşil", "tahrik.motor/PE", "fd144.pe", 6), note="Motorun uç işaretleri belgede yok, Honest'a sorulacak.", main=(None, "fd144.v"))
    C("Yürüme kodlayıcısı", "ölçü", 7, *[(f"çift {i // 2 + 1}{'b' if i % 2 else 'a'}", "tahrik.kodlayıcı/" + a, "ebx3.giriş/" + c, 0.22) for i, (a, c, _) in enumerate(enc)], ("5 V", "tahrik.kodlayıcı/5V", "ebx3.giriş/C1-3", 0.22), ("0 V", "tahrik.kodlayıcı/0V", "ebx3.giriş/C1-4", 0.22), note="Kodlayıcının türü ve fişi belgede yok. 5 V, çift hatlı (RS-422) varsayıldı, Honest'a sorulacak.")
    C("Yön açısı", "can", 6, ("siyah", "ahm36.fiş/4", "fd144.x1b/1", 0.25), ("pembe", "ahm36.fiş/5", "fd144.x1b/2", 0.25), note="CAN0 hattının sonu, 120 ohm uç direnci bu fişe takılır.")
    C("Yön motoru", "motor", 7, ("1", "tahrik.yön güç/U", "fd124.u", 1.5), ("2", "tahrik.yön güç/V", "fd124.v", 1.5), ("3", "tahrik.yön güç/W", "fd124.w", 1.5), ("sarı/yeşil", "tahrik.yön güç/PE", "fd124.pe", 1.5), note="Motorun uç işaretleri belgede yok, Honest'a sorulacak.", main=(None, "fd124.v"))
    C("Yön kodlayıcısı", "ölçü", 6, *[(f"çift {i // 2 + 1}{'b' if i % 2 else 'a'}", "tahrik.yön kodlayıcı/" + a, f"fd124.x4/{x}", 0.22) for i, (a, _, x) in enumerate(enc)], ("5 V", "tahrik.yön kodlayıcı/5V", "fd124.x4/1", 0.22), ("0 V", "tahrik.yön kodlayıcı/0V", "fd124.x4/2", 0.22), note="Kodlayıcının türü ve fişi belgede yok, Honest'a sorulacak.")
    C("Tahrik freni", "güvenlik", 5, ("kahverengi", "tahrik.fren/+", "x8.8D", 0.75), ("mavi", "tahrik.fren/-", "x8.7D", 0.75))
    C("Hız ölçüm tekeri", "ölçü", 5, *[(c, "dbv50.kablo/" + c, f"moc.enc/{n}", 0.14) for c, n in (("beyaz", 8), ("kahverengi", 15), ("pembe", 7), ("siyah", 14), ("mor", 6), ("sarı", 13), ("kırmızı", 5), ("mavi", 12))], main=(None, "moc.enc2"), note="Hız modülünün fişine kodlayıcı kablosuyla birlikte girer.")
    C("Sağ acil stop", "güvenlik", 5, ("kahverengi", "stop sağ.uç/21", "kapak fişi.üst1/1", 0.5), ("beyaz", "stop sağ.uç/11", "kapak fişi.üst1/2", 0.5), ("mavi", "stop sağ.uç/22", "kapak fişi.üst1/3", 0.5), ("siyah", "stop sağ.uç/12", "kapak fişi.üst1/4", 0.5))
    C("Sol acil stop", "güvenlik", 5, ("kahverengi", "stop sol.uç/21", "kapak fişi.üst5/13", 0.5), ("beyaz", "stop sol.uç/11", "kapak fişi.üst5/8", 0.5), ("mavi", "stop sol.uç/22", "kapak fişi.üst5/5", 0.5), ("siyah", "stop sol.uç/12", "kapak fişi.üst5/6", 0.5))
    C("Başlatma düğmesi", "güvenlik", 4, ("kahverengi", "reset.uç/13", "kapak fişi.üst2/14", 0.5), ("beyaz", "reset.uç/14", "kapak fişi.üst2/7", 0.5))
    C("Işık çizgisi", "sinyal", 4, ("kırmızı", "ışık.uç/+", "kapak fişi.üst3/9", 0.5), ("siyah", "ışık.uç/-", "kapak fişi.üst3/11", 0.5)), C("Sesli uyarı", "sinyal", 4, ("kahverengi", "buzzer.uç/+", "kapak fişi.üst4/10", 0.5), ("mavi", "buzzer.uç/-", "kapak fişi.üst4/12", 0.5))


BRIDGE = [("cpu.A1", "xtio1.A1", 0.5), ("xtio1.A1", "xtio2.A1", 0.5), ("xtio2.A1", "xtio3.A1", 0.5), ("cpu.A2", "xtio1.A2", 0.5), ("xtio1.A2", "xtio2.A2", 0.5), ("xtio2.A2", "xtio3.A2", 0.5), *[(f"e1214.{i}", f"e1214.{i + 2}", 0.5) for i in range(10, 20, 2)],
          ("e1214.V-", "e1214.8", 0.5), ("e1242.2", "e1242.4", 0.5), ("rly3.13", "rly3.23", 0.5), ("rly3.23", "rly3.61", 0.5), ("e1214.1", "e1214.10", 0.5), ("x8.5D", "x8.PEB", 1.5), ("fd144.x3-2", "fd144.x3-7", 0.5), ("dra1a.1", "dra1b.1", 1.5), ("dra1a.4", "dra1b.4", 0.5)]  # short pieces of wire between terminals of neighbours
# small parts clamped together with the wires: they join two nets on purpose, so they are not wires for check()
EXTRA = [("kapak fişi.üst1/1", "kapak fişi.üst2/14", "ek klemens A, WAGO 221-415", "Üç telin birleştiği yer, kapağın içinde. Fişe tek tel girer."), ("kapak fişi.üst1/2", "kapak fişi.üst5/8", "ek klemens B, WAGO 221-413", "İki acil stopun ortak teli."), ("kapak fişi.üst3/11", "kapak fişi.üst4/12", "ek klemens C, WAGO 221-413", "Işık ve sesin ortak eksisi."),
         ("x9.10B", "e1214.2", "direnç 10 kΩ, 0,25 W", "Şarj algılayıcının belgesi istiyor. Moxa girişi NPN bağlantıda, ortak ucu 24 V. Direncin 24 V bacağı yandaki X9'a girer, çünkü modülün ortak ucunda zaten iki tel var."),
         ("k1.yardımcı/NC", "k1.bobin/-", "direnç 6,8 kΩ, 0,5 W", "Ayna kontağı en az 5 mA ister, güvenlik girişi yaklaşık 3 mA çeker. Dirençle birlikte yaklaşık 6,5 mA geçer."),
         ("k2.yardımcı/NC", "k2.bobin/-", "direnç 6,8 kΩ, 0,5 W", "K1'deki ile aynı."),
         ("x8.8C", "x8.7C", "varistör, 24 V", "Röle frenin akımını kesince çıkan gerilimi yutar. Frenin kapanma süresi ölçülecek."),
         ("k3.bobin/+", "k3.bobin/-", "varistör, 24 V", "Kontaktörün belgesi diyot yerine varistör öneriyor."), ("k4.bobin/+", "k4.bobin/-", "varistör, 24 V", "K3'teki ile aynı."),
         ("pompa.vana2", "pompa.vana", "diyot, 100 V", "Vana kapanırken çıkan gerilimi yutar. Çizgili ucu artıya gelir."), ("pompa.röle bobini 2", "pompa.röle bobini", "diyot, 100 V", "Vanadaki ile aynı."),
         ("ahm36.fiş/4", "ahm36.fiş/5", "direnç 120 Ω", "CAN0 hattının sonu."), ("uç sağ.hat/H", "uç sağ.hat/L", "direnç 120 Ω", "CAN1 hattının sonu, sağ çatal ucundaki kartın üstünde.")]
# what an independent look at this list found: how each point was solved in the design, and what paper cannot settle
SOLVED = [("İki kontaktörün artı kabloları birbirine değerse", "K2'nin çıkış kablosu yalıtkan örgü kılıfa girer. Çizimde K1'in kablosuna en çok 6 mm yaklaşıyor, iki kablo ayrı kelepçelerle tutulacak. Ayrıca bilgisayar her açılışta K1 ve K2 açıkken yürüme sürücüsünün okuduğu gerilimin düştüğüne bakar, düşmüyorsa robotu yürütmez. Fren ve sürücü izni de ayrıca kesiliyor."),
          ("İki bobin aynı telden besleniyordu", "4 kontaklı emniyet rölesine geçildi (SICK RLY3-OSSD400). K1 ve K2'nin her biri kendi kontağından besleniyor. Bir tel 24 V'a değse bile öbür kontaktör açılır."),
          ("Pompa kontaktörü ve iniş vanası", "Vananın ve pompa rölesinin 48 V'u emniyet rölesinin dördüncü kontağından geçiyor. K3 yapışsa bile pompa durur, vana rölesi yapışsa bile çatal inmez. K3'ün yapışıp yapışmadığına her açılışta basınç sensörüyle bakılır."),
          ("Sigortasına göre ince kısa kablolar", "Hesaplandı. 63 A ana sigorta kısa devrede en çok 24.900 A²s geçiriyor, 2,5 mm² tel 82.000 A²s taşıyor. Aşırı akımı her hattın kendi sigortası keser. Yalnız fren direncinin artı teli sınırdaydı, 1,5 yerine 2,5 mm² oldu. Öbür telinde akımı direncin kendisi sınırlar. Bu kısa teller yalıtkan kılıfa girer. Sigorta değerleri üreticinin alternatif akım tablosundan, akü akımındaki değer Eaton'a sorulacak."),
          ("Akü şalteri basılıyken şarj cihazı beslemeye devam ediyordu", "Şalterin yardımcı kontaklı türü seçildi, K4'ün bobin hattı o kontaktan geçiyor. Şaltere basınca şarj ucu da açılır."),
          ("Tarayıcıların 20 ms elektrik kesintisi şartı", "Bu şart şebekeden beslenen makineler için yazılmış. Robot aküden besleniyor, kesinti beklenmiyor. SICK'e yine de sorulacak. Açılış akımı için 24 V sigortaları gecikmeli tip seçildi."),
          ("Şarj algılamanın direnci", "Moxa'nın el kitabındaki NPN bağlantısı kullanıldı: ortak uca 24 V, sinyal ile 24 V arasına 10 kΩ direnç."),
          ("Topraklama", "X8'e raya basan bir toprak klemensi eklendi. 24 V eksisi gövdeye yalnız burada bağlanır. Raylar, tarayıcı braketleri ve sürücüler birer cıvatasında dişli pulla, boyası kazınmış yerden gövdeye basar. Kablo ekranları raydaki ekran kelepçesine bağlanır. 48 V hattı gövdeye bağlanmaz."),
          ("Sistem fişinin fiyatı", "FX3-MPL000001 yaklaşık 44-54 €, maliyete eklendi."),
          ("Üst kapak fişi", "D-Sub 25 seçildi. Her uca tek tel girer, ortak teller kapağın içinde üç küçük ek klemensle birleşir.")]
OPEN = ["Akü ile ana sigorta arasındaki yaklaşık 45 cm kabloyu hiçbir sigorta korumuyor. Yalıtkan kılıfa girecek. Akünün içindeki korumanın kısa devrede ne kadar hızlı kestiği ROYPOW'a sorulacak, yeterli değilse sigorta akü kutbuna taşınacak.",
        "Şarj hattını şimdi şarj cihazının 25 A sınırı ve kısa devrede 63 A ana sigorta koruyor. Kablonun kendi 32 A sigortası için yer ve ürün seçilecek.",
        "Kinco sürücülerinin 24 V eksisi ile 48 V eksisi içeride birleşiyor mu, belgede yazmıyor. Birleşiyorsa 48 V eksisi de gövdeye bağlanmış olur, topraklama ona göre değişir. Kinco'ya sorulacak.",
        "Ana sigortanın ve yürüme sigortasının doğru akımdaki kesme değeri belgede yok, Eaton'a sorulacak.",
        "8 kabloda uç sırası ya da voltaj belgede yok ya da çelişkili, üreticilere sorulacak.",
        "Kontaktörlerin, frenin, vananın ve acil stopların gerçekten kestiği, açılış denetimleriyle birlikte masada denenecek.",
        "Güvenlik devresine makine güvenliği uzmanı bakmadı, güvenlik düzeyi hesaplanmadı."]
# inputs of a device that may stay open
IDLE = ("x8.", "x9.", "xtio1.I", "xtio2.I", "xtio3.I", "fd124.x3-", "robopad.")
FUSE = {"f24.g1": 4, "f24.g2": 4, "f24.g3": 2, "f24.g4": 2, "f24.g5": 4, "f24.g6": 4, "f3.ç1": 30, "f3.ç2": 10, "f3.ç3": 10, "f3.ç3b": 10, "f2.ç": 50, "f1.g": 63}  # A
AMP = {0.5: 6, 0.75: 9, 1: 12, 1.5: 15, 2.5: 21, 4: 28, 6: 36, 8.37: 50, 10: 50, 16: 66}  # careful values as in elektrik.py, the small ones our estimate


def device(key):
    return key.split(".")[0]


def check(cables_=None, bridge=None):
    """Follows every net through closed contacts and whole fuses. Returns faults and open points."""
    cables_, bridge = CABLES if cables_ is None else cables_, BRIDGE if bridge is None else bridge
    bad, up = [], {k: k for k in PIN}

    def root(k):
        while up[k] != k:
            up[k] = up[up[k]]
            k = up[k]
        return k

    wires = [(a, b, mm, c["ad"]) for c in cables_ for _, a, b, mm in c["damar"]] + [(a, b, mm, "köprü teli") for a, b, mm in bridge]
    for a, b, _, n in wires:
        for k in (a, b):
            if k not in PIN:
                bad.append(f"{n}: {k} diye bir uç yok")
                return bad, {}
        up[root(a)] = root(b)
    for keys in LINK:
        for k in keys[1:]:
            up[root(k)] = root(keys[0])
    nets = defaultdict(list)
    for k in PIN:
        nets[root(k)].append(k)
    used = defaultdict(list)
    for a, b, mm, n in wires:
        used[a].append((mm, n)), used[b].append((mm, n))
    for keys in nets.values():
        gives = {PIN[k]["verir"] for k in keys if PIN[k]["verir"]}
        touched = [k for k in keys if k in used]
        if not touched:
            continue
        if len(gives) > 1:
            bad.append(f"kısa devre ya da karışan sinyal: {sorted(gives)} aynı hatta, uçlar {touched[:8]}")
        for k in touched:
            if PIN[k]["ister"] and not gives & PIN[k]["ister"]:
                bad.append(f"{k} {sorted(PIN[k]['ister'])} istiyor, gelen {sorted(gives) or 'hiçbir şey'}")
        for k in keys:  # a double terminal reached only from inside counts as well
            if PIN[k]["ister"] and k not in used and gives and not gives & PIN[k]["ister"]:
                bad.append(f"{k} iç bağlantıyla yanlış hatta: {sorted(gives)}")
    for k, w in used.items():
        r, total = PIN[k]["mm"], sum(m for m, _ in w)
        socket = k.rsplit("/", 1)[0]
        if len(w) > 2:
            bad.append(f"{k}: tek deliğe {len(w)} tel")
        if r and not (r[0] <= total <= r[1] * 1.001):
            bad.append(f"{k}: {total:g} mm², uç {r[0]}-{r[1]} mm² alıyor")
        if k.startswith("rly3.") and len(w) == 2 and (w[0][0] != w[1][0] or w[0][0] > 0.5):
            bad.append(f"{k}: ikili yüksük eşit ve en çok 0,5 mm² olmalı")
    for k, p in PIN.items():
        if p["ister"] and k not in used and not k.startswith(IDLE) and not any(j in used for j in nets[root(k)] if device(j) == device(k)):
            bad.append(f"{k} boşta kaldı")
    for a, b, mm, n in wires:
        for k in (a, b):
            if k in FUSE and mm in AMP and AMP[mm] < FUSE[k]:
                bad.append(f"{n}: {mm} mm² tel {FUSE[k]} A sigortaya ince")
    return bad, {k: len(w) for k, w in used.items() if len(w) > 1}


def text(key):
    return f"{AD[device(key)]}, {PIN[key]['ad']}"


GRUP = {"48": "48 V güç", "0": "Eksi hatlar", "motor": "Motorlar", "güvenlik": "Güvenlik", "ağ": "Ağ", "can": "CAN veri hattı", "ölçü": "Kodlayıcı ve kamera", "24": "24 V ve 5 V", "toprak": "Topraklama", "sinyal": "Sensör, ışık ve vana"}


def fits(c):
    """What was compared for this cable, in words."""
    said = []
    keys = [k for q in c["damar"] for k in q[1:3]]
    ranged = [PIN[k]["mm"] for k in keys if PIN[k]["mm"] and PIN[k]["mm"] is not STUD]
    if any("/" in k for k in keys) and c["tür"] in ("ağ", "ölçü", "can"):
        said.append("fiş ve uç sırası tutuyor")
    if ranged:
        said.append("tel kalınlığı klemense uyuyor")
    said.append({"48": "hattın gerilimi iki cihaza uygun", "0": "doğru eksiye gidiyor", "24": "gerilim iki uçta uygun", "toprak": "gövdeye gidiyor", "motor": "faz sırası aynı" if len(c["damar"]) > 1 else "hattın gerilimi iki cihaza uygun"}.get(c["tür"], "çıkış ile giriş aynı türden"))
    lost = sorted({AD[device(k)] for k in keys if PIN[k]["mm"] is None and "/" not in k and "." in k and device(k) not in ("fren direnci", "pompa")})
    ask = "sorulacak" in c["not_"]
    return ("Üretici onayı bekliyor. Bilinen kadarıyla: " if ask else "Denetlendi: ") + ", ".join(said) + "." + (f" Klemensin tel aralığı belgede yok: {', '.join(lost)}." if lost else ""), ask


def table():
    twice = check()[1]
    out = []
    for c in CABLES:
        rows = []
        for color, a, b, mm in c["damar"]:
            r = [PIN[k]["mm"] for k in (a, b)]
            rows.append({"renk": color, "a": a, "aUç": PIN[a]["ad"], "b": b, "bUç": PIN[b]["ad"], "mm2": mm, **({"iki": 1} if a in twice or b in twice else {}), "aralık": [f"{q[0]:g}-{q[1]:g}".replace(".", ",") if q and q is not STUD else "" for q in r]})
        a, b = device(c["damar"][0][1]), device(c["damar"][0][2])
        out.append({"ad": c["ad"], "tür": c["tür"], "çap": c["çap"], "a": a, "aAd": AD[a], "b": b, "bAd": AD[b], "damar": rows, "grup": GRUP[c["tür"]], "uyum": fits(c)[0], **({"soru": 1} if fits(c)[1] else {}), **({"not": c["not_"]} if c["not_"] else {})})
    return out


devices()
cables()
if __name__ == "__main__":
    bad, twice = check()
    bad += [f"{p}: {k} diye bir uç yok" for a, b, p, _ in EXTRA for k in (a, b) if k not in PIN]
    ends = Counter(k for x, y in [w[1:3] for c in CABLES for w in c["damar"]] + [q[:2] for q in BRIDGE + EXTRA] for k in (x, y))
    bad += [f"{k}: küçük parçayla birlikte {n} tel" for k, n in ends.items() if n > 2]
    print(len(CABLES), "kablo,", sum(len(c["damar"]) for c in CABLES), "damar,", len(BRIDGE), "köprü teli,", len(twice), "uçta iki tel")
    print("\n".join(bad) or "hata yok")
    # the check has to notice the faults it was written for
    for what, a, b in (("artı ile eksi", "xtio1.A2", "xtio2.A1"), ("48 V sinyal girişine", "f3.ç3b", "e1214.3"), ("test çıkışı yanlış girişe", "xtio2.X2", "xtio2.I1"), ("CAN H ile L", "x9.1D", "x9.2D")):
        print("deneme,", what + ":", "yakalandı" if len(check(CABLES + [dict(ad="deneme", damar=[("", a, b, 0.5)])])[0]) > len(bad) else "KAÇTI")
    (HERE / "data/baglanti.json").write_text(json.dumps({"kablolar": table(), "köprüler": [{"a": text(a), "b": text(b), "mm2": m} for a, b, m in BRIDGE], "parçalar": [{"a": text(a), "b": text(b), "ad": p, "neden": w} for a, b, p, w in EXTRA]}, ensure_ascii=False, indent=0) + "\n")
    sys.exit(bool(bad))
