"""bag.py PLAN DIR JOBS [HOW MANY] : cases -> DIR/*.json, *.npz. Only looks; the run is never touched.
1. every ring and ball there at t = 400, followed as in 20270109-one-ring/go.py (size, food, beat after beat).
2. THE BIG BODY: the largest soap body at the end, followed BACK in time by overlap to t = 100. At every record: cells, foods and X, Y in its wall (th-weighted), the water it shuts off (0 = open).
   Every 4th record: SHELTERED water = water cells from which, of 26 straight directions, at least 20 meet this body within half a box; the same rule for open cups and closed bags. DEEP = at least 3 cells from any soap. X, Y, A, B in deep sheltered water and in deep other water (outside).
3. last 10 beats: does the wall beat together (phase of X cell by cell)."""
import importlib.util, itertools, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; C = H.parent
sys.path.insert(0, str(H)); import film; from film import grow, th   # this folder's film first
def get(nm, p): q = importlib.util.spec_from_file_location(nm, p); m = importlib.util.module_from_spec(q); sys.modules[nm] = m; q.loader.exec_module(m); return m
ring = get("onering", C / "20270109-one-ring" / "go.py"); own, LAW = ring.own, sys.modules["ffgo"].LAW; T1 = 100; T0 = 400; EV = 4
DIR = [d for d in itertools.product((-1, 0, 1), repeat=3) if any(d)]
def split(m):
    """labels of the connected pieces of m in the periodic box"""
    l, n = nd.label(m); p = np.arange(n + 1)
    def f(i):
        while p[i] != i: i = p[i]
        return i
    for ax in range(3):
        a, b = np.take(l, 0, ax), np.take(l, -1, ax); k = (a > 0) & (b > 0)
        for i, j in set(zip(a[k], b[k])): p[max(f(i), f(j))] = min(f(i), f(j))
    return np.array([f(i) for i in range(n + 1)])[l]
def shut(m):
    """water that body m alone shuts off from the rest"""
    l = split(~m); c = np.bincount(l[l > 0]) if (l > 0).any() else np.zeros(1); return (l > 0) & (l != c.argmax())
def shelter(m):
    n = m.shape[0]; hit = np.zeros(m.shape, "i1")
    for d in DIR:
        s = np.zeros(m.shape, bool); q = m
        for _ in range(int(n / 2 / np.linalg.norm(d))): q = np.roll(q, d, (0, 1, 2)); s |= q
        hit += s
    return (hit >= 20) & ~m
def away(s):
    q = np.pad(s, 8, mode="wrap"); return nd.distance_transform_edt(~q)[(slice(8, -8),) * 3]
def big(O, F):
    """F from T1 on. back from the end"""
    N = len(F); rec = [None] * N; m = end = None; o1 = T1 // EV
    for i in range(N - 1, -1, -1):
        s = O[o1 + i][0] > 100; l = split(s); c = np.bincount(l[l > 0]) if s.any() else np.zeros(1)
        j = int(c.argmax()) if m is None else int(np.bincount(l[m]).argmax()) if not (l[m] == 0).all() else 0
        if m is not None and j == 0:
            c2 = np.bincount(l[m]); c2[0] = 0; j = int(c2.argmax()) if c2.sum() else 0
        if not j: break
        m = l == j; end = m if end is None else end; u, A, B, Y = (q.astype(float) for q in F[i]); X = O[o1 + i][1].astype(float); w = th(u) * m; W = w.sum(); r = dict(t=T1 + i * EV, cells=int(m.sum()), bodies=int((c > 0).sum()), shut=int(shut(m).sum()), **{k: float((q * w).sum() / W) for k, q in zip("ABXY", (A, B, X, Y))})
        if i % 4 == 0:
            d = away(s) >= 3; g = shelter(m) & ~s; a = g & d; b = ~g & ~s & d; r.update(sheltered=int(g.sum()), deep=int(a.sum()), out=int(b.sum()))
            for nm, z in (("in", a), ("out", b)):
                if z.sum() >= 20: r.update({k + nm: float(q[z].mean()) for k, q in zip("ABXY", (A, B, X, Y))})
        rec[i] = r
    return [r for r in rec if r], end
def together(O, m, T, spacing):
    """phase of X in each cell of m over the last 10 beats, against the body's mean; in beats"""
    k = int(10 * spacing / EV); Z = np.array([o[1][m] for o in O[-k:]], float); t = np.arange(k) * EV; e = np.exp(-2j * np.pi * t / spacing) * np.hanning(k); f = (e[:, None] * (Z - Z.mean(0))).sum(0); p = np.angle(f / f.sum()) / 2 / np.pi; return dict(spread=float(p.std()), low=float(np.quantile(p, .05)), high=float(np.quantile(p, .95)))
def beats(L):
    if len(L["X"]) < 60: return []
    s = own.rises(L["X"], T0); t = T0 + EV * np.arange(len(L["X"])); return [dict(start=float(a), spacing=float(b - a), **{k: float(np.mean([L["S"][i][k] for i in np.where((t >= a) & (t < b))[0]])) for k in L["S"][0]}) for a, b in zip(s, s[1:])]
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; P["eta"] = float(P["eta"]); n = int(P.get("n", 48)); K = {"from": T1}
    with np.errstate(all="ignore"): O = grow(P, P["seed"], P["T"], n=n, h=.6, ti=P["ti"], n0=n, film=K)
    t1 = time.time(); o = (T0 - T1) // EV; R = ring.follow(O, {"F": [q[:3] for q in K["F"][o:]], "t": K["t"][o:]}); G, m = big(O, K["F"]); s = own.rises([g["X"] for g in G if g["t"] >= T0], T0) if G[0]["t"] <= T0 else []; bs = [float(x) for x in s]
    r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), box=[[float(np.maximum(o_[0] / 100. - 1.5, 0).sum()), int((o_[0] > 100).sum())] for o_ in O[T1 // EV::5]], bodies=[], big=dict(track=G, rises=bs))
    if len(bs) > 11: r["big"]["phase"] = together(O, m, P["T"], float(np.mean(np.diff(bs)[-10:])))
    for L in R:
        q = beats(L); x = dict(kind=L["kind"], at=L["at"], end=L["end"], t=L["t"], X=L["X"], cells=[int(s_["cells"]) for s_ in L["S"]], beats=q)
        if len(q) > 11 and L["end"] == "kept": x["phase"] = together(O, L["m"], P["T"], float(np.mean([z["spacing"] for z in q[-10:]])))
        r["bodies"].append(x)
    # one-beat (84) mean fields at the end, for profiles through the wall
    M = {nm: np.mean([f[i] for f in K["F"][-21:]], 0).astype("f4") for i, nm in enumerate("uABY")}; M["X"] = np.mean([o_[1] for o_ in O[-21:]], 0).astype("f4")
    r["seconds"] = [round(t1 - t0), round(time.time() - t1)]; (H / d / f"{k}.json").write_text(json.dumps(r)); np.savez_compressed(H / d / f"{k}.npz", soap=np.array([o_[0] for o_ in O[T1 // EV::25]]), **{q: v.astype("f2") for q, v in M.items()}); return r
if __name__ == "__main__":
    Q = json.loads((H / sys.argv[1]).read_text())["cases"]; d = sys.argv[2]; (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in Q.items() if not (H / d / f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv) > 4 else None]): g = r["big"]["track"]; print(r["case"], r["seconds"], "s", "ok" if r["ok"] else "BROKEN", "big", g[0]["cells"], "->", g[-1]["cells"], "shut", g[-1]["shut"], "beats", len(r["big"]["rises"]), flush=True)
