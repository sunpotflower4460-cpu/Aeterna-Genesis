"""compare.py : NOT REGISTERED. Same soap white (two seeds), other laws from t=0: push b from strong to none, and a white whose chemistry does not beat (react=0: X is there and pushes, no reactions).
For every ring that lives t<=100..400, last half: amount of soap M(t), radius across the hole R(t), thickness H(t), X inside, and the work the chemistry does on the soap, sum b X du (soap law: u_t = lap(mu - b X), so the energy has the term -b X u; the stored dW has the opposite sign, read.py turns it; what is put in during one beat and does not come back must leave as heat).
Nothing is touched after t=0. -> pilots/*.json"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-same-ring")]
import run
LAW = {**run.LAW, "un": .2}
def grow_ring(a):
    name, s, b, react = a; t0 = time.time(); P = {**LAW, "b": b, "chi": 1.5 * b, "hseed": 1}; O = run.rhythm.grow(P, s, 400, n=48, react=react); out = []
    for x in run.pilotr.follow(O, P, 4):
        if x["kind"] != 1 or x["plain"] <= .5 * len(x["y"]) or x["t0"] > 100 or x["t0"] + x["life"] < 400: continue
        m = x["mask"]; g = binary_dilation(np.pad(m, 3, mode="wrap"), iterations=3)[3:-3, 3:-3, 3:-3]; v = np.argwhere(g).astype(float); c = np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi; v = (v - c + 24) % 48 - 24; ax = np.linalg.svd(v[m[g]] - v[m[g]].mean(0), full_matrices=False)[2][2]
        U = np.array([o[0][g] for o in O], float) / 100 - 1; X = np.array([o[1][g] for o in O], float); w = np.maximum(U + .5, 0); z = v @ ax; r = np.sqrt(np.maximum((v ** 2).sum(1) - z ** 2, 0)); M = w.sum(1)
        dW = -b * ((X[1:] + X[:-1]) / 2 * np.diff(U, axis=0)).sum(1); out.append(dict(at=[round(float(q) % 48, 2) for q in c], M=M.round(3).tolist(), R=((w * r).sum(1) / M).round(4).tolist(), Hh=(np.sqrt((w * z * z).sum(1) / M)).round(4).tolist(), X=((w * X).sum(1) / M).round(4).tolist(), dW=dW.round(5).tolist(), beat=run.pilotr.beat(O, x, 4)))
    (H / "pilots" / f"{name}.json").write_text(json.dumps(dict(case=name, seed=s, b=b, react=react, every=4, seconds=round(time.time() - t0), rings=out))); return name, len(out), round(time.time() - t0)
if __name__ == "__main__":
    J = [(f"b{abs(b)}-{s}", s, b, True) for b in (-.1, -.05, -.025, -.2) for s in (225101, 225104)] + [(f"still-{s}", s, -.1, False) for s in (225101, 225104)] + [(f"b0-{s}", s, 0., True) for s in (225101, 225104)]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(grow_ring, [j for j in J if not (H / "pilots" / f"{j[0]}.json").exists()]): print(*r, flush=True)
