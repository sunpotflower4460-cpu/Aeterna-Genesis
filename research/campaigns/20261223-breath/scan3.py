"""scan3.py seed count OUT.json : 3D pilots, small box (32^3), random laws, A avoids soap, push from very weak to strong. Every closed piece is followed by itself."""
import sys, json, time, numpy as np, pilot3, breath
tori, donut = pilot3.tori, pilot3.donut
def follow(U, ev, step=1):
    live, done = [], []
    for i in range(0, len(U), step):
        u = U[i] / 100. - 1; w = np.maximum(u + .5, 0); new = []
        for q in tori.shape.report(U[i] > 100, 20):
            m = q["mask"]
            if tori.wraps(m) or q["handles"] > 1: continue
            kind = int(q["handles"]); old = [L for L in live if L["kind"] == kind and (L["m"] & m).sum() > .4 * min(L["m"].sum(), m.sum())]; L = old[0] if len(old) == 1 and not any(old[0] is x for x in new) else dict(kind=kind, y=[], plain=0, t0=i * ev, pos=[]); L["m"] = m
            L["y"].append(round(float(w[m].sum()), 2)); L["plain"] += int(kind == 1 and donut.ends(m) == 1); new.append(L)
            if not any(L is x for x in done): done.append(L)
        live = new
    for L in done: L.pop("m"); L.pop("pos"); L["life"] = (len(L["y"]) - 1) * ev * step; L["beat"] = breath.lasting(L["y"]) if len(L["y"]) >= 24 else None
    return sorted(done, key=lambda L: -L["life"])
if __name__ == "__main__":
    r = np.random.default_rng(int(sys.argv[1])); lg = lambda a, b: float(np.exp(r.uniform(np.log(a), np.log(b)))); R = []
    for j in range(int(sys.argv[2])):
        t0 = time.time(); g = lg(1, 5); P = dict(F=lg(.02, .2), g=g, k=lg(.05, .4), b=-lg(.05, 2), chi=-lg(.1, 1), D=lg(.02, .3), Ds=lg(.3, 3), mean=float(r.uniform(-.93, -.86))); sd = int(sys.argv[1]) * 1000 + j
        with np.errstate(all="ignore"): L, O = breath.grow({k: [v] for k, v in P.items()}, [sd], 300, n=32, every=4)
        U = np.array([x[0][0] for x in O]); tr = follow(U, 4); d = [x for x in tr if x["kind"] == 1 and x["plain"] > .5 * len(x["y"])]; bl = [x for x in tr if x["kind"] == 0]
        R.append(dict(P=P, seed=sd, ok=bool(np.isfinite(L).all()), last=[round(float(x), 4) for x in L[-1, :, 0]], box=breath.lasting(L[:, 5, 0]), donuts=d[:4], balls=bl[:6])); json.dump(R, open(sys.argv[3], "w"))
        print(sd, f"{time.time() - t0:.0f}s", {k: round(v, 3) for k, v in P.items()}, "A", R[-1]["last"][1], "share", R[-1]["last"][0], "donut lives", [x["life"] for x in d[:3]], "beat", [x["beat"] and x["beat"]["yes"] for x in d[:3]], "balls", [x["life"] for x in bl[:3]], [x["beat"] and x["beat"]["yes"] for x in bl[:3]], flush=True)
