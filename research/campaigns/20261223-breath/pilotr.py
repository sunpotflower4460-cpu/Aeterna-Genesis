"""pilotr.py OUT.json seed T key=value... : one 3D white with the beating chemistry; every closed piece is followed by itself: size, plain donut, togetherness of its turns"""
import sys, json, time, numpy as np, pilot3, rhythm, breath
tori, donut = pilot3.tori, pilot3.donut; BASE = dict(a=1, B=2.5, tau=.2, b=.15, chi=-.3, D=.05, Dy=.05, mean=-.92)
def follow(O, par, ev, t0=60):
    live, out = [], []
    for i in range(t0 // ev, len(O)):
        U, X, Y = O[i]; w = np.maximum(U / 100. - .5, 0); new = []
        for q in tori.shape.report(U > 100, 20):
            m = q["mask"]; k = int(q["handles"])
            if k > 1 or tori.wraps(m): continue
            old = [L for L in live if L["kind"] == k and (L["m"] & m).sum() > .4 * min(L["m"].sum(), m.sum()) and not any(L is x for x in new)]; L = old[0] if len(old) == 1 else dict(kind=k, t0=i * ev, y=[], K=[], phase=[], strength=[], plain=0); K, ph, st = rhythm.together(X, Y, m, par)
            L["m"] = m; L["y"].append(round(float(w[m].sum()), 2)); L["K"].append(round(K, 3)); L["phase"].append(round(ph, 3)); L["strength"].append(round(st, 3)); L["plain"] += int(k == 1 and donut.ends(m) == 1); new.append(L)
            if len(old) != 1: out.append(L)
        live = new
    for L in out:
        L["mask"] = L.pop("m"); L["life"] = (len(L["y"]) - 1) * ev; z = len(L["y"]) // 2; L["beat"] = breath.lasting(L["y"]) if len(L["y"]) >= 40 else None; L["K_late"] = round(float(np.mean(L["K"][z:])), 3)
        ph = np.unwrap(L["phase"][z:]); L["period"] = round(float(2 * np.pi * (len(ph) - 1) * ev / max(abs(ph[-1] - ph[0]), 1e-9)), 1) if len(ph) > 5 else None
    return sorted(out, key=lambda L: -L["life"])
def beat(O, L, ev):
    """last half of a piece's life. For every place: size and phase of its beat at the piece's own beat. C = |sum| / sum of sizes: 1 = all places beat together, 0 = they cancel. swing = beat of the amount of soap, share of its mean."""
    i1 = (L["t0"] + L["life"]) // ev; i0 = i1 - (len(L["y"]) // 2); U = np.array([o[0] for o in O[i0:i1 + 1]]); m = L["mask"] & ((U > 100).mean(0) > .9)
    if m.sum() < 30: return None
    X = np.array([o[1][m] for o in O[i0:i1 + 1]], float); y = np.array(L["y"][-len(X):]); t = np.arange(len(X)); det = lambda v: v - np.polynomial.polynomial.polyval(t, np.polynomial.polynomial.polyfit(t, v, 1)).T.reshape(v.shape); X0 = X.mean(); X = det(X); h = np.hanning(len(t)); N = 16 * len(t); P = (abs(np.fft.rfft(X * h[:, None], N, axis=0)) ** 2).sum(1); P[:48] = 0; j = int(P.argmax()); e = np.exp(-2j * np.pi * j * t / N) * h * 2 / h.sum(); c = e @ X; z = np.zeros(m.shape, complex); z[m] = c
    tw = pilot3.push.ring.twist(m, z) if L["kind"] == 1 else (None, None); return dict(cells=int(m.sum()), period=round(N * ev / j, 2), C=round(float(abs(c.sum()) / abs(c).sum()), 3), places=round(float(abs(c).mean() / X0), 3), swing=round(float(abs(e @ det(y)) / y.mean()), 5), turns=tw[0], agree=tw[1])


if __name__ == "__main__":
    out, seed, T, *kv = sys.argv[1:]; P = {**BASE, **{k: float(v) for k, v in (x.split("=") for x in kv)}}; t = time.time()
    with np.errstate(all="ignore"): O = rhythm.grow(P, int(seed), float(T), n=int(P.get("n", 32))); R = [x for x in follow(O, P, 4) if x["life"] >= 60]
    for x in R: x["turning"] = beat(O, x, 4) if len(x["y"]) >= 40 else None; x.pop("mask")
    json.dump(dict(P=P, seed=int(seed), T=float(T), tracks=R), open(out, "w")); print(out.split("/")[-1], f"{time.time() - t:.0f}s soap", round(float((O[-1][0] > 100).mean()), 3), "X", O[-1][1].min(), O[-1][1].max())
    for x in [x for x in R if x["kind"]] + [x for x in R if not x["kind"]][:3]: print("  ", "donut" if x["plain"] > .5 * len(x["y"]) else "one-hole" if x["kind"] else "ball", x["t0"], x["life"], x["turning"], x["beat"] and x["beat"]["yes"])
