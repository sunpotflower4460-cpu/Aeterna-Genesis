"""hold.py [DIR ...] : HOLD = the longest stretch of a ring's life in which its length stays within a factor 1.25 (largest / smallest), at least 40 cells long, with median roundness >= .5"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent
def hold(r):
    b = (0, 0, 0., 0., 0.); L = r["L"]; n = len(L)
    for i in range(n):
        if n - i <= b[0]: break
        lo = hi = L[i]; j = i
        while j < n and max(hi, L[j]) <= 1.25 * min(lo, L[j]): lo, hi = min(lo, L[j]), max(hi, L[j]); j += 1
        if j - i > b[0] and lo >= 40 and np.median(r["round"][i:j]) >= .5: b = (j - i, r["t0"] + i, float(np.median(L[i:j])), round(float(np.mean(r["ok"][i:j])), 2), round(float(np.median(r["round"][i:j])), 2))
    return b
if __name__ == "__main__":
    for d in sys.argv[1:] or ["edge"]:
        G = {}
        for f in sorted((H / d).glob("*.json")):
            o = json.loads(f.read_text()); q = [r for r in o["rings"] if r.get("round")]
            if q: r = max(q, key=lambda r: hold(r)[0]); G.setdefault(f.stem.rsplit("-", 1)[0], []).append((*hold(r), r["end"]))
            else: G.setdefault(f.stem.rsplit("-", 1)[0], []).append((0, 0, 0, 0, 0, "no ring"))
        for g, v in G.items(): n = sum(x[0] >= 100 for x in v); print(d, g, f"boxes with a hold >= 100: {n}/{len(v)}", "->", "yes, often" if n * 2 >= len(v) else "no" if n <= 1 else "sometimes", "| per box (time, from, length, taiji, roundness, end):", v)
