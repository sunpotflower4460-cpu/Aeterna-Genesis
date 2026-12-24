"""go.py SET : whites with a liquid. Per plain ring of t=100: fate, and every 4 while it lives (columns = COL). Two beats of X at every tube place give C2 (same place, own mean) and turns in read.py from "ph"."""
import importlib.util, json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from flow import H, grow, run, th, rfftn, irfftn
import pilot3
q = importlib.util.spec_from_file_location("fate_protect", H.parent / "20261224-does-breath-protect" / "fate.py"); fate = importlib.util.module_from_spec(q); q.loader.exec_module(fate)
LAW = {**run.LAW, "un": .2, "hseed": 1, "ti": .3, "DF": .5, "r": 1., "eta": 1., "out": True}
COL = ["soap", "cells", "useA", "useB", "waste", "flowA", "spreadA", "backA", "flowB", "spreadB", "backB", "through", "through_abs", "speed", "A", "B", "x", "y", "z"]
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; T = P.get("T", 400); n = 48; P["eta"] = float(P["eta"])
    with np.errstate(all="ignore"): O = grow(P, P["seed"], T, react=P.get("react", True), ti=P["ti"])
    q = 2 * np.pi * np.fft.fftfreq(n, .6); g = np.meshgrid(q, q, 2 * np.pi * np.fft.rfftfreq(n, .6), indexing="ij"); I = np.indices((n,) * 3).reshape(3, -1).T; memo = {}
    def move(i):
        if i not in memo:
            memo.clear(); v = O[i][6].astype(float); s = 1 - th(O[i][0] / 100. - 1) if P["out"] else 1.; o = []
            for f, f0 in ((O[i][3].astype(float), P["a"]), (O[i][4].astype(float), P["B"])): F = rfftn(f); o += [-sum(p * irfftn(1j * x * F * (abs(x) < np.pi / .6 - 1e-9), f.shape) for p, x in zip(v, g)), P["DF"] * irfftn(-sum(x * x for x in g) * F, f.shape), P["r"] * s * (f0 - f)]
            memo[i] = v, o
        return memo[i]
    def look(L, i, m):
        U, X, Y, A, B, W, _ = O[i]; v, o = move(i); w = (np.argwhere(m) - L["at"] + 24) % 48 - 24.; c0 = w.mean(0); ax = np.linalg.svd(w - c0, full_matrices=False)[2][2]
        if "ax" in L and ax @ L["ax"] < 0: ax = -ax
        L["ax"] = ax; L.setdefault("log", []); L.setdefault("ms", []).append((i, m)); z = (I - L["at"] - c0 + 24) % 48 - 24.; h = z @ ax; hole = ((z * z).sum(1) - h * h < 4) & (abs(h) < 2); s = P["tau"] * th(U[m] / 100. - 1); vh = np.einsum("dj,d->j", v.reshape(3, -1)[:, hole], ax); vm = np.array([p[m].mean() for p in v])
        L["log"].append([float(x) for x in (np.maximum(U[m] / 100. - .5, 0).sum(), m.sum(), (s * A[m]).sum(), (s * B[m] * X[m]).sum(), (s * X[m]).sum(), *[q_[m].sum() for q_ in o], vh.mean() - vm @ ax, abs(vh).mean(), np.sqrt((v ** 2).sum(0)[m].mean()), A[m].mean(), B[m].mean(), *c0)])
    R = fate.fates(O, look=look)
    for x in R:
        ms = x.pop("ms", []); x.pop("ax", None); x["log"] = [[float(f"{q:.5g}") for q in l] for l in x.get("log", [])]; x["beats"] = []
        for a0, a1 in ((0, 25), (25, 50), (50, 75)):
            if len(ms) < a1: continue
            mm = np.logical_and.reduce([m for _, m in ms[a0:a1]]); F = np.array([O[i][1][mm] for i, _ in ms[a0:a1]], float); t = np.arange(a1 - a0); w = np.hanning(a1 - a0)[:, None]; F = (F - F.mean(0)) * w; sp = abs(np.fft.rfft(F.sum(1), 400)); fr = np.fft.rfftfreq(400, 4); ok = np.where((fr > 1 / 90) & (fr < 1 / 25))[0]; pw = [(abs(np.exp(-2j * np.pi * fr[j] * 4 * t) @ F) ** 2).sum() for j in ok]; j = ok[int(np.argmax(pw))]; e = np.exp(-2j * np.pi * fr[j] * 4 * t) @ F; f = np.zeros(mm.shape, complex); f[mm] = e; x["beats"].append(dict(cells=int(mm.sum()), period=round(1 / fr[j], 1), C2=round(float(abs(e.sum()) / abs(e).sum()), 3), amp=round(float(2 * abs(e).mean() / w.sum()), 4), turns=int(pilot3.push.ring.twist(ms[a0][1], f)[0])))
    V = np.array([np.sqrt((o[6].astype(float) ** 2).sum(0).mean()) for o in O[25:]]); r = dict(case=k, params={**P, "eta": str(P["eta"])}, soap=float((O[-1][0] > 100).mean()), speed=float(V.mean()), ok=bool(np.isfinite(O[-1][1]).all()), X_sd=float(np.std([o[1].mean() for o in O[50:]])), rings=R, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def go(C, d, jobs=4):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): print(r["case"], r["seconds"], "ok" if r["ok"] else "BROKEN", "soap %.3f speed %.4f" % (r["soap"], r["speed"]), [(x["fate"], x["t"], [(b["C2"], b["turns"], b["amp"]) for b in x["beats"][-1:]]) for x in r["rings"]], flush=True)
if __name__ == "__main__":
    s = sys.argv[1]
    if s == "test": go({"zz": dict(seed=225601, eta=1., T=204)}, "zztest", 1)
    if s == "a": go({f"a-{e}-D{D}-{q}": dict(seed=q, eta=e, DF=D) for q in (225601,) for D in (.5, .1) for e in ("inf", 10., 1., .1)}, "pilots")
    if s == "b": go({f"b-0.3-D0.1-{q}": dict(seed=q, eta=.3, DF=.1) for q in (225601, 225602)}, "pilots", 2)
    if s == "main": go(json.loads((H / "PLAN.json").read_text())["cases"], "evidence", int(sys.argv[2]))

    if s == "long": go(json.loads((H / "PLAN_long.json").read_text())["cases"], "evidence_long", int(sys.argv[2]))
