"""stay.py : the lines of PLAN_stay.json -> stay.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "stay").glob("*.json"))}; S = {}
def best(r):
    L, b = r["L"], (0, 0)
    for i in range(len(L)):
        if len(L) - i <= b[0]: break
        if L[i] < 40: continue
        j = i; lo = hi = L[i]
        while j < len(L) and L[j] >= 40 and max(hi, L[j]) <= 1.25 * min(lo, L[j]): lo, hi = min(lo, L[j]), max(hi, L[j]); j += 1
        b = max(b, (j - i, i), key=lambda q: q[0])
    s = slice(b[1], b[1] + b[0]); return None if not b[0] else dict(time=b[0], start=r["t0"] + b[1], length=round(float(np.median(L[s]))), taiji=round(float(np.mean(r["ok"][s])), 2), chance=round(float(np.mean(r["ch"][s])), 2), round=round(float(np.median(r["round"][s])), 2), extent=round(float(np.median(r["ext"][s])), 2), end=r["end"] if b[1] + b[0] == len(L) else "changed length")
for k, o in D.items(): S[k] = max((x for r in o["rings"] if (x := best(r))), key=lambda x: x["time"], default=None); print(k, S[k], "| at the end: length, rings, lines", o["total"][-1][1:])
if "go-227403" in D:
    for r in D["go-227403"]["rings"]:
        i = int(200 - r["t0"])
        if r["t0"] <= 200 and len(r["L"]) > i >= 0 and r["L"][i] > 500: q = next((j for j in range(i, len(r["L"])) if not 1 / 1.25 <= r["L"][j] / r["L"][i] <= 1.25), None); print("S1", "goes on" if q is None and len(r["L"]) + r["t0"] >= 1500 else "ended", "| followed to", r["t0"] + len(r["L"]) - 1, r["end"], "| left the factor at", None if q is None else r["t0"] + q, "|", r["L"][i::100])
ok = {k: bool(v and v["time"] >= 300) for k, v in S.items()}; n, b = (sum(v for k, v in ok.items() if k.startswith(g)) for g in ("new", "big")); q = [S[k]["taiji"] for k, v in ok.items() if v and not k.startswith("go")]
print("S2", n, "of 8:", "often" if n >= 4 else "the one was a chance" if n == 0 else "sometimes"); print("S3", None if len(q) < 3 else bool(np.median(q) >= .6), q); print("S4", b, "of 4:", "not only the small box" if b else "not decided"); (H / "stay.json").write_text(json.dumps(S, indent=1))
