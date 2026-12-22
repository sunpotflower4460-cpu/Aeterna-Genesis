"""Soap-like molecules in water, little of them, from an even mix + tiny noise, left alone. Same law and stepping as `soap` in 20261222-many-whites/spectral.py.
python sparse.py DIR [jobs]    runs PLAN.json (3D first, then 2D), one json per run in evidence/ ; finished runs are skipped."""
import hashlib, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.fft import rfftn, irfftn
import donut
HERE = Path(__file__).resolve().parent; tori = donut.tori


def grow(out, dim, n, h, dt, T, every, u, e1=2., e2=2., ti=.3, law="soap"):
    k = 2 * np.pi * np.fft.fftfreq(n, h); ks = np.meshgrid(*[k] * (dim - 1), 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in ks); bt = lambda f: irfftn(f, u.shape)
    U = rfftn(u); S = k2 * (k2 * k2 + 4 * k2 + 6); F = []; E = []
    for s in range(round(T / dt) + 1):
        W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; lu = bt(-k2 * U); w = lu - W1
        if s % round(every / dt) == 0:
            if not np.isfinite(u).all(): break
            F.append(np.clip(100 * (u + 1), 0, 255).astype("u1")); E.append([s * dt, float((w * w).mean() / 2 + e1 / 2 * (u * lu).mean() - e2 * ((u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3)).mean()), float(u.mean()), float(np.median(u))])
        if law == "oil": U = (U - dt * k2 * rfftn(u ** 3 - 3 * u)) / (1 + dt * k2 * (2 + k2))             # only surface tension: nothing holds a hole open
        else: mu = bt(-k2 * rfftn(w)) - W2 * w + e1 * lu - e2 * W1; U = (U * (1 + dt * S) - dt * k2 * rfftn(mu)) / (1 + dt * S)
        u = bt(U)
    F = np.array(F); F.tofile(out + ".core"); np.save(out + ".npy", u); return F, E


def judge(F, T, every):
    q = tori.follow(F, every); L = []
    for t in q["tracks"]:
        half = t["cells"][len(t["cells"]) // 2:]
        t["steady"] = bool(t["t1"] >= T - every - 1e-6 and t["life"] >= T / 4 and max(half) / min(half) < 1.1)
    shots = np.unique(np.linspace(0, len(F) - 1, 11).astype(int)); D = {int(i * every): [{k: int(v) for k, v in d.items()} for d in donut.donuts(F[i])] for i in shots}
    end = D[max(D)]
    for t in q["tracks"]:                                                  # plain = no branch at the end and at the last looks since the middle of its life
        mid = (t["t0"] + t["t1"]) / 2; t["plain"] = bool(t["steady"] and all(any(d["ends"] == 1 and abs(d["cells"] - t["cells"][min(round((tt - t["t0"]) / every), len(t["cells"]) - 1)]) <= .03 * d["cells"] for d in ds) for tt, ds in D.items() if tt >= mid))
    return dict(pieces=q["pieces"], tori=q["tori"], tracks=q["tracks"][:40], looks=D, plain_at_end=sum(d["ends"] == 1 for d in end), lives=sum(t["plain"] for t in q["tracks"]))


def one(a):
    name, c, D = a; t0 = time.time(); dim, n = c["dim"], c["n"]; u = 1e-2 * np.random.default_rng(c["seed"]).normal(size=(n,) * dim); u += c["mean"] - u.mean()
    F, E = grow(f"{D}/{name}", dim, n, .6, .05, c["T"], 10, u); r = dict(case=name, params=c, frames=len(F), fill=[round(float((f > 100).mean()), 4) for f in F], curve=[[float("%.7g" % v) for v in e] for e in E], core_sha256=hashlib.sha256(F.tobytes()).hexdigest())
    if dim == 3: r.update(judge(F, c["T"], 10))
    else: # 2D: discs, stripes and rings (a ring here is a closed wall around a hole, not a torus)
        out = []
        for f in F[::10]: lab, k = ndimage.label(f > 100); out.append([k, sum(ndimage.label(np.pad(lab[s] != i + 1, 1, constant_values=True))[1] > 1 for i, s in enumerate(ndimage.find_objects(lab)))])
        r["pieces_rings"] = out
    r["seconds"] = round(time.time() - t0); (HERE / "evidence" / f"{name}.json").write_text(json.dumps(r)); return r


if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); (HERE / "evidence").mkdir(exist_ok=True); C = json.loads((HERE / "PLAN.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        for r in ex.map(one, [(k, c, D) for k, c in C.items() if not (HERE / "evidence" / f"{k}.json").exists()]): print(r["case"], f'{r["seconds"]}s fill {r["fill"][-1]}', f'plain donuts at end {r["plain_at_end"]} lived on {r["lives"]}' if "lives" in r else r["pieces_rings"][-1], flush=True)
