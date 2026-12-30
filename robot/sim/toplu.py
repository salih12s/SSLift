"""Many random orders. toplu.py FROM TO writes data/toplu-FROM.json, toplu.py ozet joins them into data/simulasyon.json.
With zor as last word: bad camera, slippery floor, twice the slope."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE.parent / "data"

HARD = sys.argv[-1] == "zor"
NAME = "zor" if HARD else "toplu"
if sys.argv[1] == "ozet":
    import numpy as np
    r = {}
    for f in DATA.glob(f"{NAME}-*.json"):
        r |= {q["seed"]: q for q in json.loads(f.read_text())}
    r = [r[k] for k in sorted(r)]
    good = [q for q in r if q["başarılı"]]
    col = lambda f: np.array([f(q) for q in good], float)
    out = {"koşu": len(r), "başarılı": len(good), "palete değen giriş": sum(q["palete değme N"] >= 5 for q in r), "komşuya değen": sum(q["komşuya değme N"] >= 1 for q in r), "en çok değme N": max(max(q["palete değme N"], q["komşuya değme N"]) for q in r),
           "girince yan pay mm": {"en az": float(col(lambda q: q["girince yan pay mm"]).min()), "ortalama": round(float(col(lambda q: q["girince yan pay mm"]).mean()), 1)},
           "bırakma hatası mm": {"ortalama": round(float(col(lambda q: np.hypot(*q["bırakma hatası mm"])).mean()), 1), "en çok": round(float(col(lambda q: np.hypot(*q["bırakma hatası mm"])).max()), 1)},
           "çatalda kayma mm en çok": float(col(lambda q: q["paletin çatalda kayması mm"]).max()), "eğim en çok": float(col(lambda q: q["en çok eğim"]).max()),
           "süre s ortalama": round(float(col(lambda q: q["süre s"]).mean())), "deneme": {k: sum(q["deneme"] == k for q in r) for k in range(1, 7)}, "yük kg": [min(q["yük kg"] for q in r), max(q["yük kg"] for q in r)],
           "yük ölçme hatası kg en çok": float(col(lambda q: abs(q["ölçülen yük kg"] - q["yük kg"])).max()),
           "başarısız": [q for q in r if not q["başarılı"]]}
    (DATA / f"simulasyon{'-zor' if HARD else ''}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "başarısız"}, ensure_ascii=False))
    for q in out["başarısız"]:
        print({k: v for k, v in q.items() if k not in ("eğim %", "derz mm")})
else:
    import gorev
    a, b = int(sys.argv[1]), int(sys.argv[2])
    t, r = time.time(), []
    for k in range(a, b):
        r.append(gorev.run(k, hard=HARD)[0])
        (DATA / f"{NAME}-{a}.json").write_text(json.dumps(r, ensure_ascii=False))
    print(a, b, round(time.time() - t), "s", sum(q["başarılı"] for q in r), "/", len(r))
