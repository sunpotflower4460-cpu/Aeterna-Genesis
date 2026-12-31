"""move.py PLAN DIR JOBS [HOW MANY] : cases -> DIR/*.json, *.npz. Only looks; the run is never touched.
The law and steps are 20270111-edge-food/film.py, unchanged. Every soap body of t = 300 is followed forward by overlap, every 4: centre (unwrapped), cells, X; kind, A, B every 20.
The box edge is always at index 0 (not chosen from any record). In the world where food comes back everywhere the same planes are used only to measure."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = H.parent; sys.path.insert(0, str(C / "20270111-edge-food")); import edge
from edge import grow, split, euler, own, LAW, depth
N = 48; T1, TF, EV = 100, 300, 4; KIND = {1: "ball", 0: "ring", 2: "bag"}
def centre(m, near=None):
    c = np.angle(np.exp(2j * np.pi * np.argwhere(m) / N).mean(0)) * N / 2 / np.pi % N
    return c if near is None else near + (c - near + N / 2) % N - N / 2
def slope(q, m, c):
    """how q rises across the body, per cell, along x, y, z (straight-line fit over its cells)"""
    p = (np.argwhere(m) - c + N / 2) % N - N / 2; p = p - p.mean(0); v = q[m].astype(float); return np.linalg.solve(p.T @ p, p.T @ (v - v.mean()))
def track(O, F):
    """O[k] at 4k, F[k] at T1 + 4k"""
    o = TF // EV; f0 = (TF - T1) // EV; L = []
    for k in range(o, len(O)):
        s = O[k][0] > 100; l = split(s); X = O[k][1]; full = (k - o) % 5 == 0; u, A, B, Y = F[f0 + k - o]
        if k == o:
            c = np.bincount(l[l > 0]); L = [dict(m=l == i, end="kept", c=[centre(l == i)], cells=[], X=[], A=[], B=[], kind=[], gX=[], gA=[]) for i in np.where(c > 100)[0]]; new = [(b, b["m"]) for b in L]
        else:
            new = []
            for b in L:
                if b["end"] != "kept": continue
                c = np.bincount(l[b["m"]], minlength=1); c[0] = 0
                if not c.sum(): b["end"], b["t"] = "lost", k * EV; continue
                new.append((b, int(c.argmax())))
            by = {}
            for b, i in new: by.setdefault(i, []).append(b)
            nn = []
            for i, bs in by.items():
                if len(bs) > 1:
                    for b in bs: b["end"], b["t"] = "joined", k * EV
                    continue
                nn.append((bs[0], l == i))
            new = nn
            for b, m in new: b["c"].append(centre(m, b["c"][-1])); b["m"] = m
        for b, m in new:
            b["cells"].append(int(m.sum())); b["X"].append(round(float(X[m].mean()), 4)); b["gX"].append(np.round(slope(X, m, b["c"][-1]), 5).tolist())
            if full: b["A"].append(round(float(A[m].mean()), 4)); b["B"].append(round(float(B[m].mean()), 4)); b["gA"].append(np.round(slope(A, m, b["c"][-1]), 5).tolist()); b["kind"].append(KIND.get(euler(m), "more"))
    return L
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; P["eta"] = float(P["eta"]); P["at"] = [0, 0, 0]; K = {"from": T1}
    with np.errstate(all="ignore"): O = grow(P, P["seed"], P["T"], n=N, h=.6, ti=P["ti"], n0=N, film=K)
    t1 = time.time(); L = track(O, K["F"]); D = depth(N, P["at"]); r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), bodies=[])
    for b in L:
        m = b["m"]; r["bodies"].append(dict(end=b["end"], t=b.get("t"), kind=b["kind"], c=np.round(b["c"], 2).tolist(), cells=b["cells"], X=b["X"], A=b["A"], B=b["B"], gX=b["gX"], gA=b["gA"], depth=[int(D[m].min()), round(float(D[m].mean()), 2)]))
    M = {nm: np.mean([f[i] for f in K["F"][-50:]], 0).astype("f2") for i, nm in enumerate("uABY")}; M["X"] = np.mean([q[1] for q in O[-50:]], 0).astype("f2")
    r["seconds"] = [round(t1 - t0), round(time.time() - t1)]; (H / d / f"{k}.json").write_text(json.dumps(r)); np.savez_compressed(H / d / f"{k}.npz", soap=np.array([q[0] for q in O[T1 // EV::25]]), **M); return r
def deep(c): """distance of a point from the nearest edge plane"""; c = np.asarray(c) % N; return np.minimum(c, N - c).min(-1)
def show(r):
    print(r["case"], r["seconds"], "s", "ok" if r["ok"] else "BROKEN", len(r["bodies"]), "bodies at 300")
    for b in r["bodies"]:
        c = np.array(b["c"]); d = deep(c); x = np.array(b["X"][-375:]); s = own.rises(list(x), 0); print("   %-4s>%-4s %-6s %-5s %5d>%5d path %5.1f centre depth %4.1f>%4.1f A %.2f>%.2f X %.2f-%.2f" % (b["kind"][0], b["kind"][-1], b["end"], b["t"] or "", b["cells"][0], b["cells"][-1], np.linalg.norm(c[-1] - c[0]), d[0], d[-1], np.mean(b["A"][:5]), np.mean(b["A"][-5:]), x[-100:].min(), x[-100:].max()), np.round(np.diff(s)).astype(int).tolist()[-6:] if len(s) and np.ptp(x[-200:]) > .05 else "-")
if __name__ == "__main__":
    Q = json.loads((H / sys.argv[1]).read_text())["cases"]; d = sys.argv[2]; (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in Q.items() if not (H / d / f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv) > 4 else None]): show(r); sys.stdout.flush()
