"""test.py DIR : the lines of PLAN.json, counted by box"""
import json, sys, numpy as np
from read import tracks, events, med, H, HI, LO
n, F, B = 128, 150, 11.
def box(f):
    V = np.load(f)["rows"].astype(float); T = [v for v in tracks(V) if len(v) >= 24]; O = {}
    for t in np.unique(V[:, 1]):
        a = V[V[:, 1] == t]; s = a[(a[:, 7] >= HI) & (a[:, 10] >= 15)]; O[t] = (float(np.median(s[:, 9])) if len(s) >= 5 else np.nan, a[a[:, 7] < HI, 4:7])
    near = lambda x, t: bool(len(O[t][1]) and (np.linalg.norm((O[t][1] - x + n / 2) % n - n / 2, axis=1) <= 14).any()); st, ct = [], []
    for v in T:
        w, m, be = med(v[:, 7]), med(v[:, 10], 5), med(v[:, 9], 5); fr = be - np.array([O[t][0] for t in v[:, 1]]); E = [(b, c) for k, _, b, c in events([v]) if k == "stop"]
        for b, c in E:
            if b >= 10 and v[b, 1] >= F: st.append((v[b, 1], m[b - 10], np.nanmean(fr[b - 10:b - 3]), np.nanmean(abs(fr[c:c + 8])), near(v[b - 1, 4:7], v[b - 1, 1]), v[b, 3], v[b, 2]))
        for i in range(10, len(v) - 20, 4):   # control: sends now and through the next 100 units
            if v[i, 1] >= F and w[i - 8:i + 21].min() >= HI: ct.append((v[i, 1], m[i - 10], np.nanmean(fr[i - 10:i - 3]), 0, near(v[i - 1, 4:7], v[i - 1, 1]), v[i, 3], v[i, 2]))
    return np.array(st).reshape(-1, 7), np.array(ct).reshape(-1, 7)
R = {}; K = {k: [] for k in ("K1", "K2a", "K2b", "K3", "K4")}
for f in sorted((H / sys.argv[1]).glob("*.npz")):
    with np.errstate(all="ignore"):
        s, c = box(f); r = dict(stops=len(s), on_rings=int(s[:, 6].sum()))
        if len(s) >= 5:
            lo, hi = s[:, 0].min() - 50, s[:, 0].max() + 50; c = c[(c[:, 0] >= lo) & (c[:, 0] <= hi)]; q = c[c[:, 1] < B]; ok = np.isfinite(s[:, 2])
            r |= dict(times=[int(lo + 50), int(hi - 50)], wall_near_stop=(s[:, 1] < B).mean(), wall_near_control=(c[:, 1] < B).mean() if len(c) else None, beat_stop=np.nanmedian(s[:, 2]), beat_near_control=np.nanmedian(q[:, 2]) if np.isfinite(q[:, 2]).sum() >= 5 else None, beat_after=np.nanmedian(s[:, 3]), silent_neighbour_stop=s[:, 4].mean(), silent_neighbour_near_control=q[:, 4].mean() if len(q) >= 5 else None, controls=len(c), near_controls=len(q))
            if len(c) >= 20: K["K1"].append(r["wall_near_stop"] >= .8 and r["wall_near_control"] <= .4)
            if ok.sum() >= 5: K["K2a"].append(r["beat_stop"] > 0); K["K3"].append(r["beat_after"] < np.nanmedian(abs(s[:, 2])))
            if ok.sum() >= 5 and r["beat_near_control"] is not None: K["K2b"].append(r["beat_stop"] > r["beat_near_control"])
            if r["silent_neighbour_near_control"] is not None: K["K4"].append(r["silent_neighbour_stop"] >= .5 and r["silent_neighbour_stop"] >= 2 * r["silent_neighbour_near_control"])
    R[f.stem] = {k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}; print(f.stem, R[f.stem])
N = {}
for k, v in K.items(): N[k] = "not decided" if len(v) < 5 else "yes" if np.mean(v) >= .75 else "no" if np.mean(v) <= .4 else "not decided"; print(k, int(sum(v)), "of", len(v), "boxes ->", N[k])
(H / "analysis" / f"test_{sys.argv[1]}.json").write_text(json.dumps(dict(boxes=R, lines=N), indent=1))
