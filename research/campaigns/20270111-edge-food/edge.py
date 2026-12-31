"""edge.py PLAN DIR JOBS [HOW MANY] : cases -> DIR/*.json, *.npz. Only looks; the run is never touched.
case: seed, old (file with the same white in the old world), middle = "bag" or "ring": the box edge is laid so that this body of the old record is in the middle (decided before t = 0), Ae, Be = food at the edge.
Every ring, ball, bag of t = 400 is followed (20270109-one-ring); X every 4, A and B every 20. The big body as in 20270110-bag (food and X, Y inside and outside)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = H.parent; sys.path.insert(0, str(H)); import film; from film import grow
sys.path.insert(0, str(C / "20270110-bag")); import bag; assert bag.film.__file__ == str(H / "film.py")
from bag import split, shut, ring, big, own, LAW, T1, T0, EV
from after_chi import chi as euler
_r = own.rises
def rises(x, t0):
    """as before, but a body that does not beat has no rises (the old one stops with an error there)"""
    x = np.asarray(x, float)
    if len(x) < 20 or np.ptp(x) < 1e-3: return np.array([])
    try: return np.asarray(_r(list(x), t0))
    except IndexError: return np.array([])
own.rises = rises
def end_soap(old):
    return np.load(C / old)["soap"][-1] > 100
def bodies(m):
    l = split(m); c = np.bincount(l[l > 0]); return sorted([(int(c[i]), {1: "ball", 0: "ring", 2: "bag"}.get(euler(l == i), "more"), l == i) for i in np.where(c > 100)[0]], key=lambda b: -b[0])
def centre(m): n = len(m); return np.angle(np.exp(2j * np.pi * np.argwhere(m) / n).mean(0)) * n / 2 / np.pi % n
def lay(old, kind):
    """index of the edge planes: half a box from the centre of the largest body of this kind"""
    m = end_soap(old); b = next(b for b in bodies(m) if b[1] == kind); return [int(round(q + len(m) / 2)) % len(m) for q in centre(b[2])]
def depth(n, at): d = [np.minimum((g - a) % n, (a - 1 - g) % n) for g, a in zip(np.indices((n,) * 3), at)]; return np.minimum.reduce(d)
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; P["eta"] = float(P["eta"]); P["edge"] = True; P["at"] = lay(P["old"], P["middle"]); K = {"from": T1}
    with np.errstate(all="ignore"): O = grow(P, P["seed"], P["T"], n=48, h=.6, ti=P["ti"], n0=48, film=K)
    t1 = time.time(); o = (T0 - T1) // EV; R = ring.follow(O, {"F": [q[:3] for q in K["F"][o:]], "t": K["t"][o:]}); G, m = big(O, K["F"]); D = depth(48, P["at"]); m0 = end_soap(P["old"]); me = O[-1][0] > 100
    r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), same=float((m0 & me).sum() / (m0 | me).sum()), big=dict(track=G, depth=[int(D[m].min()), float(D[m].mean())]), bodies=[])
    for L in R:
        e = euler(L["m"]); r["bodies"].append(dict(kind="bag" if e == 2 else L["kind"], at=L["at"], end=L["end"], t=L["t"], depth=[int(D[L["m"]].min()), float(D[L["m"]].mean())], X=L["X"], cells=[int(s["cells"]) for s in L["S"][::5]], A=[round(s["A"], 5) for s in L["S"][::5]], B=[round(s["B"], 5) for s in L["S"][::5]]))
    M = {nm: np.mean([f[i] for f in K["F"][-50:]], 0).astype("f2") for i, nm in enumerate("uABY")}; M["X"] = np.mean([q[1] for q in O[-50:]], 0).astype("f2")
    r["seconds"] = [round(t1 - t0), round(time.time() - t1)]; (H / d / f"{k}.json").write_text(json.dumps(r)); np.savez_compressed(H / d / f"{k}.npz", soap=np.array([q[0] for q in O[T1 // EV::25]]), **M); return r
def show(r):
    print(r["case"], r["seconds"], "s", "ok" if r["ok"] else "BROKEN", "same soap as the old world %.3f" % r["same"])
    for b in sorted(r["bodies"], key=lambda b: b["depth"][1]):
        x = np.array(b["X"][-250:]); s = own.rises(b["X"][-375:], 0); print("   %-4s %-6s %5d depth %2d/%4.1f A %.3f B %.3f X %.2f-%.2f beats" % (b["kind"], b["end"], b["cells"][-1], *b["depth"], np.mean(b["A"][-20:]), np.mean(b["B"][-20:]), x.min(), x.max()), np.round(np.diff(s), 0).tolist() if np.ptp(x) > .05 else "-")
    g = r["big"]["track"]; f = lambda k, a, b: np.mean([z[k] for z in g if a <= z["t"] < b and k in z] or [np.nan])
    for a, b in ((600, 900), (r["params"]["T"] - 300, 9999)): print("   big body, from", a, "in/out:", " ".join("%s %.3f/%.3f" % (k, f(k + "in", a, b), f(k + "out", a, b)) for k in "ABXY"))
if __name__ == "__main__":
    Q = json.loads((H / sys.argv[1]).read_text())["cases"]; d = sys.argv[2]; (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in Q.items() if not (H / d / f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv) > 4 else None]): show(r); sys.stdout.flush()
