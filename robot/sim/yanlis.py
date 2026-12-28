"""The order is wrong: nothing there, pallet turned, a carton, or the pallet one place further. The robot has to give up without touching anything.
yanlis.py N writes data/yanlis.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gorev

out = {}
for odd in ("yok", "yan", "koli", "uzak"):
    r = [gorev.run(700 + k, odd=odd)[0] for k in range(int(sys.argv[1]))]
    out[odd] = {"deneme": len(r), "vazgeçti": sum(q["son"] == "vazgeç" for q in r), "değdi": sum(max(q["palete değme N"], q["komşuya değme N"]) > 1 for q in r), "son": sorted({q["son"] for q in r})}
    print(odd, out[odd], flush=True)
(HERE.parent / "data/yanlis.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
