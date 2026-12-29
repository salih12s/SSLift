"""What one SSLift prototype costs in parts. Bought products from urunler.py, own parts from the weights of the drawing, screws from civata.py.
maliyet.py     writes data/maliyet.json and data/maliyet.md
Prices without tax. Low and high side by side. Almost no real offer was asked for: this is a budget, not a quote."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import parca
from cizim import Rope
from civata import screws
from urunler import ALL, GROUPS, STATION, product

TRY, DAY = 55.1446, "28.12.2026"  # ECB
SPARE = 0.15  # broken, wrong and forgotten things (A)
CUT = 1.25  # sheet that is paid for against the finished part (A)
HOUR = (25, 50)  # euro, CNC work in Turkey (A)
# own parts: what they are, their names, euro per kg for cut, bent and welded steel (A), CNC hours (A)
OWN = [
    ("Şasi: lazer kesim S355 sac, kaynak", "akü tabanı|orta duvar|şasi yan sacı|ön duvar|akü yan sacı|teker rafı|arka duvar|ray kolu yatağı|raf ucu|silindir ayağı|akü tutucu|ön köşe sacı|kapak ayağı|kol kulağı|yay üstü|yan teker takozu|pompa ayağı", (5, 10), (8, 14)),
    ("Çatallar ve kızak: S355, kaynaktan sonra işlenir", "çatal|kaldırma kızağı|makara plakası|kızak kapağı|çatal ucu düğümü|kızak yan pabucu", (5, 10), (14, 24)),
    ("Kollar, çubuklar ve tahrik kolu: S700 ve S355, işlenir", "tahrik kolu|kaldırma kolu|çekme çubuğu|kızak rayı|pim kilidi|teker yan sacı", (4, 8), (24, 40)),
    ("Miller ve pimler: 42CrMo4, torna", "kol mili|arka makara mili|tahrik kolu mili|arka kol makarası|teker mafsal mili|çubuk pimi|makara mili ucu|makara mili|yay göbeği", (6, 12), (8, 14)),
    ("Braketler ve raflar: ince sac, büküm", "tarayıcı braketi|kontaktör rafı|ağ rafı|bilgisayar rafı|sürücü köprüsü|şalter braketi|şarj braketi|arka kontaktör rafı|kamera braketi|ağ kelepçesi|yan teker tablası", (12, 25), (2, 4)),
]
COVER = "üst kapak|üst kaplama|arka alt kapak|çatal lastiği|arka panel|arka etek|ön etek|ön köşe kapağı|yarık tabanı|tarayıcı yuvası|akü tutucu lastiği|çatal kırmızı şeridi|yazı|arka kamera"
MISSING = ["KDV, gümrük ve kargo", "Montaj, kablolama ve yazılım işçiliği", "Kaynak bağlama aparatı, takım ve ölçü aletleri", "Yağ, boya hazırlığı, küçük sarf malzeme", "Güvenlik belgelendirmesi (CE, ISO 3691-4) ve testler", "Bozulan prototip parçaları için ikinci tur", "Palet, fabrika kurulumu ve yazılım lisansları"]


def build():
    rows = [{"grup": p["grup"], "ad": p["ad"], "adet": p["adet"], "az": p["fiyat"][0] * p["adet"], "çok": p["fiyat"][1] * p["adet"], "işaret": p["isaret"]} for p in sorted(ALL, key=lambda p: GROUPS.index(p["grup"]))]
    own, area = {}, 0
    for p in parca.load():
        if p["g"] == "pallet" or product(p) or isinstance(p["s"], Rope) or p["n"].startswith("cıvata") or p["n"] == "kızak rayı pimi":
            continue
        q = own.setdefault(p["n"], [0, 0])
        q[0] += p["kg"]
        q[1] += p["s"].Area() / 1e6
    made = "Bizim parçalar"
    for name, names, rate, hours in OWN:
        kg = 0
        for n in names.split("|"):
            q = own.pop(n, None)
            if q:
                kg += q[0]
                area += q[1]
        rows.append({"grup": made, "ad": name, "adet": 1, "kg": round(kg, 1), "az": kg * CUT * rate[0] + hours[0] * HOUR[0], "çok": kg * CUT * rate[1] + hours[1] * HOUR[1], "işaret": "T"})
    for n in COVER.split("|"):
        own.pop(n, None)
    if own:
        raise SystemExit(f"bu parçaların maliyeti yok: {list(own)}")
    rows.append({"grup": made, "ad": f"Toz boya, {area:.1f} m²", "adet": 1, "az": max(60, area * 8), "çok": max(120, area * 20), "işaret": "T"})
    rows.append({"grup": made, "ad": "Dış kapaklar: ASA, büyük boy 3D baskı ve boya, kauçuk kaplamalar", "adet": 1, "az": 500, "çok": 1200, "işaret": "T"})
    for r in rows:
        r["az"], r["çok"] = round(r["az"]), round(r["çok"])
    low, high = (sum(r[k] for r in rows) for k in ("az", "çok"))
    gap = [round(SPARE * v) for v in (low, high)]
    total = [low + gap[0], high + gap[1]]
    seen = {m: sum((r["az"] + r["çok"]) / 2 for r in rows if r["işaret"] == m) / ((low + high) / 2) for m in "SBT"}
    ask = sorted((r for r in rows if r["işaret"] != "S"), key=lambda r: -(r["çok"] - r["az"]))[:6]
    return {"satırlar": rows, "gruplar": {g: [sum(r[k] for r in rows if r["grup"] == g) for k in ("az", "çok")] for g in dict.fromkeys(r["grup"] for r in rows)}, "yedek": gap, "toplam": total, "toplam TL": [round(v * TRY, -3) for v in total], "istasyon": [{"ad": p["ad"], "az": p["fiyat"][0], "çok": p["fiyat"][1], "işaret": p["isaret"]} for p in STATION], "fiyat güveni": {k: round(v, 2) for k, v in seen.items()}, "ilk sorulacak": [r["ad"] for r in ask], "dahil değil": MISSING, "vidalar": screws(), "kur": f"1 € = {TRY} TL, ECB {DAY}"}


if __name__ == "__main__":
    d = build()
    (HERE / "data/maliyet.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    n = lambda v: f"{v:,.0f}".replace(",", ".")
    kind = {"S": "bu ürün için görülen fiyat", "B": "benzer ürün için görülen fiyat", "T": "bizim tahminimiz"}
    t = ["# SSLift: bir prototipin parça maliyeti", "", f"Teklif değil, bütçe hesabı. KDV hariç. {d['kur']}.", "", f"**{n(d['toplam'][0])} - {n(d['toplam'][1])} €** ({n(d['toplam TL'][0])} - {n(d['toplam TL'][1])} TL), %15 yedek pay içinde.", "", "| Grup | En az € | En çok € |", "|---|---|---|"]
    t += [f"| {g} | {n(a)} | {n(b)} |" for g, (a, b) in d["gruplar"].items()] + [f"| Yedek pay %15 | {n(d['yedek'][0])} | {n(d['yedek'][1])} |", f"| **Toplam** | **{n(d['toplam'][0])}** | **{n(d['toplam'][1])}** |", ""]
    t += ["Fiyatların dayanağı: " + ", ".join(f"%{100 * d['fiyat güveni'][k]:.0f} {kind[k]}" for k in "SBT") + ".", "", "## Kalemler", "", "| Kalem | Adet | En az € | En çok € | Dayanak |", "|---|---|---|---|---|"]
    t += [f"| {r['ad']}{f' ({r['kg']} kg)'.replace('.', ',') if 'kg' in r else ''} | {r['adet']} | {n(r['az'])} | {n(r['çok'])} | {r['işaret']} |" for r in d["satırlar"]]
    t += ["", "S: " + kind["S"] + ". B: " + kind["B"] + ". T: " + kind["T"] + ".", "", "## Şarj istasyonu, ayrıca", "", *[f"- {r['ad']}: {n(r['az'])} - {n(r['çok'])} €" if r["az"] != r["çok"] else f"- {r['ad']}: {n(r['az'])} €" for r in d["istasyon"]]]
    t += ["", "## Fiyatı ilk sorulacaklar", "", *[f"- {a}" for a in d["ilk sorulacak"]], "", "## Bu hesapta olmayanlar", "", *[f"- {a}" for a in MISSING], "", "## Cıvatalar", "", "| Cıvata | Adet |", "|---|---|", *[f"| {a} | {b} |" for a, b in sorted(d["vidalar"].items())]]
    (HERE / "data/maliyet.md").write_text("\n".join(t) + "\n")
    print("\n".join(t[:62]))
