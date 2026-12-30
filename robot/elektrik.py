"""Electrics of the one-body SSLift: currents, fuses, wires, 24 V budget, what fits together and what does not, stop ways, wiring picture.
Paper design with real products, nothing was wired. Reads data/hesap.json, urunler.py and data/kablo.json, writes data/elektrik.md and elektrik.svg."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s
from urunler import ALL, GROUPS
import baglanti as b

H = json.loads((HERE / "data/hesap.json").read_text())
FULL, EMPTY = 58.4, 40.0  # battery voltage, 16 cells at 3.65 V and 2.5 V: our conclusion, the sheet does not print it
AMP = {2.5: 21, 4: 28, 6: 36, 8.4: 50, 10: 50, 16: 66, 25: 88}  # careful values, to be checked against IEC 60204-1. 8.4 is AWG 8, taken for wire that may reach 105 °C
# 24 V side, watts: usual load, all rough except where a sheet gives it
LOAD = {"bilgisayar": 40, "yönlendirici ve ağ anahtarı": 18, "üç tarayıcı": 12, "Flexi Soft": 12, "K1 ve K2 tutma": 5.2, "K3 ya da K4": 6, "röleler ve modüller": 14, "tahrik freni": 25, "iki sürücünün kumandası, en çok": 48, "ışık ve ses": 20, "5 V sensörler": 10}
PULL_IN = 100  # both C310S for 0.2 s, the safety relay closes them together. The drive brake is still shut then
aux24 = sum(LOAD.values())
assert aux24 < 240 and aux24 - LOAD["tahrik freni"] + PULL_IN < 360, "K1 and K2 may not close together"  # DDR-240 gives 150 % for 3 s
aux = aux24 / 0.91 / 48
drive = (H["kütle"]["yüklü kg"] * (s.ACC + s.G * (s.CRR + s.RAMP))) * s.SPEED / 0.75 / 48
pump = H["kaldırma"]["güç W"] / 48
CHARGE = 25
LINES = {"ana hat": (max(drive + 5.7, pump) + aux, 63, 16), "yürüme": (drive, 50, 8.4), "pompa": (pump, 30, 6), "yön": (5.7, 10, 2.5), "24 V çevirici": (aux, 10, 2.5), "şarj": (CHARGE, 63, 16)}
for k, (a, f, w) in LINES.items():
    assert a < f and a < AMP[w], (k, a, f, AMP[w])
    assert f <= AMP[w], (k, f, AMP[w])
# what each device may be fed with, volt: (lowest, highest), fed from the battery or from 24 V
FEED = [("Yürüme sürücüsü FD144S", 24, 70, 48), ("Yön sürücüsü FD124S", 24, 70, 48), ("24 V çevirici DDR-240C-24", 33.6, 67.2, 48), ("Akü şalteri ED125, B seçenekli", 0, 96, 48), ("K1, K2: C310S", 0, 60, 48), ("K3, K4: ALEV100", 12, 900, 48), ("Yarı iletken röle DRA1", 1, 100, 48),
        ("Bilgisayar J4012", 19, 54, 24), ("Yönlendirici RUTX10", 9, 50, 24), ("Ağ anahtarı TSW100", 7, 57, 24), ("Tarayıcı nanoScan3", 16.8, 30, 24), ("Güvenlik Flexi Soft", 16.8, 30, 24), ("Modüller ioLogik", 12, 36, 24), ("5 V çevirici DDR-15G-5", 9, 36, 24), ("Yön açısı AHM36", 10, 30, 24), ("Hız tekeri DBV50", 7, 30, 24), ("Basınç A-10", 8, 30, 24)]
fits = [(n, a, b, v, a <= (EMPTY if v == 48 else 24) and (FULL if v == 48 else 24) <= b, v == 24 and b < FULL) for n, a, b, v in FEED]
assert all(f[4] for f in fits)
FOUND = [
    "Bilgisayar 54 V'a, yönlendirici 50 V'a, ağ anahtarı 57 V'a kadar dayanıyor. Dolu akü 58,4 V. Üçü de aküye değil 24 V hattına bağlandı.",
    "Hidrolik ünitenin iniş vanası 48 V. 24 V veren modül onu süremez, araya yarı iletken röle kondu.",
    "Kontaktörün yardımcı kontağı en az 100 mA istiyordu, güvenlik girişi ise 3 mA. K1 ve K2 için ayna kontaklı Schaltbau C310S seçildi. Onun kontağı da 5 mA istediği için girişe paralel birer direnç eklendi.",
    "K1 ve K2'nin bobinleri çekerken 50'şer watt istiyor, ikisi birlikte çekiyor. O anda 24 V hattından yaklaşık 285 W geçiyor. Çevirici sürekli 240 W, 3 saniye boyunca 360 W veriyor.",
    "Tek motor kodlayıcısı güvenlik için yetmiyor. İkinci ve ayrı bir hız ölçüm tekeri eklendi.",
    "İki güvenlik giriş çıkış modülünün çıkışı yetmedi (10 gerekli, 8 var), üçüncü modül eklendi.",
    "Yürüme sürücüsünün klemensine en çok 8,4 mm² kablo giriyor. 10 mm² yerine 8 AWG kablo seçildi.",
    "Ağ anahtarının fişleri önündeki modüllere dayanıyordu, modül sırası 28 mm geriye alındı.",
    "Arka kameranın fişi sesli uyarıya bakıyordu, dirsekli USB-C fiş seçildi.",
    "Hız modülünün kodlayıcı fişi motor kablolarının önünü kapatıyordu, yandan çıkışlı fiş seçildi.",
    "Tel tel bakınca güvenlik röle devresinde artı ile eksinin birleştiği görüldü. Devre yeniden kuruldu.",
    "Tahrik frenini yalnız yürüme sürücüsü açıp kapatıyordu. Fren akımı artık emniyet rölesinden de geçiyor, sürücü bozulsa da fren kapanıyor.",
    "Tahrik kodlayıcısının B hattı hız modülünde yanlış uçlara gidiyordu, ayırıcının kimlik teli de eksikti. İkisi düzeltildi.",
    "Hız ölçüm tekerinin bir girişi yoktu, hız modülünün boş yarısına bağlandı.",
    "Fren direncinin ikinci teli unutulmuştu, yürüme sigortasının çıkışına bağlandı.",
    "Moxa modüllerinin uç numaraları el kitabına göre düzeltildi.",
    "Bir uca ikiden çok tel düşen yerler vardı. X8 ve X9 dağıtım klemensleri eklendi, artık klemenslerde bir uçta en çok iki tel var.",
    "Ana sigorta şalterden sonraydı, akü ile şalter arasındaki kablo korumasız kalıyordu. Sigorta akü kutbunun yanına alındı.",
    "Şarj hattı artı baraya bağlıydı, K4 yapışırsa şarj cihazı robotu beslemeye devam ederdi. Hat şalterin akü tarafına alındı.",
    "İniş vanasının artısını da eksisini de tek yarı iletken röle taşıyordu. Artık artısını emniyet rölesi, eksisini yarı iletken röle kesiyor.",
    "Tarayıcının ışık düzleminde hiçbir kablo geçmiyor, kablo yolları buna göre arandı.",
]
STOPS = [
    ("Gövde önde giderken önde ya da yanda insan", "arka ve ön köşe tarayıcıları", "K1 ve K2 bırakır, yaylı fren durdurur"),
    ("Boş giderken çatal tarafında insan", "2 ön köşe tarayıcısı çatalın üstünden bakar", "K1 ve K2, hız en çok 1,0 m/s"),
    ("Yüklüyken çatal tarafına gitme", "palet görüşü kapatır, yalnız çatal ucundaki mesafe sensörleri var, bunlar güvenlik sensörü değil", "hız modülü 0,3 m/s üstüne izin vermez, yalnız palet bırakırken"),
    ("Acil stop", "iki yanda birer düğme", "K1 ve K2, elle yeniden başlatma"),
    ("K1 ya da K2 yapışırsa", "ayna kontağı", "öbürü keser, robot yeniden başlamaz"),
    ("Elektrik kesilmesi", "", "fren kendiliğinden kapanır, valf yükü tutar"),
    ("Güvenlik durması sırasında çatal", "emniyet rölesinin dördüncü kontağı", "vananın ve pompa rölesinin elektriği kesilir, çatal olduğu yerde kalır"),
    ("Hortum kopması", "silindirin içindeki kopma vanası", "yük olduğu yerde kalır"),
    ("Fazla yük", "basınç sensörü ve emniyet valfi", "kaldırmaz, uyarır"),
]
cables = json.loads((HERE / "data/kablo.json").read_text())
tight = sorted((q["en dar dönüş mm"] / q["çap mm"], q["ad"]) for q in cables if q["en dar dönüş mm"] and q["en dar dönüş mm"] < 2 * q["çap mm"])
num = lambda v, n=0: f"{v:.{n}f}".replace(".", ",")
md = ["# SSLift tek gövde: elektrik", "", "Kağıt tasarım. Ürünler gerçek, robot yapılmadı, hiçbir şey bağlanıp denenmedi.", ""]
for g in GROUPS:
    md += [f"## {g}", "", "| Ürün | Görevi | Adet | Açık nokta |", "|---|---|---|---|"]
    md += [f"| {f'[{p['ad']}]({p['url']})' if p['url'] else p['ad']} | {p['gorev']} | {p['adet']} | {p['acik'] or '-'} |" for p in ALL if p["grup"] == g] + [""]
md += ["## Hatlar", "", "| Hat | En yüksek akım A | Sigorta A | Kablo mm² |", "|---|---|---|---|"] + [f"| {k} | {a:.0f} | {f} | {num(w, 1) if w % 1 else w} |" for k, (a, f, w) in LINES.items()]
low = {k: a * 48 / EMPTY for k, (a, _, _) in LINES.items() if k != "şarj"}  # the same power from an empty battery
assert all(a < LINES[k][1] and a < AMP[LINES[k][2]] for k, a in low.items()), low
md += ["", f"Akımlar 48 V içindir. Akü en boş hâline, 40 V'a inerse yürüme {low['yürüme']:.0f} A, ana hat {low['ana hat']:.0f} A olur, yine sigortanın altında ama pay azdır. Robot o noktaya gelmeden şarja gider.", "", "Yürürken kaldırma yapılmaz, bu yüzden ana hatta ikisi toplanmaz. Şarj hattında akımı şarj cihazı sınırlar (25 A), kısa devrede ana sigorta keser. Kablosu bu yüzden 16 mm²."]
md += ["", "## 24 V bütçesi", "", "| Tüketen | W |", "|---|---|"] + [f"| {k} | {num(v, 0 if v == int(v) else 1)} |" for k, v in LOAD.items()] + [f"| Toplam | {num(aux24)}, çevirici 240 veriyor |", "", "Değerlerin çoğu tahmin, prototipte ölçülecek."]
md += ["", "## Gerilim uyumu", "", f"Akü boşken {num(EMPTY)} V, doluyken {num(FULL, 1)} V alındı (16 hücreden hesap, belgede yazmıyor).", "", "| Cihaz | Dayandığı V | Bağlandığı hat |", "|---|---|---|"] + [f"| {n} | {num(a, 1 if a % 1 else 0)}-{num(b, 1 if b % 1 else 0)} | {'akü' if v == 48 else '24 V'}{', aküye bağlansa yanardı' if burn and b >= 48 else ''} |" for n, a, b, v, _, burn in fits]
md += ["", "## Çizerken bulunan uyumsuzluklar ve çözümü", ""] + [f"- {t}" for t in FOUND]
md += ["", "## İncelemede bulunan noktalar ve çözümü", "", "Bağlantı listesi ikinci bir gözle, belgelerle karşılaştırılarak incelendi. Bulunan noktalar tasarımda böyle çözüldü. Hiçbiri daha gerçek parçayla denenmedi.", "", "| Nokta | Çözüm |", "|---|---|"] + [f"| {p} | {c} |" for p, c in b.SOLVED]
md += ["", "## Prototipten önce kalanlar", ""] + [f"- {t}" for t in b.OPEN]
md += ["", "## Durma yolları", "", "| Olay | Gören | Sonuç |", "|---|---|---|"] + [f"| {a} | {b or '-'} | {c} |" for a, b, c in STOPS]
md += ["", "Standart metinleri (ISO 3691-4, ISO 13849-1) okunmadı. Güvenlik düzeyi hesaplanmadı.", "", "## Kablolar", "", f"{len(cables)} kablo ve boru, toplam {num(sum(q['boy mm'] for q in cables) / 1000)} m. Boylar çizimden, sipariş verirken %10 pay eklenmeli."]
if tight:
    md += ["", "Dönüşü dar kalanlar (yarıçap, çapın 2 katından az). Prototipte yumuşak silikon kabloyla denenecek ya da yeri açılacak: " + ", ".join(f"{n} ({num(r, 1)} kat)" for r, n in tight) + "."]
md += ["", "Hangi telin hangi uca girdiği [kablo rehberinde](kablo-rehberi.md) yazıyor.", "", "| Kablo | Nereden | Nereye | Kalınlık mm | Boy m |", "|---|---|---|---|---|"] + [f"| {q['ad']} | {q['nereden'] or '-'} | {q['nereye'] or '-'} | {num(q['çap mm'], 1)} | {num(q['boy mm'] / 1000, 2)} |" for q in cables]
(HERE / "data/elektrik.md").write_text("\n".join(md) + "\n")

# cable guide: every wire with both of its terminals
T, size = b.table(), {q["ad"]: q["boy mm"] / 1000 for q in cables}
bad, twice = b.check()
assert not bad, bad
mm = lambda v: f"{v:g}".replace(".", ",")
asked = [q for q in T if q.get("soru")]
g = ["# SSLift kablo rehberi", "", f"{len(T)} kablo, {sum(len(q['damar']) for q in T)} damar ve {len(b.BRIDGE)} kısa köprü teli. Her damarın iki ucu, rengi ve kalınlığı yazıyor.", "",
     "Kağıt üstünde denetlendi, hiçbir şey bağlanıp denenmedi. Denetim şuna bakıyor: her uç istediği gerilimi alıyor mu, iki ayrı kaynak aynı hatta birleşiyor mu, tel klemense sığıyor mu, sigorta teli koruyor mu, bir uçta ikiden çok tel var mı.", "",
     f"Bir uca iki tel giren {len(twice)} yerde ikili yüksük kullanılır. Tabloda bu damarların yanında * var. Bu sayıya cıvataya basılan pabuçlar ve çevirici sigortasının iki telli çıkışı girmiyor, onlar tabloda \"ikinci pabuç\" ya da \"ikinci tel\" diye yazıyor.", ""]
g += ["## Üreticiye sorulacaklar", ""] + [f"- {q['ad']}: {q['not']}" for q in asked] + [""]
for group in dict.fromkeys(q["grup"] for q in T):
    g += [f"## {group}", ""]
    for q in (q for q in T if q["grup"] == group):
        long = size.get(q["ad"])
        g += [f"### {q['ad']}", "", f"{q['aAd']} ile {q['bAd']} arası. Dış çap {mm(q['çap'])} mm" + (f", boy {num(long, 2)} m." if long else "."), "", f"| Damar | {q['aAd']} | {q['bAd']} | mm² |", "|---|---|---|---|"]
        g += [f"| {d['renk']}{' *' if d.get('iki') else ''} | {d['aUç']} | {d['bUç']} | {mm(d['mm2'])} |" for d in q["damar"]] + ["", q["uyum"] + (f" {q['not']}" if q.get("not") else ""), ""]
g += ["## Köprü telleri", "", "| Nereden | Nereye | mm² |", "|---|---|---|"] + [f"| {b.text(x)} | {b.text(y)} | {mm(m)} |" for x, y, m in b.BRIDGE]
g += ["", "## Uçlara takılan küçük parçalar", "", "| Parça | Bir ucu | Öbür ucu | Neden |", "|---|---|---|---|"] + [f"| {p} | {b.text(x)} | {b.text(y)} | {w} |" for x, y, p, w in b.EXTRA]
g += ["", "## Prototipten önce kalanlar", ""] + [f"- {t}" for t in b.OPEN]
g += ["", "## Kaynak belgeler", ""] + [f"- [{k}]({v})" for k, v in b.KAYNAK.items()]
(HERE / "data/kablo-rehberi.md").write_text("\n".join(g) + "\n")

# wiring picture
W, HH = 1240, 760
red, black, yellow, blue, green = "#ff6a5e", "#8d96a3", "#f2b705", "#58b7ff", "#57d08a"
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HH}" font-family="Manrope,system-ui,sans-serif" role="img" aria-label="SSLift elektrik şeması"><rect width="{W}" height="{HH}" fill="#14171c"/>']
def box(x, y, w, t, sub, c="#23272e", h=58):
    out.append(f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{c}" stroke="#4a515c"/><text x="{x + w / 2}" y="{y + 25}" text-anchor="middle" font-weight="700" fill="#fff" font-size="15">{t}</text><text x="{x + w / 2}" y="{y + 44}" text-anchor="middle" fill="#c3c9d2" font-size="12.5">{sub}</text></g>')
def wire(pts, c, w=3, dash=False):
    out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{" stroke-dasharray=\"7 6\"" if dash else ""}/>')
def label(x, y, t):
    out.append(f'<text x="{x}" y="{y}" fill="#c3c9d2" font-size="13">{t}</text>')
SAFE, CUT = "#4d3c06", "#5b1a1a"
# power, left to right
wire("150,59 180,59", red, 5); wire("310,59 340,59", red, 5); wire("470,59 520,59", red, 5); wire("495,59 495,309 520,309", red, 5); wire("495,139 520,139", red, 4); wire("150,224 180,224", red, 4)
wire("690,59 730,59", red, 5); wire("710,59 710,139 730,139", red, 3); wire("900,59 990,59", red, 5); wire("900,139 950,139 950,84 990,84", red, 3)
wire("690,139 700,139 700,190 990,190", red, 4); wire("690,309 730,309", red, 4); wire("310,224 325,224 325,59", red, 4)
# 24 V spreads
wire("900,309 960,309", yellow, 4); wire("960,280 960,637", yellow, 3)
for y in (280, 362, 444, 526, 608):
    wire(f"960,{y} 990,{y}", yellow, 3)
wire("815,338 815,400", yellow, 3)
# signals
wire("150,430 200,430 200,455 240,455", blue, 2.5, True); wire("150,512 240,512 240,484", blue, 2.5, True); wire("150,594 215,594 215,470 240,470", blue, 2.5, True)
wire("335,425 335,390 470,390 470,95 600,95 600,88", blue, 2.5, True); wire("430,470 480,470 480,168 560,168", blue, 2.5, True)
wire("730,430 712,430 712,100 760,100 760,88", green, 2.5, True); wire("712,168 760,168", green, 2.5, True)
wire("430,440 730,440", blue, 2.5, True); wire("815,458 815,520", blue, 2.5, True); wire("730,550 690,550", blue, 2.5, True); wire("730,632 710,632 710,550", blue, 2.5, True)
box(20, 30, 130, "Akü", "51,2 V, 105 Ah"); box(180, 30, 130, "Ana sigorta", "63 A, 16 mm²"); box(340, 30, 130, "Akü şalteri", "kırmızı düğme", CUT)
box(520, 30, 170, "K1 ve K2", "yürümeyi keser", CUT); box(520, 110, 170, "Sigorta 30 A, K3", "kaldırmayı keser", CUT); box(180, 195, 130, "K4", "şarj ucunu açar", CUT); box(520, 280, 170, "Sigorta 10 A", "24 V hattı")
box(20, 195, 130, "Şarj kontakları", "arkada, 25 A"); box(730, 30, 170, "Sigorta, FD144S", "yürüme sürücüsü"); box(730, 110, 170, "Sigorta, FD124S", "yön sürücüsü")
box(990, 30, 230, "HW210 tahrik", "yürüme 1 kW, yön 200 W, fren", h=76); box(990, 161, 230, "Hidrolik ünite", "0,8 kW pompa, 48 V iniş vanası"); box(730, 280, 170, "48/24 V çevirici", "240 W, 8 sigortalı yol")
box(990, 251, 230, "Fren, ışık, ses", "freni emniyet rölesi keser"); box(990, 333, 230, "Tarayıcılar ve Flexi Soft", "24 V", SAFE); box(990, 415, 230, "Wi-Fi ve ağ", "RUTX10, TSW100"); box(990, 497, 230, "Giriş çıkış modülleri", "ioLogik E1242, E1214"); box(990, 579, 230, "5 V çevirici", "çatal ucu, dönüş ölçer")
box(20, 401, 130, "3 tarayıcı", "çevreyi görür", SAFE); box(20, 483, 130, "2 acil stop", "ve başlatma", SAFE); box(20, 565, 130, "2 hız ölçümü", "motor ve ayrı teker", SAFE)
box(240, 425, 190, "Flexi Soft", "güvenlik kontrolcüsü", SAFE); box(730, 400, 170, "Bilgisayar", "J4012, 24 V"); box(730, 521, 170, "Kameralar", "palet ve arka"); box(730, 603, 170, "CAN sensörleri", "uçlar, dönüş, yön açısı"); box(520, 521, 170, "Moxa modülleri", "basınç, yükseklik")
wire("40,722 85,722", red, 5); label(95, 727, "akü gücü"); wire("230,722 275,722", yellow, 4); label(285, 727, "24 V ve 5 V"); wire("430,722 475,722", blue, 2.5, True); label(485, 727, "sinyal, ağ, USB"); wire("660,722 705,722", green, 2.5, True); label(715, 727, "CAN, motor komutu")
out.append("</svg>")
(HERE / "elektrik.svg").write_text("\n".join(out))
if __name__ == "__main__":
    print({k: (round(a, 1), f, w) for k, (a, f, w) in LINES.items()}, "24 V:", round(aux24), "W", "dar dönüş:", [(round(r, 1), n) for r, n in tight])
