"""go.py PLAN DIR JOBS [HOW MANY] : cases -> DIR/*.json. Every ring and ball there at t = 400 is followed as long as it stays one (rules of 20261225-flow-food/beat.py); at every record (4): cells, work, thick, A, B, X inside (th-weighted, body and rim, as 20270108-why-late/parts.py).
For rings, beat by beat: A from the recorded soap alone with everybody there (all) and with this ring alone in the box, the others replaced by empty water (alone). Only the record is used for that; the run itself is never touched."""
import importlib.util, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; C = H.parent; sys.path.insert(0, str(C / "20261225-flow-food"))
def get(nm, p): q = importlib.util.spec_from_file_location(nm, p); m = importlib.util.module_from_spec(q); sys.modules[nm] = m; q.loader.exec_module(m); return m
g = get("ffgo", C / "20261225-flow-food" / "go.py"); sys.modules["go"] = g
from film import grow, th
reach = get("reach", C / "20270108-why-late" / "reach.py"); own = get("own", C / "20270105-own-beat" / "own.py"); f = g.fate; T0 = 400; EV = 4
def look(m, near, u, X, A, B, gr):
    t = th(u); z = near; w = t * z; s = lambda F: float((F * w).sum() / w.sum()); V = float(m.sum()); ar = float((gr * (abs(u) < .6) * z).sum() / 1.2); return dict(cells=V, work=float(w.sum()), thick=2 * V / ar if ar else 0., A=s(A), B=s(B), X=s(X), pace=float(t[m].mean()))
def rim(P):
    """each cell belongs to its nearest body, up to 5 cells away"""
    L = np.zeros(P[0][0].shape, int)
    for j, (m, _, _) in enumerate(P): L[m] = j + 1
    q = np.pad(L, 8, mode="wrap"); d, ix = nd.distance_transform_edt(q == 0, return_indices=True); s = (slice(8, -8),) * 3; return np.where(d[s] <= 5, q[tuple(ix)][s], 0)
def follow(O, film):
    live, out = [], []
    for m, k, w in f.pieces(O[T0 // EV][0]):
        if not w and (k == 0 or (k == 1 and f.donut.ends(m) == 1)): L = dict(kind="ring" if k else "ball", at=[round(float(q), 1) for q in np.angle(np.exp(2j * np.pi * np.argwhere(m) / m.shape[0]).mean(0)) * m.shape[0] / 2 / np.pi % m.shape[0]], k=k, m=m, X=[], S=[], N=[]); live.append(L); out.append(L)
    for i in range(T0 // EV, len(O)):
        P = f.pieces(O[i][0]); nx = []; u, A, B = (q.astype(float) for q in film["F"][i - T0 // EV]); assert abs(film["t"][i - T0 // EV] - i * EV) < .06; R = rim(P); gr = np.sqrt(sum(((np.roll(u, -1, a) - np.roll(u, 1, a)) / 2) ** 2 for a in range(3)))
        for L in live:
            b, j = max(((int((L["m"] & m).sum()), j) for j, (m, _, _) in enumerate(P)), default=(0, -1)); m, k, w = P[j] if b else (None, 0, False)
            L["end"] = "gone" if not b else "joined" if w or m.sum() > 1.35 * L["m"].sum() else "kept" if k == L["k"] else "closed" if k == 0 else "changed"; L["t"] = i * EV
            if L["end"] == "kept": L["m"] = m; L["X"].append(float(f"{O[i][1][m].mean():.5g}")); L["S"].append(look(m, R == j + 1, u, O[i][1], A, B, gr)); L["N"].append(np.packbits(R == j + 1)); nx.append(L)
        live = nx
    return out
def beats(L, film, p):
    """one line a beat: spacing and what the ring was like during that beat"""
    if len(L["X"]) < 60: return []
    s = own.rises(L["X"], T0); t = T0 + EV * np.arange(len(L["X"])); out = []
    for a, b in zip(s, s[1:]):
        I = np.where((t >= a) & (t < b))[0]; r = dict(start=float(a), spacing=float(b - a), **{k: float(np.mean([L["S"][i][k] for i in I])) for k in L["S"][0]}); z = [L["S"][i]["cells"] for i in I]; r["swing"] = float(np.ptp(z) / np.mean(z))
        if L["kind"] == "ring":
            tt = [th(film["F"][i][0].astype(float)) for i in I]; mean = np.mean(tt, 0); N = np.mean([np.unpackbits(L["N"][i]).reshape(mean.shape) for i in I], 0) > .5; empty = float(np.median(mean)); lone = np.where(N, mean, empty); w = mean * N
            for nm, q in (("all", mean), ("alone", lone)): r[nm] = float((reach.solve(q, p) * w).sum() / w.sum())
        out.append(r)
    return out
def one(a):
    k, c, d = a; t0 = time.time(); P = {**g.LAW, **c}; P["eta"] = float(P["eta"]); K = {"from": T0}
    with np.errstate(all="ignore"): O = grow(P, P["seed"], P["T"], n=48, h=.6, ti=P["ti"], n0=48, film=K)
    t1 = time.time(); R = follow(O, K); p = {q: float(P[q]) for q in ("tau", "r", "a", "DF")}
    r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), box=[[float(np.maximum(o[0] / 100. - 1.5, 0).sum()), int((o[0] > 100).sum())] for o in O[100::5]], bodies=[dict(kind=L["kind"], at=L["at"], end=L["end"], t=L["t"], X=L["X"], cells=[int(s["cells"]) for s in L["S"]], beats=beats(L, K, p)) for L in R], seconds=[round(t1 - t0), round(time.time() - t1)]); (H / d / f"{k}.json").write_text(json.dumps(r)); np.savez_compressed(H / d / f"{k}.npz", soap=np.array([o[0] for o in O[100::25]])); return r
if __name__ == "__main__":
    Q = json.loads((H / sys.argv[1]).read_text())["cases"]; d = sys.argv[2]; (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in Q.items() if not (H / d / f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv) > 4 else None]): print(r["case"], r["seconds"], "s", "ok" if r["ok"] else "BROKEN", [(b["kind"], b["end"], b["t"], len(b["beats"])) for b in r["bodies"]], flush=True)
