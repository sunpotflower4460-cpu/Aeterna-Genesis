"""check.py DIR [jobs] : touches the boxes in which a donut lived on (registered checks + twice the time). -> checks.json"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import center_of_mass
import donut, sparse


def finer(u, m):
    n = len(u); A = np.fft.fftshift(np.fft.fftn(u)); B = np.zeros((m,) * 3, complex); c = (m - n) // 2; B[c:c + n, c:c + n, c:c + n] = A; return np.fft.ifftn(np.fft.ifftshift(B)).real * (m / n) ** 3


def one(a):
    name, kind, D = a; u = np.load(f"{D}/{name}.npy"); n, h, dt, T, law = 48, .6, .05, 200, "soap"
    if kind.startswith("poke"): r = np.random.default_rng(7).normal(size=u.shape); u = u + float(kind[4:]) * (r - r.mean())
    if kind == "finer": n, h, dt, T = 72, .4, .05 * (4 / 9), 100; u = finer(u, 72)
    if kind == "no-hold": law = "oil"
    if kind == "longer": T = 1000
    F, E = sparse.grow(f"{D}/{name}-{kind}", 3, n, h, dt, T, 20, u, law=law); q = donut.tori.follow(F, 20); P = lambda f: [{k: int(v) for k, v in d.items()} for d in donut.donuts(f)]
    return dict(run=name, check=kind, T=T, start=P(np.clip(100 * (np.load(f"{D}/{name}.npy") + 1), 0, 255).astype("u1")), end=P(F[-1]), tori=q["tori"], tracks=[dict(t0=t["t0"], t1=t["t1"], first=t["cells"][0], last=t["cells"][-1]) for t in q["tracks"][:10]])


if __name__ == "__main__":
    R = [json.loads(p.read_text()) for p in sorted((sparse.HERE / "evidence").glob("m*.json"))]; names = [r["case"] for r in R if r["lives"]]; print(names); out = []
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(one, [(n, k, sys.argv[1]) for k in ("no-hold", "poke0.1", "poke0.3", "finer", "longer") for n in names]): out.append(r); print(r["run"], r["check"], "plain", sum(d["ends"] == 1 for d in r["start"]), "->", sum(d["ends"] == 1 for d in r["end"]), r["tracks"], flush=True)
    (sparse.HERE / "checks.json").write_text(json.dumps(out))
