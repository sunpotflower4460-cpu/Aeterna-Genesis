"""fate.py : what becomes of every plain ring that is there at t=100. One white, untouched after t=0. fate: kept / joined (its place now holds a much bigger piece) / closed (hole gone, about the same soap) / branched / gone"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261224-same-ring")]
import run
from pilotr import tori, donut
LAW = {**run.LAW, "un": .2}
def pieces(U): return [(q["mask"], int(q["handles"]), tori.wraps(q["mask"])) for q in tori.shape.report(U > 100, 20)]
def fates(O, ev=4, t0=100, look=None):
    out = []; live = []
    for m, k, w in pieces(O[t0 // ev][0]):
        if k == 1 and not w and donut.ends(m) == 1: live.append(dict(m=m, n0=int(m.sum()), at=[round(float(q), 1) for q in np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi % 48], M=[]))
    out = live[:]
    for i in range(t0 // ev, len(O)):
        U = O[i][0]; P = pieces(U); nx = []
        for L in live:
            ov = [(int((L["m"] & m).sum()), j) for j, (m, _, _) in enumerate(P)]; b, j = max(ov, default=(0, -1)); m, k, w = P[j] if b else (None, 0, False)
            if b == 0: L["fate"] = "gone"
            elif w or m.sum() > 1.35 * L["m"].sum(): L["fate"] = "joined"
            elif k == 0: L["fate"] = "closed"
            elif k > 1: L["fate"] = "branched"
            else:
                if look: look(L, i, m)
                L["m"] = m; L["M"].append(round(float(np.maximum(U[m] / 100. - .5, 0).sum()), 1)); nx.append(L); continue
            L["t"] = i * ev
        live = nx
    for L in live: L["fate"] = "kept" if donut.ends(L["m"]) == 1 else "branched"; L["t"] = (len(O) - 1) * ev
    for L in out: L.pop("m")
    return out
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; ex = {q: P[q] for q in ("e1", "e2", "ti") if q in P}
    with np.errstate(all="ignore"): O = run.rhythm.grow(P, P["seed"], P.get("T", 400), n=48, react=P.get("react", True), **ex); R = fates(O)
    r = dict(case=k, params=P, soap=round(float((O[-1][0] > 100).mean()), 4), rings=R, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def go(C, d, jobs=4):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): print(r["case"], r["seconds"], "soap", r["soap"], [(x["fate"], x["t"], x["n0"]) for x in r["rings"]], flush=True)
if __name__ == "__main__":
    st = dict(react=False, b=-.1, chi=-.15, hseed=1)
    if sys.argv[1] == "a": go({f"a-{n}-{s}": {**st, **c, "seed": s} for s in (225201,) for n, c in dict(m90=dict(mean=-.90), m88=dict(mean=-.88), ti2=dict(ti=.2), ti4=dict(ti=.4), e2lo=dict(e2=1.6), e2hi=dict(e2=2.4), e1lo=dict(e1=1.6), e1hi=dict(e1=2.4)).items()}, "pilots")
    if sys.argv[1] == "b": go({f"b-{n}-{s}": {**st, **c, "seed": s} for n, c in {"ti33": dict(ti=.33), "ti35": dict(ti=.35), "ti37": dict(ti=.37), "ti40e24": dict(ti=.4, e1=2.4)}.items() for s in (225201, 225202, 225203)}, "pilots")
    if sys.argv[1] == "c": go({f"c-{n}-{s}": dict(ti=.4, b=-.2, chi=-.3, hseed=1, seed=s, react=r) for s in (225204, 225205, 225206, 225207) for n, r in (("still", False), ("beat", True))}, "pilots")
    if sys.argv[1] == "d": go({f"d-{n}-{s}": {"b": -.2, "chi": -.3, "hseed": 1, "seed": s, **c} for s in (225204, 225205) for n, c in dict(steady=dict(ti=.4, B=1.5), plusbeat=dict(ti=.4, b=.2, chi=.3), plusstill=dict(ti=.4, b=.2, chi=.3, react=False), halfbeat=dict(ti=.4, b=-.1, chi=-.15)).items()}, "pilots")
    if sys.argv[1] == "e": go({f"e-{n}-{s}": {"b": -.2, "chi": -.3, "hseed": 1, "seed": s, "mean": -.89, **c} for s in (225204, 225205) for n, c in dict(beat={}, still=dict(react=False)).items()}, "pilots")
    if sys.argv[1] == "main": go(json.loads((H / "PLAN.json").read_text())["cases"], "evidence")
