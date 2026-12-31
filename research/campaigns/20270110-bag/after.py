"""after.py : POST-HOC, not registered. shape of the big body (Euler number: bag 2, plain ball 1, ring 0, less = more holes), size, sheltered water, beat; the closings the line at 270 left out; how X in-out goes on; soap in the box"""
import json, numpy as np
from pathlib import Path
import bag
def chi(m):
    m = np.pad(m, 0); f = lambda *ax: _any(m, ax)
    def _any(q, ax):
        for a in ax: q = q | np.roll(q, 1, a)
        return int(q.sum())
    return f(0, 1, 2) - f(0, 1) - f(0, 2) - f(1, 2) + f(0) + f(1) + f(2) - int(m.sum())
for f in sorted(Path("evidence").glob("*.json")):
    r = json.loads(f.read_text()); g = r["big"]["track"]; s = np.load(f.with_suffix(".npz"))["soap"]; e = []
    for q in s[[3, 8, -1]] if len(s) > 9 else s[[3, -1]]:
        l = bag.split(q > 100); c = np.bincount(l[l > 0]); m = l == c.argmax(); e.append((int(c.max()), chi(m), int(bag.shut(m).sum())))
    t = np.array([z["t"] for z in g]); y = np.array(r["big"]["rises"]); w = np.diff(y)
    d = [(z["t"], z["Xin"] - z["Xout"]) for z in g if "Xin" in z and "Xout" in z]; dx = [round(float(np.mean([v for q, v in d if a <= q < a + 300])), 3) if any(a <= q < a + 300 for q, _ in d) else None for a in range(300, 2200, 300)]
    x = bag.own.rises([z["X"] for z in g], g[0]["t"])
    print(f"{r['case']:12s} (cells, euler, shut) t400/900/end {e} sheltered {g[-1].get('sheltered')} | beats from t100 {np.round(np.diff(x)[:8],1).tolist()} last {np.round(w[-3:],2).tolist()} sd10 {np.std(w[-10:]):.2f} | X in-out per 300 from 300 {dx} | soap in box {r['box'][0][0]:.0f}->{r['box'][-1][0]:.0f}", flush=True)
