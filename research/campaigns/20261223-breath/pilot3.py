"""pilot3.py DIR name seed T n F g k b chi D Ds mean : one 3D pilot from even white, then a short look: pieces, holes, beat of the whole box"""
import sys, time, pickle, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261223-push-back")); import push, breath
tori = push.ring.tori; donut = push.ring.donut
def look(f):
    o = []
    for q in tori.shape.report(f > 100, 20): o.append((int(q["cells"]), int(q["handles"]), bool(tori.wraps(q["mask"])), bool(q["handles"] == 1 and donut.ends(q["mask"]) == 1)))
    return sorted(o, reverse=True)
if __name__ == "__main__":
    D, name, seed, T, n, *p = sys.argv[1:]; n = int(n); T = float(T); t0 = time.time(); ev = 4
    L, O = breath.grow(dict(zip(("F", "g", "k", "b", "chi", "D", "Ds", "mean"), [[float(x)] for x in p])), [int(seed)], T, n=n, every=ev)
    U = np.array([x[0][0] for x in O]); np.save(f"{D}/{name}.u.npy", U); np.save(f"{D}/{name}.log.npy", L)
    print(name, seed, p, f"{time.time() - t0:.0f}s ok", bool(np.isfinite(L).all()), "beat", breath.lasting(L[:, 5, 0]), "A", breath.lasting(L[:, 1, 0]))
    for t in np.linspace(T / 8, T, 8): q = look(U[int(t / ev)]); print("  t", int(t), "share", round(float((U[int(t / ev)] > 100).mean()), 3), "pieces", len(q), "plain donuts", sum(x[3] for x in q), "[cells, holes, wraps, plain]", q[:5])
