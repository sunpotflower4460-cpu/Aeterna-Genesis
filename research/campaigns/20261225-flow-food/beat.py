"""beat.py : every ring (one hole) and every ball (no hole) there at t=400, followed to the end (same rules as fate.py): mean X inside, every 4. And the four even whites."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from flow2 import H, grow, run
sys.path[:0] = [str(H.parent / "20261224-does-breath-protect")]
from uniform import beats
def track(O, t0=400, ev=4):
    import go; f = go.fate; live, out = [], []
    for m, k, w in f.pieces(O[t0 // ev][0]):
        if not w and (k == 0 or (k == 1 and f.donut.ends(m) == 1)): L = dict(kind="ring" if k else "ball", at=[round(float(q), 1) for q in np.angle(np.exp(2j * np.pi * np.argwhere(m) / m.shape[0]).mean(0)) * m.shape[0] / 2 / np.pi % m.shape[0]], k=k, m=m, cells=int(m.sum()), X=[], soap=[]); live.append(L); out.append(L)
    for i in range(t0 // ev, len(O)):
        P = f.pieces(O[i][0]); nx = []
        for L in live:
            b, j = max(((int((L["m"] & m).sum()), j) for j, (m, _, _) in enumerate(P)), default=(0, -1)); m, k, w = P[j] if b else (None, 0, False)
            L["end"] = "gone" if not b else "joined" if w or m.sum() > 1.35 * L["m"].sum() else "kept" if k == L["k"] else "closed" if k == 0 else "changed"; L["t"] = i * ev
            if L["end"] == "kept": L["m"] = m; L["X"].append(float(f"{O[i][1][m].mean():.5g}")); L["soap"].append(int(m.sum())); nx.append(L)
        live = nx
    for L in out: L.pop("m"); L.pop("k"); L["beat"] = beats(L["X"]) if L["X"] else dict(n=0, at=[], height=[], beats=False)
    return out
def even(a):
    k, B0 = a; t0 = time.time(); P = {**run.LAW, "un": 0., "hseed": 1, "b": -.2, "chi": -.3, "DF": .1, "r": 1., "eta": .3, "out": True, "B": B0}; O = grow(P, 225701, 8000, n=16, h=.6, ti=.3); X = np.array([o[1].mean() for o in O]); r = dict(case=k, B0=B0, soap_most=float(max(o[0].max() for o in O) / 100 - 1), X=[float(f"{x:.5g}") for x in X[::5]], X_spread_end=float(O[-1][1].std()), beat=beats(X[750:]), seconds=round(time.time() - t0)); (H / "pilots" / f"{k}.json").write_text(json.dumps(r)); return r
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(even, [(f"even-B{b}", b) for b in (1.3, 1.5, 1.7, 1.9)]): print(r["case"], r["seconds"], "s, largest u", r["soap_most"], r["beat"], "X from, to", r["X"][0], r["X"][-1], flush=True)
