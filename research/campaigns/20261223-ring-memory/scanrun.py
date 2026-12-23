"""scanrun.py DIR jobs : runs PLAN2.json, one json per box in evidence2/. Finished boxes are skipped, broken-off ones go on."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import scan
H = Path(__file__).resolve().parent
def go(a):
    r = scan.one(a); (H / "evidence2" / f"{a[0]}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); (H / "evidence2").mkdir(exist_ok=True); C = json.loads((H / "PLAN2.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(go, [(k, c, D) for k, c in C.items() if not (H / "evidence2" / f"{k}.json").exists()]): print(r["case"], r["seconds"], [(q["D"], [(d["twist_born"], d["twist_kept"]) for d in q["donuts"]]) for q in r["rhythms"]], flush=True)
