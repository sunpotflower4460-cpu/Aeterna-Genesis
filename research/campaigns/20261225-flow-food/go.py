"""go.py SET JOBS : pilots. Rings of t=100: fate (fate.py), and every 4 while they live: food budget summed over every step, flow through the hole, share of own soap left for each dye assumption. Box: the same food budget over all soap."""
import importlib.util, json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from flow2 import H, grow, run, th
from dye import Dye
import beat
q_ = importlib.util.spec_from_file_location("fate_protect", H.parent / "20261224-does-breath-protect" / "fate.py"); fate = importlib.util.module_from_spec(q_); q_.loader.exec_module(fate)
LAW = {**run.LAW, "un": .2, "hseed": 1, "ti": .3, "b": -.2, "chi": -.3, "DF": .1, "r": 1., "eta": .3, "out": True}; DYE = [(0., .2), (.01, .2), (.1, .2), (.01, .4), (.1, .4)]
COL = ["soap", "cells"] + [f"{a}{f}" for f in "AB" for a in ("use", "flow", "spread", "back")] + ["waste", "A", "B", "through", "speed"]
rings = lambda U: [m for m, k, w in fate.pieces(U) if k == 1 and not w and fate.donut.ends(m) == 1]
def one(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; P["eta"] = float(P["eta"]); n = int(P.get("n", 48)); h = 28.8 / n; T = P.get("T", 400); D = Dye(n, h, DYE, mark=lambda u: rings(np.clip(100 * (u + 1), 0, 255).astype("u1"))) if P.get("dye") else None
    with np.errstate(all="ignore"): O = grow(P, P["seed"], T, n=n, h=h, react=P.get("react", True), ti=P["ti"], watch=D, budget=True, n0=48)
    I = np.indices((n,) * 3).reshape(3, -1).T; vol = (h / .6) ** 3
    def row(o, m): U = o[0]; return [np.maximum(U[m] / 100. - .5, 0).sum() * vol, m.sum() * vol, *[z[m].sum() * vol for z in o[7]], .2 * 4 * (th(U[m] / 100. - 1) * o[1][m]).sum() * vol, o[3][m].mean(), o[4][m].mean()]
    def look(L, i, m):
        o = O[i]; w = ((np.argwhere(m) - L["c"] + n / 2) % n - n / 2) if "c" in L else None
        if w is None: L["c"] = np.angle(np.exp(2j * np.pi * np.argwhere(m) / n).mean(0)) * n / 2 / np.pi % n; L["log"], L["dye"] = [], []; w = (np.argwhere(m) - L["c"] + n / 2) % n - n / 2
        c0 = w.mean(0); ax = np.linalg.svd(w - c0, full_matrices=False)[2][2]; ax = -ax if "ax" in L and ax @ L["ax"] < 0 else ax; L["ax"] = ax; z = ((I - L["c"] - c0 + n / 2) % n - n / 2) * h / .6; q = z @ ax; hole = ((z * z).sum(1) - q * q < 4) & (abs(q) < 2); v = o[6].astype(float); vm = np.array([p[m].mean() for p in v]); L["log"].append([float(x) for x in (*row(o, m), np.einsum("dj,d->j", v.reshape(3, -1)[:, hole], ax).mean() - vm @ ax, np.sqrt((v ** 2).sum(0)[m].mean()))])
        if D: C = D.out[4 * i][:, L["j"]] / 200.; g = [(o[0] / 200. + s) * m for _, s in DYE]; L["dye"].append([round(float((c * w_).sum() / w_.sum()), 4) for c, w_ in zip(C, g)])
    j = [0]; pl = fate.pieces
    R0 = rings(O[25][0]); assert D is None or (len(R0) == len(D.M0) and all(np.array_equal(x, y) for x, y in zip(R0, D.M0)))
    def look0(L, i, m):
        if "j" not in L: L["j"] = next(q for q, x in enumerate(R0) if np.array_equal(x, m))
        look(L, i, m)
    R = fate.fates(O, look=look0)
    for x in R:
        for q in ("c", "ax", "j"): x.pop(q, None)
        x["log"] = [[float(f"{q:.5g}") for q in l] for l in x.get("log", [])]
    B = [[float(f"{x:.5g}") for x in row(o, o[0] > 100)] for o in O[25:]]; V = np.array([np.sqrt((o[6].astype(float) ** 2).sum(0).mean()) for o in O[25:]])
    more = dict(tracks=beat.track(O)) if P.get("beat") else {}
    r = dict(case=k, params={**P, "eta": str(P["eta"])}, ok=bool(np.isfinite(O[-1][1]).all()), speed=float(V.mean()), Xmean=[float(f"{o[1].mean():.4g}") for o in O[25:]], box=B, rings=R, **more, substeps=D.sub if D else None, least_rho=D.low if D else None, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def say(r):
    b = np.array(r["box"]); u = b[:, 2].sum(); return f'{r["case"]} {r["seconds"]}s', "ok" if r["ok"] else "BROKEN", "speed %.4f" % r["speed"], "X swing %.2f" % np.std(r["Xmean"]), "all soap, A: use/soap %.4f flow %.4f spread %.3f back %.3f" % (u / b[:, 0].sum(), *(b[:, j].sum() / u for j in (3, 4, 5))), [(x["fate"], x["t"], "flowA %.4f" % (np.array(x["log"])[:, 3].sum() / np.array(x["log"])[:, 2].sum()) if x["log"] else "", x["dye"][-1] if x.get("dye") else "") for x in r["rings"]]
def go(C, d, jobs):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(one, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): print(*say(r), flush=True)
if __name__ == "__main__" and sys.argv[1] == "sure": go(json.loads((H / "PLAN_sure.json").read_text())["cases"], "evidence", int(sys.argv[2]))
elif __name__ == "__main__": go(json.loads((H / "PLAN_beat.json").read_text())[sys.argv[1]] if sys.argv[1] in ("ladder", "confirm") else json.loads((H / "PLAN_push.json").read_text())["cases"] if sys.argv[1] == "push" else json.loads((H / "PLAN_pilot.json").read_text())[sys.argv[1]], "pilots", int(sys.argv[2]))
