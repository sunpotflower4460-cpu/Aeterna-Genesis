"""after.py : looked at AFTER step.py had answered (not registered): sizes against spacing, and balls (4-5 times smaller) against rings of the same box."""
import json
import numpy as np
from scipy.stats import spearmanr
from step import H, rec, rises
o = json.loads((H / "result.json").read_text()); P, Z, B = np.array(o["spacing_of_each"]), np.array(o["size_of_each"]), np.array(o["box_of_each"]); U = list(dict.fromkeys(B)); out = {}
mp, mz = np.array([P[B == u].mean() for u in U]), np.array([Z[B == u].mean() for u in U]); in_p, in_z = np.concatenate([P[B == u] - P[B == u].mean() for u in U]), np.concatenate([Z[B == u] - Z[B == u].mean() for u in U])
out["between boxes: spacing per 100 of size"] = float(100 * np.polyfit(mz, mp, 1)[0]); out["same, boxes of size 1000-1700"] = float(100 * np.polyfit(mz[(mz > 1000) & (mz < 1750)], mp[(mz > 1000) & (mz < 1750)], 1)[0]); out["inside boxes: spacing per 100 of size"] = float(100 * (in_p * in_z).sum() / (in_z ** 2).sum()); rng = np.random.default_rng(2); out["inside, 95 % (boxes drawn again)"] = np.quantile([100 * (lambda a, b: (a * b).sum() / (b ** 2).sum())(*[np.concatenate([w[B == u] - w[B == u].mean() for u in np.array(U)[d]]) for w in (P, Z)]) for d in rng.integers(0, len(U), (4000, len(U)))], [.025, .975]).round(3).tolist()
rows = []
for u in [str(u) for u in U] + ["fine-flow-225701", "long-flow-225701"]:
    T = [x for x in rec(u)["tracks"] if x["end"] == "kept"]; f = 1 if "fine" not in u else (48 / 72) ** 3; R = [rises(x["X"], 400) for x in T if x["kind"] == "ring"]; Q = [(rises(x["X"], 400), np.mean(x["soap"]) * f) for x in T if x["kind"] == "ball" and np.ptp(x["soap"]) < .3 * np.mean(x["soap"])]
    n = min(len(x) for x in R + [q for q, _ in Q]); r = np.mean([x[:n] for x in R], 0); g = np.array([q[:n] - r for q, _ in Q]); rows.append(dict(box=u, rings=len(R), balls=len(Q), ball_size=round(float(np.mean([z for _, z in Q]))), ring_spacing=np.diff(r).round(2).tolist(), ball_spacing=np.diff(np.mean([q[:n] for q, _ in Q], 0)).round(2).tolist(), balls_ahead_by=(-g.mean(0)).round(2).tolist(), spread_of_balls=g.std(0).round(2).tolist()))
out["balls against rings"] = rows; (H / "after.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k != "balls against rings": print(k, v)
for r in rows: print(r)
a, b = np.array([[r["ring_spacing"][-1], r["ball_spacing"][-1]] for r in rows[:10]]).T; print("across the ten: last ball spacing against last ring spacing", spearmanr(a, b))
