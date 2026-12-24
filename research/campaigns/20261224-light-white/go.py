"""go.py SET : every plain ring (one hole, not across the box, no branch) that ever appears after t=60, bright (I > 2) or dark (I < 2), followed by overlap until it ends or the run ends. Dark ones: number of phase-turn points (vortex line) inside."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import binary_dilation
from scout import *
import fast; OLD_ENDS = donut.ends; donut.ends = fast.make(donut.whole)  # same answer, much faster (fast.py tests it)
LAW = {**BASE, "g0": 2.11, "S0": 3.}; EV = 4
def turns(ph):
    w = lambda q: (q + np.pi) % (2 * np.pi) - np.pi; o = np.zeros(ph.shape, bool)
    for a, b in ((0, 1), (1, 2), (0, 2)): s = lambda q, x: np.roll(q, -1, x); c = w(s(ph, a) - ph) + w(s(s(ph, a), b) - s(ph, a)) + w(s(ph, b) - s(s(ph, a), b)) + w(ph - s(ph, b)); o |= abs(c) > 3
    return o
def near(m):
    p = np.pad(m, 1, mode="wrap"); return binary_dilation(p, iterations=1)[1:-1, 1:-1, 1:-1]
def track(F, t0=60):
    live, out, count = [], [], []
    for i in range(t0 // EV, len(F)):
        I, ph = F[i][0], F[i][1].astype(float); P = [(q["mask"], int(q["handles"]), bool(tori.wraps(q["mask"]))) for q in tori.shape.report(I < 2, 20)] if (I < 2).mean() < .9 else []; Z = [(q["mask"], int(q["handles"]), bool(tori.wraps(q["mask"]))) for q in tori.shape.report(I > 2, 20)] if (I > 2).mean() < .9 else []; new = []; tp = None
        count.append((len(P), sum(k == 1 and not w for _, k, w in P), len(Z), sum(k == 1 and not w for _, k, w in Z)))
        for kind, S in (("dark", P), ("bright", Z)):
            used = set()
            for L in [l for l in live if l["kind"] == kind]:
                e = near(L["m"]); ov = [(int((e & m).sum()), j) for j, (m, _, _) in enumerate(S)]; b, j = max(ov, default=(0, -1)); m, k, w = S[j] if b else (None, 0, False)
                if not b: L["end"] = "gone"
                elif j in used or w or m.sum() > 1.6 * L["m"].sum(): L["end"] = "joined"
                elif k == 0: L["end"] = "hole lost"
                elif k > 1: L["end"] = "branched"
                else: L["m"] = m; used.add(j); L["cells"].append(int(m.sum())); L["dark"].append(round(float(np.maximum(2 - I[m], 0).sum() if kind == "dark" else I[m].sum()), 1)); new.append(L); continue
            for j, (m, k, w) in enumerate(S):
                if k == 1 and not w and j not in used and donut.ends(m) == 1:
                    if tp is None: tp = turns(ph)
                    L = dict(kind=kind, t0=i * EV, m=m, cells=[int(m.sum())], dark=[round(float(np.maximum(2 - I[m], 0).sum() if kind == "dark" else I[m].sum()), 1)], line=int((tp & near(m)).sum())); new.append(L); out.append(L)
        live = new
    for L in live: L["end"] = "alive"
    for L in out: L.pop("m"); L["life"] = (len(L["cells"]) - 1) * EV
    return out, count
def job(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, **c}; bk = []; T = P.get("T", 800); F = grow(P, int(P["seed"]), T, n=int(P.get("n", 64)), L=48., dt=P.get("dt", .05), every=EV, book=bk); R, N = track(F); z = np.array(bk)[::4]
    I = F[-1][0]; full = float((I > 2).mean()); r = dict(case=k, params=P, filled=full, rings=R, count=N, book=[[float(f"{x:.4g}") for x in q] for q in z], seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def say(r): l = r["rings"]; return r["case"], r["seconds"], "filled %.2f" % r["filled"], {q: dict(born=sum(x["kind"] == q for x in l), life40=sum(x["kind"] == q and x["life"] >= 40 for x in l), alive=sum(x["kind"] == q and x["end"] == "alive" and x["life"] >= 40 for x in l), longest=max([x["life"] for x in l if x["kind"] == q], default=0)) for q in ("dark", "bright")}
def go(C, d, jobs):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(job, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): print(*say(r), flush=True)
if __name__ == "__main__":
    s, jobs = sys.argv[1], int(sys.argv[2])
    if s == "a": go({f"a-g{g}-d{d}-{q}": dict(g0=g, d=d, seed=q) for q in (226001, 226002) for g, d in ((2.11, .06), (2.2, .06), (2.11, .2), (2.2, .02))}, "pilots", jobs)
    if s == "b": go({f"b-S{S}-g{g}-{q}": dict(S0=S, cs=.5, g0=g, seed=q, n=48, T=500) for q in (226011,) for S in (5.2, 5.6, 6.) for g in (2.1, 2.105, 2.11, 2.12)}, "pilots", jobs)
    if s == "main": go(json.loads((H / "PLAN.json").read_text())["cases"], "evidence", jobs)
