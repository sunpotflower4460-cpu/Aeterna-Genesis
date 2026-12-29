"""shared.py : after the registered reading (not registered).  Is the beat a ring's own or the whole box's?  Rings AND balls; sizes differ more between them.  And at b = -.002, where the beat can hardly move the soap: does the beat follow the size?"""
import json, numpy as np
from own import H, box
A = []; P = {}
for f in sorted((H / "evidence").glob("*.json")):
    p, B = box(f); r = json.loads(f.read_text()); z, s = np.array([b["size"] for b in B]), np.array([b["spacing"] for b in B]); ball = np.array([b["kind"] != "ring" for b in B])
    a, c = z - z.mean(), s - s.mean(); A.append((a, c)); X = np.array(r["Xmean"]); n = len(X)
    print(f.stem, "rings %d balls %d" % ((~ball).sum(), ball.sum()), "sizes %d-%d" % (z.min(), z.max()), "spacing rings %.2f balls %s spread %.2f" % (s[~ball].mean(), "%.2f" % s[ball].mean() if ball.any() else "-", s.std()), "slope inside per 100 cells %+.2f" % (100 * (a @ c) / (a @ a)), "log rings", len(r["rings"]), "| soap all %d mean size %d" % (z.sum(), z.mean()))
    P[f.stem] = (p["b"], p["seed"], s.mean(), z.sum(), z.mean(), z[~ball].mean(), len(z), s[~ball].mean(), np.mean(z ** 2) / z.mean())
a, c = (np.concatenate(v) for v in zip(*A)); print("inside boxes, all bodies %d: slope per 100 cells %+.3f corr %.2f; size scatter %.0f" % (len(a), 100 * (a @ c) / (a @ a), np.corrcoef(a, c)[0, 1], a.std()))
v = np.array(list(P.values()))
for i, k in ((3, "all soap in bodies"), (4, "mean body size"), (5, "mean ring size"), (6, "number of bodies")): print("16 boxes: ring spacing v", k, "corr %.2f" % np.corrcoef(v[:, i], v[:, 7])[0, 1])
print("follow in time: size over the beats and spacing over the beats, mean of the rings in a box")
for f in sorted((H / "evidence").glob("*.json")):
    p, B = box(f); R = [b for b in B if b["kind"] == "ring"]; n = min(len(b["d"]) for b in R); d, m = np.mean([b["d"][:n] for b in R], 0), np.mean([b["m"][:n] for b in R], 0)
    if p["b"] in (-.002, -.2): print(f.stem, "spacing", np.round(d, 1), "size", np.round(m).astype(int))
