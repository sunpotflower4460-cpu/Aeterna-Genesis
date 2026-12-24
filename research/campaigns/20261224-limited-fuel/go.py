"""go.py SET : whites with limited food. Per plain ring of t=100: fate (fate.py) and, every 4 while it lives, food taken (A, B), waste let out, the part of each on the hole side of the tube, and where on the ring (first moment)."""
import importlib.util, json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from fuel import H, grow, run, th
q = importlib.util.spec_from_file_location("fate_protect", H.parent / "20261224-does-breath-protect" / "fate.py"); fate = importlib.util.module_from_spec(q); q.loader.exec_module(fate)
LAW = {**run.LAW, "un": .2, "hseed": 1, "ti": .4, "DF": .5, "r": 20.}
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; T = P.get("T", 400)
    with np.errstate(all="ignore"): O = grow(P, P["seed"], T, react=P.get("react", True), ti=P["ti"])
    def look(L, i, m):
        U, X, Y, A, B, W = O[i]; v = (np.argwhere(m) - L["at"] + 24) % 48 - 24.; v -= v.mean(0)
        if "ax" not in L: L["ax"] = np.linalg.svd(v, full_matrices=False)[2]; L["log"] = []
        z = v @ L["ax"].T; rh = np.hypot(z[:, 0], z[:, 1]); s = P["tau"] * th(U[m] / 100. - 1); f = (s * A[m], s * B[m] * X[m], s * X[m]); h = rh < rh.mean(); L["log"].append([float(x) for x in (np.maximum(U[m] / 100. - .5, 0).sum(), m.sum(), h.mean(), *[q.sum() for q in f], *[q[h].sum() / q.sum() for q in f], *[y for q in f for y in (q @ z) / q.sum()], A[m].mean(), B[m].mean(), W[m].mean())])
    R = fate.fates(O, look=look)
    for x in R: x.pop("ax", None); x["log"] = [[float(f"{q:.5g}") for q in l] for l in x.get("log", [])]
    U = O[-1][0] > 100; Z = [np.array([o[j].mean() for o in O]) for j in (1, 3, 4, 5)]
    r = dict(case=k, params=P, soap=float(U.mean()), left_A=float(O[-1][3][U].mean()), left_B=float(O[-1][4][U].mean()), box=[[round(float(q), 4) for q in z] for z in Z], rings=R, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def go(C, d, jobs=4):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): z = np.array(r["box"][0][50:]); print(r["case"], r["seconds"], "soap %.3f A %.2f B %.2f box X sd %.3f" % (r["soap"], r["left_A"], r["left_B"], z.std()), [(x["fate"], x["t"], x["n0"]) for x in r["rings"]], flush=True)
if __name__ == "__main__":
    s = sys.argv[1]
    if s == "a": go({f"a-{n}-{r}-{q}": dict(seed=q, r=r, **c) for q in (225204,) for r in (20., 1., .3, .1, .03) for n, c in dict(push={}, nopush=dict(b=0., chi=0.)).items()}, "pilots")
    if s == "main": go(json.loads((H / "PLAN.json").read_text())["cases"], "evidence")
    if s == "b": go({f"b-{n}-{r}-{q}": dict(seed=q, r=r, **(dict(b=0., chi=0.) if n == "nopush" else {})) for n, r, q in [("nopush", r, q) for r in (20., .1, .03) for q in (225205, 225206)] + [("push", .03, 225205), ("push", .01, 225205)]}, "pilots")
    if s == "again": go(json.loads((H / "PLAN2.json").read_text())["cases"], "evidence2")
