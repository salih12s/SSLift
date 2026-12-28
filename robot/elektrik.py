"""Electrics of the one-body SSLift: products, currents, fuses, wires, stop ways, wiring picture. Paper design, nothing was wired.
Writes data/elektrik.md and elektrik.svg. S = from a source that was opened, A = our assumption."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

H = json.loads((HERE / "data/hesap.json").read_text())
SICK = "https://www.sick.com/media/pdf/"
PRODUCTS = [  # duty, product, number, size mm, source, open point
    ("Tahrik ve yön", "Honest HW210-SM1000-48-B: 1 kW, 210 mm teker, 700 kg, 6 Nm yaylı fren", 1, "277 yüksek, dönme yarıçapı 175", "https://www.hagvwheel.com/products/hw210-horizontal-drive-wheel.html", "kısa süreli en yüksek kuvvet yazmıyor, 2,5 kat varsayıldı"),
    ("Hidrolik ünite", "Bucher YBZ5-E1.0W9T2: 48 V, 0,8 kW, 160 bar, 1 l depo, kendi rölesi ve iniş vanası", 1, "312 x 86 x 173", "https://www.bucherhydraulics.com/datacat/files/Produkte/Hydroaggregate/KompaktaggregateWuxi/images/PalletTruck/PalletTruckUnit1-808-P-000105-en.pdf", "akım eğrisi yok, verim %60 varsayıldı"),
    ("Akü", "ROYPOW S51105L-B: 51,2 V 105 Ah LiFePO4", 1, "490 x 334 x 235, 50 kg", "https://www.supercharge.com.au/wp-content/uploads/2026/05/S51105L-B-Datasheet-2026.pdf", "CAN hattı belgede yazmıyor"),
    ("Yürüme sürücüsü", "Kinco FD144S, CANopen: 30 A, tepe 120 A", 1, "200 x 106 x 37", "https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011797_-_FD144S_Series_Spec_Sheet.pdf", "HW210 motoruyla uyumu üreticiye sorulacak"),
    ("Yön sürücüsü", "Kinco FD124S, CANopen: 12 A", 1, "141 x 89 x 26", "https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011795_-_FD124S_Series_Spec_Sheet.pdf", "aynı soru"),
    ("Güvenlik tarayıcısı", "SICK nanoScan3 Pro I/O, 2 ön köşe ve 1 arka köşe", 3, "107 x 118 x 80", SICK + "0/80/980/dataSheet_NANS3-CAAZ30AN1_1100334_en.pdf", "navigasyon için ölçüm verisi vermesi doğrulanacak"),
    ("Güvenlik kontrolcüsü", "SICK Flexi Soft: CPU, hız modülü, 2 giriş çıkış modülü", 1, "92 x 121 x 97", SICK + "5/45/645/dataSheet_FX3-CPU130012_1050616_en.pdf", ""),
    ("Bilgisayar", "Seeed reComputer Robotics J4012", 1, "130 x 120 x 66", "https://files.seeedstudio.com/Bazaar/product_pdf/114110310.pdf", ""),
    ("Palet kamerası", "Orbbec Gemini 335L, kaldırma kızağının önünde", 1, "124 x 29 x 27", "https://store.orbbec.com/products/gemini-335l", "palet yüklüyken görüşü kapalı"),
    ("48/24 V çevirici", "Mean Well DDR-240C-24", 1, "40 x 125 x 114", "https://www.meanwell.com/Upload/PDF/DDR-240/DDR-240-SPEC.PDF", ""),
    ("Kontaktör K1, K2, K3", "Altran ALEV100", 3, "54 x 40 x 53", "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf", "yardımcı kontağın türü yazmıyor"),
    ("Acil stop", "Schneider XB4BS8444, iki yanda", 2, "40 x 47 x 82", "https://media.distrelec.com/Web/Downloads/_t/ds/XB4BS8444_eng_tds.pdf", ""),
    ("Hortum kopma vanası", "Hydac RBE, silindirin girişinde", 1, "küçük", "https://www.hydac.com/shop/en/710097", "ayar değeri istenecek"),
    ("Çatal ucu sensörü", "mesafe sensörü, her uçta bir tane, 45° ve 0,55 m görüş", 2, "88 x 17 x 5 yer", "", "ürün seçilmedi, güvenlik sensörü değil"),
    ("Dönüş ölçer", "jiroskop, gövdenin içinde", 1, "küçük", "", "ürün seçilmedi, simülasyonda 0,05 °/s kayma varsayıldı"),
    ("Yük ölçümü ve kaldırma yüksekliği", "basınç sensörü ve kızakta mesafe sensörü", 1, "küçük", "", "ürün seçilmedi"),
]
AMP = {2.5: 21, 4: 28, 6: 36, 10: 50, 16: 66, 25: 88}  # A: careful values, to be checked against IEC 60204-1
aux = H["akü"]["24 V hattı W"] / 0.91 / 48
drive = (H["kütle"]["yüklü kg"] * (s.ACC + s.G * (s.CRR + s.RAMP))) * s.SPEED / 0.75 / 48
pump = H["kaldırma"]["güç W"] / 48
LINES = {"ana": (max(drive + 5.7, pump) + aux, 63, 16), "yürüme": (drive, 50, 10), "pompa": (pump, 30, 6), "yön": (5.7, 10, 2.5), "24 V çevirici": (aux, 10, 2.5)}
for k, (a, f, w) in LINES.items():
    assert a < f <= AMP[w], (k, a, f, AMP[w])
STOPS = [
    ("Gövde önde giderken önde ya da yanda insan", "arka ve ön köşe tarayıcıları", "K1 ve K2 bırakır, yaylı fren durdurur"),
    ("Boş giderken çatal tarafında insan", "2 ön köşe tarayıcısı çatalın üstünden bakar", "K1 ve K2, hız en çok 1,0 m/s"),
    ("Yüklüyken çatal tarafına gitme", "palet görüşü kapatır, yalnız çatal ucundaki mesafe sensörleri var, bunlar güvenlik sensörü değil", "hız modülü 0,3 m/s üstüne izin vermez, yalnız palet bırakırken"),
    ("Acil stop", "iki yanda birer düğme", "K1 ve K2, elle yeniden başlatma"),
    ("Elektrik kesilmesi", "", "fren kendiliğinden kapanır, valf yükü tutar"),
    ("Hortum kopması", "silindirin içindeki kopma vanası", "yük olduğu yerde kalır"),
    ("Fazla yük", "basınç sensörü ve emniyet valfi", "kaldırmaz, uyarır"),
]
md = ["# SSLift tek gövde: elektrik (kağıt tasarım)", "", "| Görev | Ürün | Adet | Ölçü mm | Açık nokta |", "|---|---|---|---|---|"]
md += [f"| {d} | {f'[{p}]({u})' if u else p} | {n} | {z} | {o or '-'} |" for d, p, n, z, u, o in PRODUCTS]
md += ["", "| Hat | En yüksek akım A | Sigorta A | Kablo mm² |", "|---|---|---|---|"] + [f"| {k} | {a:.0f} | {f} | {w} |" for k, (a, f, w) in LINES.items()]
md += ["", "Yürürken kaldırma yapılmaz, bu yüzden ana hatta ikisi toplanmaz.", "", "| Olay | Gören | Sonuç |", "|---|---|---|"] + [f"| {a} | {b or '-'} | {c} |" for a, b, c in STOPS]
md += ["", "Standart metinleri (ISO 3691-4, ISO 13849-1) okunmadı. Güvenlik düzeyi hesaplanmadı."]
(HERE / "data/elektrik.md").write_text("\n".join(md) + "\n")

# wiring picture
box = lambda x, y, w, t, sub, c="#23272e": f'<g><rect x="{x}" y="{y}" width="{w}" height="62" rx="7" fill="{c}" stroke="#4a515c"/><text x="{x + w / 2}" y="{y + 27}" text-anchor="middle" font-weight="700" fill="#fff" font-size="16">{t}</text><text x="{x + w / 2}" y="{y + 47}" text-anchor="middle" fill="#c3c9d2" font-size="13">{sub}</text></g>'
wire = lambda pts, c, w=3, d="": f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" {d}/>'
P, V, S = "#ff6a5e", "#f2b705", "#58b7ff"
dash = 'stroke-dasharray="7 6"'
label = lambda x, y, t: f'<text x="{x}" y="{y}" fill="#c3c9d2" font-size="13">{t}</text>'
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 590" font-family="Manrope,system-ui,sans-serif" role="img" aria-label="SSLift elektrik şeması"><rect width="1180" height="590" fill="#14171c"/>',
    wire("180,81 230,81", P, 5), wire("390,81 440,81", P, 5), wire("415,81 415,181 440,181", P, 5), wire("415,181 415,281 440,281", P, 5),
    wire("620,81 690,81", P, 5), wire("655,81 655,161 690,161", P), wire("880,81 950,81", P, 5), wire("880,161 915,161 915,111 950,111", P), wire("620,181 640,181 640,241 950,241", P, 4),
    wire("620,281 640,281 640,331 690,331", V), wire("620,281 640,281 640,421 690,421", V), wire("880,331 950,331", V),
    wire("230,441 200,441 200,121 505,121 505,112", S, 2.5, dash), wire("390,441 415,441 415,341 600,341 600,212", S, 2.5, dash), wire("180,361 205,361 205,430 230,430", S, 2.5, dash), wire("180,441 230,441", S, 2.5, dash), wire("180,521 205,521 205,452 230,452", S, 2.5, dash),
    wire("690,441 390,461", S, 2.5, dash), wire("950,421 880,421", S, 2.5, dash), wire("785,390 785,372 668,372 668,95 690,95", S, 2.5, dash),
    box(20, 50, 160, "Akü", "51,2 V, 105 Ah"), box(230, 50, 160, "Ana sigorta", "63 A, 16 mm²"), box(440, 50, 180, "K1 ve K2", "hareketi keser", "#5b1a1a"), box(440, 150, 180, "K3", "kaldırmayı keser", "#5b1a1a"), box(440, 250, 180, "48/24 V çevirici", "240 W, 10 A sigorta"),
    box(690, 50, 190, "Yürüme sürücüsü", "50 A sigorta"), box(690, 130, 190, "Yön sürücüsü", "10 A sigorta"), box(950, 50, 210, "HW210 tahrik", "1 kW, fren, yön motoru"), box(950, 210, 210, "Hidrolik ünite", "0,8 kW, 30 A sigorta"),
    box(690, 300, 190, "Fren, ışık, ses", "24 V"), box(950, 300, 210, "Sensörler", "basınç, yükseklik"), box(690, 390, 190, "Bilgisayar", "yolu ve paleti bulur"), box(950, 390, 210, "Palet kamerası", "kızağın önünde"),
    box(20, 330, 160, "3 tarayıcı", "çevreyi görür", "#4d3c06"), box(20, 410, 160, "2 acil stop", "iki yanda", "#4d3c06"), box(20, 490, 160, "2 çatal ucu", "yakını görür", "#4d3c06"), box(230, 410, 160, "Güvenlik", "Flexi Soft", "#4d3c06"),
    wire("440,540 490,540", P, 5), label(500, 545, "48 V güç"), wire("590,540 640,540", V), label(650, 545, "24 V"), wire("720,540 770,540", S, 2.5, dash), label(780, 545, "sinyal ve veri"), "</svg>"]
(HERE / "elektrik.svg").write_text("\n".join(svg))
print({k: (round(a, 1), f, w) for k, (a, f, w) in LINES.items()})
