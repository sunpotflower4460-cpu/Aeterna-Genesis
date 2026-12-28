"""test.py DIR : the lines of PLAN.json; one box, one vote (boxes with >= 10 starts)"""
import json, sys, numpy as np
from front import load, H
from whole import one as whole
from pathlib import Path
S, C = load(sys.argv[1]); K = {k: [] for k in ("A1", "A2", "A3", "A4")}; fin = lambda v: v[np.isfinite(v)]; md = lambda v: float(np.median(fin(v)))
for z in np.unique(C[:, 0]):
    s, c = S[S[:, 0] == z], C[C[:, 0] == z]; a, b = s[s[:, 4] <= 20], c[c[:, 4] <= 20]; r = dict(starts=len(s), rings=int(s[:, 2].sum()), stay=len(c))
    if len(s) >= 10 and len(c) >= 20:
        r |= dict(relay_start=(s[:, 3] <= 20).mean(), relay_stay=(c[:, 3] <= 20).mean(), away_start=(fin(s[:, 9]) >= 4).mean(), away_stay=(fin(c[:, 9]) >= 4).mean()); K["A1"].append(r["relay_start"] >= .6 and r["relay_stay"] <= .3); K["A2"].append(r["away_start"] >= 1.5 * r["away_stay"])
        if len(a) >= 5 and len(b) >= 5: r |= dict(sender_beat_start=md(a[:, 5]), sender_beat_stay=md(b[:, 5]), bend_start=md(a[:, 10]), bend_stay=md(b[:, 10])); K["A3"].append(r["sender_beat_start"] < r["sender_beat_stay"]); K["A4"].append(r["bend_start"] > r["bend_stay"])
    print(int(z), {k: round(float(v), 4) if isinstance(v, float) else v for k, v in r.items()})
N = {}
for k, v in K.items(): N[k] = "not decided" if len(v) < 5 else "yes" if np.mean(v) >= .75 else "no" if np.mean(v) <= .4 else "not decided"; print(k, int(sum(v)), "of", len(v), "boxes ->", N[k])
W = [x for f in sorted(Path(sys.argv[1]).glob("*.npz")) for x in whole(f)]; t = sum(x["followed"] for x in W); g = sum(x["sends_all_40"] for x in W); N["A5"] = "not decided" if len(W) < 20 or t < 1500 else "does not come back by itself" if g <= 1 else "comes back" if g >= .3 * len(W) else "not decided"
print("A5 silent all over", len(W), "rings", sum(x["ring"] for x in W), "followed", t, "came back all over", g, "half", sum(x["most"] >= .5 for x in W), "some point", sum(x["first_send"] is not None for x in W), "->", N["A5"]); (H / "analysis" / "test.json").write_text(json.dumps(N))
