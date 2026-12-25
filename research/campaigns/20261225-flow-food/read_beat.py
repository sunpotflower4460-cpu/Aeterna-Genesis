"""read_beat.py : PLAN_beat.json by the counting rule fixed there -> result_beat.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; PL = json.loads((H / "PLAN_beat.json").read_text()); o = {}
for k in [*PL["ladder"], *PL["confirm"]]:
    f = H / "pilots" / f"{k}.json"
    if not f.exists(): continue
    r = json.loads(f.read_text()); q = o[k] = dict(ok=r["ok"], speed=round(r["speed"], 4), rings100_kept=[sum(x["fate"] == "kept" for x in r["rings"]), len(r["rings"])], fates=[(x["fate"], x["t"]) for x in r["rings"]])
    for kind in ("ring", "ball"):
        T = [x for x in r["tracks"] if x["kind"] == kind]; J = [x for x in T if x["end"] == "kept" or x["beat"]["beats"]]; q[kind] = dict(there=len(T), judged=len(J), beating=sum(x["beat"]["beats"] for x in J), peaks=[x["beat"]["n"] for x in T], each=[dict(end=x["end"], t=x["t"], at=[400 + z for z in x["beat"]["at"]], height=x["beat"]["height"], X=[min(x["X"]), max(x["X"])] if x["X"] else None, cells=x["cells"]) for x in T])
if __name__ == "__main__":
    for k, q in o.items():
        print("==", k, "speed", q["speed"], "| rings of t=100 kept to 800", q["rings100_kept"], q["fates"])
        for kind in ("ring", "ball"): z = q[kind]; print("  ", kind, "there at 400:", z["there"], "judged", z["judged"], "BEATING", z["beating"]); [print("      ", e) for e in z["each"][:4]]
    (H / "result_beat.json").write_text(json.dumps(o, indent=1))
