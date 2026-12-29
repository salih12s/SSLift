"""Can the one-body SSLift be put together? Order of the steps, and for each step: do its parts reach their place along one straight way,
past everything that is already there, and does a key reach every bolt.
montaj.py           writes data/montaj.json for the page. Two processes. Cables bend and are not checked on their way in.
Nothing was built: this checks the drawing."""
import json
import math
import sys
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec as s

DOWN, UP, REAR, FRONT = (0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)  # way a part travels; REAR: it comes from the fork side
IN = "ic"  # from both sides towards the middle
OUT = "dis"  # from the middle of a fork to its two walls, there are 30 mm of room
HOOK = "kanca"  # down, then 12 mm to the right into the slots of the wall
EACH = "tek tek"  # several strips: those along the sides from outside, the rear one from behind
FLAT = "kilit"  # along the flat of its pin, with the lever hanging down: from below
BAR = "cubuk"  # up through the open bottom of the fork, sideways behind its lip and up into its pocket
S = lambda ad, metin, yol, uzak=420, bak=None, **what: dict(ad=ad, metin=metin, yol=yol, uzak=uzak, bak=bak, **what)
STEPS = [
    S("Şasi", "Lazerle kesilen saclar kaynaklanır. Kaynaktan sonra ray ve pim yüzeyleri tek bağlamada işlenir, sonra boyanır.", DOWN, names={"şasi yan sacı", "ön köşe sacı", "teker rafı", "raf ucu", "akü yan sacı", "ön duvar", "orta duvar", "akü tabanı", "arka duvar", "silindir ayağı", "kapak ayağı"}),
    S("Kızak rayları", "İki çelik ray ön duvara 12 adet M8 cıvata ve 6 geçme pimle bağlanır. Çatallar bu raylarda kayar.", REAR, bak=[-150, 25], names={"kızak rayı", "kızak rayı pimi", "ray kolu yatağı"}, joints={"kızak rayı"}),
    S("Yan tekerler", "İki döner teker alttan takılır, dörder M8 cıvata.", UP, bak=[-60, 8], names={"yan teker takozu", "yan teker tablası"}, groups={"CasL", "CasR"}, joints={"yan teker"}),
    S("Tahrik ünitesi", "Tahrik ünitesi koluna tezgâhta bağlanır, ikisi birlikte üstten iner.", DOWN, bak=[-60, 35], names={"tahrik kolu", "tahrik kolu burcu"}, groups={"Steer"}, units={"tahrik"}, joints={"tahrik ünitesi"}),
    S("Kol milleri ve kulaklar", "Kolun iki mili ve yayların bastığı kulaklar yandan girer.", IN, 260, [-60, 25], names={"tahrik kolu mili", "kol kulağı"}, joints={"tahrik kolu mili", "kol kulağı"}),
    S("Baskı yayları", "Yaylar ve küçük silindirler tahrik tekerini yere bastırır.", IN, 260, [-60, 25], names={"yay üstü", "baskı silindiri", "baskı yayı", "yay göbeği"}, joints={"yay üstü"}),
    S("Kaldırma silindiri", "Silindir üstten yuvasına oturur. İçinde hortum kopma vanası var. Yanına kaldırma yüksekliğini telle ölçen sensör bağlanır.", DOWN, bak=[-160, 30], names={"kaldırma silindiri", "kaldırma mili"}, units={"kopma", "çizgi"}, joints={"yükseklik sensörü"}),
    S("Çatallar ve kızak", "Önce arka makaralar şasideki yuvalarına konur. Sonra çatallı kızak rayların üstünden iner ve silindirin miline bağlanır. Robot sehpanın üstündedir.", DOWN, bak=[-150, 30], names={"arka kol makarası", "makara burcu"}, groups={"Lift"}, joints={"kaldırma mili", "kızak kapağı"}, ways={"arka kol makarası": IN, "makara burcu": IN}, ilk=["arka kol makarası", "makara burcu"]),
    S("Çekme çubukları", "Çubuklar çatalın altından girer ve yana kayıp yerine oturur.", UP, bak=[-150, 10], names=set(), groups={"Rod", "Slot"}, ways={"çekme çubuğu": BAR, "çubuk burcu": BAR}),
    S("Kollar ve yük tekerleri", "Kollar ve ikişer yük tekeri tezgâhta birleşir, alttan yerine kalkar ve çubukları iki yandan kavrar.", UP, bak=[-150, 10], names=set(), groups={"LevF", "LevR", "Pair"}, joints={"yük tekeri aksı"}),
    S("Kol pimleri", "Çatal vinçle en üste kaldırılır, böylece miller açıkta kalır. Büyük miller yandan, küçük pimler içeriden sürülür. Her birini ayrı bir vida tutar.", IN, 260, [-150, 15], names={"kol mili", "arka makara mili", "çubuk pimi", "pim kilidi"}, joints={"pim kilidi", "mil tespiti", "kol mili tespiti"}, odak=[-440, 160, 140, 0.19], ways={"çubuk pimi": OUT, "pim kilidi": FLAT}, kalkis=s.RISE),
    S("Yürüme sürücüsü", "Büyük motor sürücüsü ve sigortası önce girer, üstlerine köprü gelecek.", DOWN, 260, [-60, 50], names=set(), units={"fd144", "f2"}, joints={"yürüme sürücüsü", "yürüme sigortası"}, ways={"yürüme sigortası": IN}),
    S("Raflar ve raylar", "Cihazların oturacağı ince sac raflar ve klemens rayları vidalanır.", DOWN, 260, [-60, 50], names={"bilgisayar rafı", "sürücü köprüsü", "ağ rafı", "arka kontaktör rafı"}, units={"ray35"}, joints={"bilgisayar rafı", "sürücü köprüsü", "ağ rafı", "sol ray", "ray", "arka kontaktör rafı"}),
    S("Hidrolik ünite", "Pompa, yağ deposu ve vana tek parça gelir. Boru ve hortum silindire bağlanır, yağ doldurulur.", IN, bak=[60, 40], names={"pompa ayağı"}, units={"pompa", "basınç", "hortum"}, joints={"pompa ayağı"}, ways={"basınç sensörü": (0, 1, 0)}),
    S("Akü", "50 kg'lık akü vinçle üstten iner, iki tutucu sağdaki yuvaya geçer, solda birer cıvatayla sıkılır.", DOWN, bak=[-50, 45], names={"akü tutucu", "akü tutucu lastiği"}, units={"akü"}, joints={"akü tutucu"}, ways={"akü tutucu": HOOK, "akü tutucu lastiği": HOOK}),
    S("Ön tarayıcılar", "İki güvenlik tarayıcısı braketleriyle ön köşelere takılır.", IN, bak=[-130, 20], names={"tarayıcı braketi"}, units={"tarayıcı1", "tarayıcı2"}, joints={"tarayıcı", "tarayıcı braketi"}, ways={"tarayıcı braketi": DOWN}, front=True),
    S("Bilgisayar ve yön sürücüsü", "Sağ tarafa bilgisayar, yön sürücüsü ve kodlayıcı ayırıcı yerleşir.", DOWN, bak=[-70, 50], names=set(), units={"bilgisayar", "fd124", "ebx3"}, joints={"bilgisayar", "yön sürücüsü"}, ways={"bilgisayar": IN}),
    S("Ağ ve küçük modüller", "Sol tarafa ağ anahtarı, kablosuz yönlendirici ve raya dizili modüller gelir.", DOWN, bak=[70, 50], names={"ağ kelepçesi"}, units={"tsw100", "rutx10", "e1242", "e1214", "rly3", "ddr15", "dra1a", "dra1b", "x9"}, joints={"ağ kelepçesi"}),
    S("Güvenlik kontrolcüsü ve 24 V", "Beş güvenlik modülü ve 24 V çevirici orta duvardaki raylara takılır.", FRONT, 200, [-35, 40], names=set(), units={"cpu", "moc", "xtio1", "xtio2", "xtio3", "ddr240", "f24", "x8"}),
    S("Güç hattı", "Sigortalar ve baralar yerleşir. Akü en son bağlanır.", IN, 200, [-60, 40], names=set(), units={"f1", "f3", "bara+", "bara-"}, joints={"ana sigorta"}),
    S("Kontaktörler", "K1 ve K2 yürümeyi, K3 pompayı, K4 şarj ucunu açıp kapatır.", DOWN, 260, [50, 45], names={"kontaktör rafı"}, units={"k1", "k2", "k3", "k4", "fren direnci"}, ways={"fren direnci": IN, "kontaktör rafı": FRONT}, joints={"fren direnci", "kontaktör rafı", "yürüme kontaktörü", "pompa kontaktörü", "şarj kontaktörü"}),
    S("Arka taraf", "Arka tarayıcı, akü şalteri, dönüş ölçer, şarj kontakları ve arka kamera takılır.", FRONT, 260, [-20, 35], names={"şalter braketi", "şarj braketi", "kamera braketi", "tarayıcı braketi"}, units={"tarayıcı3", "ed125", "jiro", "robopad", "arka kamera", "kapak fişi"}, joints={"şalter braketi", "dönüş ölçer", "şarj braketi", "şarj kontakları", "kamera braketi", "arka kamera", "kapak fişi", "tarayıcı", "tarayıcı braketi"}),
    S("Kablolar", "Her kablo önceden kesilip fişlenmiş gelir, iki ucu etiketlidir. Döşendikten sonra bağla sabitlenir.", DOWN, 160, [-60, 50], names={"fiş", "kablo ucu", "damar", "ölçüm teli"}, units={"kablolar"}, odak=[1090, 0, 150, 0.4], cable=True),
    S("Ön köşe kapakları", "Plastik köşeler yanlardan takılır.", IN, 300, [-130, 20], names={"ön etek", "ön köşe kapağı"}, joints={"ön köşe kapağı"}),
    S("Arka alt kapak", "Alt kapak arkadan sürülür.", FRONT, 420, [-30, 20], names={"arka etek", "arka alt kapak", "yarık tabanı", "tarayıcı yuvası"}, joints={"arka alt kapak"}, ways={"tarayıcı yuvası": EACH, "yarık tabanı": EACH}),
    S("Üst kapak", "Üst kapak üstten iner. Arkası aralıkken tek fişi elle takılır, sonra 6 cıvata sıkılır.", DOWN, 420, [-125, 30], names=set(), groups={"Skin"}, joints={"üst kapak"}, ways={"üst kapak fişi": FRONT}),
]
CABLE = next(k for k, q in enumerate(STEPS) if q.get("cable"))


def step(p):
    """Number of the step in which a part is fitted."""
    n, g, u = p["n"], p["g"], p.get("u")
    if "s" in p:
        x, y = p["s"].Center().x, p["s"].Center().y
    else:  # a label: four corners
        x, y = (sum(c[k] for c in p["q"]) / 4 for k in (0, 1))
    last = len(STEPS) - 1
    if g == "pallet":
        return 0
    if g == "Skin":
        for k, q in enumerate(STEPS):
            if n in q["names"]:
                return k
        return next(k for k, q in enumerate(STEPS) if q["ad"] == "Arka alt kapak") if n == "yazı" and p["s"].BoundingBox().zmax < 150 else last
    if n in STEPS[CABLE]["names"] or u == "kablolar":
        return CABLE
    joint = n.removeprefix("cıvata ") if n.startswith("cıvata ") else None
    for k, q in enumerate(STEPS):  # a name counts more than a group
        if n in q["names"] and not (q.get("front") and x > 900):
            return k
    for k, q in enumerate(STEPS):
        if q.get("front") and x > 900:
            continue
        if joint is not None:
            if joint in q.get("joints", ()):
                return k
        elif n in q["names"] or u and u in q.get("units", ()) or not u and g in q.get("groups", ()):
            return k
        elif u and g in q.get("groups", ()) and g != "Base":
            return k
    if n.startswith("cıvata"):
        raise SystemExit("cıvata hangi adımda? " + n)
    raise SystemExit(f"parça hangi adımda? {n} {u} {g}")


HAND = 1.5  # kg. A part this light is held in the hand: the last 40 mm have to be free, before that it can be turned and tilted
WAYS = (2, 5, 10, 18, 30, 48, 75, 115, 170, 250, 340)
REACH = (70, 40, 22)  # long bit, short bit, angle key


# with the castor turned away these parts are not in front of the key
FREE = {"ana sigorta": {"ana sigorta, gövde"}, "yürüme sigortası": {"yürüme sigortası, gövde"}, "yürüme kontaktörü": {"yürüme kontaktörü, yardımcı kontak"},  # screws inside the fuse base, reached with the fuse pulled; the small contact is clipped on afterwards (A)
        "tarayıcı": {"arka duvar"}, "şarj kontakları": {"arka duvar", "akü yan sacı"},  # screwed to their brackets on the bench
        "pompa ayağı": {"cıvata pompa ayağı"}, "yan teker": {"yan teker çatalı"}, "yük tekeri aksı": {"kaldırma kolu", "teker mafsal mili", "çatal"}}


def places(k, name, y, x=0):
    """Where a part is on its way in: (how far away, shift)"""
    w = STEPS[k].get("ways", {}).get(name.split(",")[0], STEPS[k]["yol"])
    side = 1 if y > 0 else -1
    if w == OUT:
        out = side if abs(y) > 186 else -side
        return [(d, (0, -d * out, 0)) for d in WAYS if d <= 30]
    if w == FLAT:
        t = s.lever(s.RISE)[0] - s.lever(0)[0]
        return [(d, (d * math.cos(t), 0, -d * math.sin(t))) for d in WAYS]
    if w == BAR:
        out = side if abs(y) > 186 else -side
        return [(n, (0, -b * out, -a)) for n, (a, b) in enumerate(((3, 0), (6, 0), (9, 0), (9, 4), (9, 8), (9, 12), (9, 16), (13, 16), (20, 16), (30, 16), (45, 16), (70, 16), (120, 16)))]
    if w == HOOK:
        return [(d, (0, min(d, 12), max(0, d - 12))) for d in WAYS]
    if w == EACH:
        w = IN if x < 1405 else FRONT
    if w == IN:
        w = (0, -side, 0)
    return [(d, tuple(-d * a for a in w)) for d in WAYS]


def init():
    global PARTS, STEP, BOX, POSE
    import parca
    from cakisma import box
    from cizim import Rope
    PARTS = [p for p in parca.load() if p["g"] != "pallet" and not isinstance(p["s"], Rope)]
    STEP = [step(p) for p in PARTS]
    BOX, POSE = [box(p["s"]) for p in PARTS], 0


def pose(k):
    """Some steps are done with the forks lifted."""
    global BOX, POSE
    from cakisma import box
    from cizim import moved
    rise = STEPS[k].get("kalkis", 0)
    if rise != POSE:
        for p in PARTS:
            p.setdefault("rest", p["s"])
            p["s"] = moved({**p, "s": p["rest"]}, rise)
        BOX, POSE = [box(p["s"]) for p in PARTS], rise


def travel(k):
    """Parts of one step on their way in."""
    import cadquery as cq
    from cakisma import box, hit
    bad = {}
    pose(k)
    here = [j for j, q in enumerate(STEP) if q < k and q != CABLE]
    for i, q in enumerate(STEP):
        if q != k or k in (0, CABLE) or PARTS[i]["n"].startswith("cıvata"):
            continue
        whole = PARTS[i]["s"]
        each = STEPS[k].get("ways", {}).get(PARTS[i]["n"]) == EACH
        for one, d, shift in [(one, *q) for one in (whole.Solids() if each else [whole]) for q in places(k, PARTS[i]["n"], one.Center().y, one.Center().x)]:
            t = one.moved(cq.Location(shift))
            b = box(t)
            for j in here:
                if PARTS[j]["n"] == "taşıma rayı":
                    continue  # rail devices are tilted on
                if PARTS[i]["kg"] < HAND and max(map(abs, shift)) > 40:
                    continue
                if hit(b, BOX[j]):
                    v = sum(m.intersect(n).Volume() for m in t.Solids() for n in PARTS[j]["s"].Solids() if hit(box(m), box(n)))
                    if v > 100:
                        name = f"{PARTS[i]['n']} / {PARTS[j]['n']}"
                        bad.setdefault(name, []).append((d, round(v / 1000, 1)))
    return "yol", k, bad


def reach(k):
    """A key on every bolt head of one step, past everything that is there by then. The bolts of cables and covers come later."""
    import cadquery as cq
    from cakisma import box, hit
    from cizim import moved
    from civata import HEAD, WASHER, Bolt, place
    out, count = {}, {}
    pose(k)
    here = [j for j, q in enumerate(STEP) if q <= k and q != CABLE]
    for i, q in enumerate(STEP):
        if q != k or "b" not in PARTS[i] or PARTS[i]["b"][7] == "pin":
            continue
        b = Bolt(*PARTS[i]["b"])
        if b.head == "set":
            wide, high = b.d, 0
        else:
            wide, high = HEAD[b.head][b.d]
        lift = WASHER[b.d][1] if b.washer else 0
        r = wide * (0.78 if b.head == "hex" else 0.5 if b.head == "cap" else 0.4)
        first = 0 if b.head in ("flat", "set") else lift + high
        for far in REACH:
            t = place(cq.Solid.makeCylinder(r, far, cq.Vector(0, 0, -first - 0.3), cq.Vector(0, 0, -1)), b)
            t = moved({"s": t, "g": PARTS[i]["g"]}, POSE)
            c = box(t)
            block = [PARTS[j]["n"] for j in here if j != i and PARTS[j]["n"] not in FREE.get(b.joint, ()) and hit(c, BOX[j]) and any(t.intersect(n).Volume() > 5 for n in PARTS[j]["s"].Solids() if hit(c, box(n)))]
            if not block:
                break
        count[far if not block else 0] = count.get(far if not block else 0, 0) + 1
        if block:
            out.setdefault(b.joint, {}).setdefault(", ".join(sorted(set(block))), []).append([round(v) for v in b.seat])
    return "anahtar", k, (out, count)


def work(job):
    return (travel if job[0] == "yol" else reach)(job[1])


SAME = {"yan teker takozu": "Yan teker takozu", "çatal kapağı": "Çatal kapağı", "cıvata": "Cıvata"}
QUIET = {"yazı", "etiket", "damar", "kablo ucu", "fiş", "ölçüm teli"}


def arrivals():
    """The parts that come in with each step: name, how many, and the drawn part its label hangs on."""
    import parca
    from baglanti import AD
    out = [{} for _ in STEPS]
    for i, p in enumerate(parca.load()):
        if p["g"] == "pallet" or p["n"] in QUIET:
            continue
        k, u = step(p), p.get("u")
        if STEPS[k].get("cable"):
            name, one = "Kablo", p.get("h") or p["n"]
        elif p["n"].startswith("cıvata"):
            name, one = "Cıvata", i
        elif u == "kablolar":
            name, one = "Kapağın kabloları", p["n"]
        elif p["n"] == "arka kamera":
            name, one = "Arka kameranın camı", "cam"
        elif u and u not in ("ray35", "hortum"):
            name = AD.get(u) or p["n"].split(",")[0]
            one = u
        else:
            name, one = p["n"].split(",")[0], i
        name = name[0].replace("i", "İ").upper() + name[1:]
        g = out[k].setdefault(name, {"n": set(), "i": i, "v": 0})
        g["n"].add(one)
        b = p["s"].BoundingBox()
        if b.DiagonalLength > g["v"] and (g["v"] == 0 or one in g.get("ilk", {one})):  # the label hangs on the biggest piece of the first one
            g.update(i=i, v=b.DiagonalLength)
        g.setdefault("ilk", {one})
    return [sorted(({"ad": n, "adet": len(g["n"]), "i": g["i"]} for n, g in q.items()), key=lambda a: a["ad"] == "Cıvata") for q in out]


def shown(w):
    """The way of a part as the page needs it: a name it knows or a direction."""
    if w == FLAT:
        t = s.lever(s.RISE)[0] - s.lever(0)[0]
        return [round(-math.cos(t), 3), 0, round(math.sin(t), 3)]
    return w


def steps():
    come = arrivals()
    return [{"ad": q["ad"], "gelen": come[k], "metin": q["metin"], "yol": q["yol"], "uzak": q["uzak"], **({"odak": q["odak"]} if "odak" in q else {}), **({"kalkis": q["kalkis"]} if "kalkis" in q else {}), **({"bak": q["bak"]} if q["bak"] else {}), **({"yollar": {n: shown(w) for n, w in q["ways"].items()}} if "ways" in q else {}), **({"ilk": q["ilk"]} if "ilk" in q else {})} for k, q in enumerate(STEPS)]


if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:]] or range(len(STEPS))
    ways, keys, count = {}, {}, {}
    init()  # a part without a step stops here, not in the workers
    with get_context("spawn").Pool(2, initializer=init) as pool:
        for kind, k, r in pool.imap_unordered(work, [(kind, k) for k in only for kind in ("yol", "anahtar")]):
            if kind == "yol":
                ways[k] = r
            else:
                keys[k] = r[0]
                for a, b in r[1].items():
                    count[a] = count.get(a, 0) + b
    for k in only:
        for name, v in ways[k].items():
            print(k, STEPS[k]["ad"], "| yolda", name, v)
        for joint, v in keys[k].items():
            print(k, STEPS[k]["ad"], "| anahtar", joint, v)
    print("cıvata sayısı, anahtar boyuna göre:", count)
    if not sys.argv[1:]:
        (HERE / "data/montaj.json").write_text(json.dumps({"adimlar": steps(), "anahtar": {str(a): b for a, b in count.items()}, "yolda takılan": sum(map(len, ways.values())), "anahtar girmeyen": count.get(0, 0)}, ensure_ascii=False, indent=1) + "\n")
