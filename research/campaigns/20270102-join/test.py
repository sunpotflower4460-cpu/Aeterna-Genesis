"""test.py DIR.. : the lines of PLAN.json"""
import json, sys, numpy as np, join
from pathlib import Path
from join import H, load
from whole import one as whole
join.Box.patch.__defaults__ = (100,)
def back(o, k=4): m = (o[:, 1] >= .25) & (o[:, 0] >= 3); return next((5 * (i + 1) for i in range(len(m) - k + 1) if m[i:i + k].all()), None)
def alone(d):      # rings silent all over for 40 units, followed while they stay the same ring (whole.py of 20270101-again): time, and how many had a quarter of their points sending again
    X = [x for f in sorted(Path(d).glob("*.npz")) for x in whole(f) if x["ring"]]; return sum(x["followed"] for x in X), sum(x["most"] >= .25 for x in X), len(X)
if __name__ == "__main__":
    A = [r for d in sys.argv[1:] for r in load(d)]; J = [r for r in A if r["end"] == "bigger" and len(r.get("o", ())) >= 1]; print("silent rings", len(A), {k: sum(r["end"] == k for r in A) for k in ("gone", "smaller", "bigger", "still there")}); D = []
    for r in J:
        o = r["o"]; a = np.flatnonzero(o[:, 1] > 0); i = a[0] if len(a) else None; e = back(o); near = o[0, 3]; D.append((r["box"], e is not None, e is not None and e <= 200, near <= 20, np.nan if i is None else o[max(i - 1, 0), 3], 5 * len(o) if e is None else e)); print(r["box"], "t", r["t"], "L", r["L"], "->", r["to"], "followed", 5 * len(o), "| a point sends at", None if i is None else 5 * (i + 1), "with a sender at %.0f" % D[-1][4], "| back at", e, "| most %.2f" % o[:, 1].max(), "| sender at joining %.0f" % near)
    D = np.array(D, float); n = len(D); N = {}; s = D[:, 1].mean(); N["J1"] = "not decided" if n < 12 else "often" if s >= .5 else "rarely" if s <= .2 else "sometimes"; print("J1 back within 500: %d of %d ->" % (D[:, 1].sum(), n), N["J1"], "| boxes", len(set(D[:, 0])))
    U = np.sum([alone(d) for d in sys.argv[1:]], 0); T = D[:, 5].sum(); ex = D[:, 1].sum() / T * U[0]; N["J2"] = "yes" if ex >= 3 and U[1] <= ex / 3 else "no" if ex >= 3 and U[1] >= .7 * ex else "not decided"; print("J2 joined: %d came back in %d units; not joined: %d of %d rings came back in %d units, at the same rate %.1f would have ->" % (D[:, 1].sum(), T, U[1], U[2], U[0], ex), N["J2"])
    p, q = D[D[:, 3] == 1, 2], D[D[:, 3] == 0, 2]; N["J3"] = "not decided" if min(len(p), len(q)) < 5 else "yes" if p.mean() - q.mean() >= .25 else "no"; print("J3 back within 200: sender near at joining %d of %d, not near %d of %d ->" % (p.sum(), len(p), q.sum(), len(q)), N["J3"])
    x = D[np.isfinite(D[:, 4]) | np.isinf(D[:, 4]), 4]; N["J4"] = "not decided" if len(x) < 8 else "yes" if (x <= 20).mean() >= .7 else "no" if (x <= 20).mean() <= .4 else "not decided"; print("J4 first sending point of the former ring had a sender within 20 cells outside it: %d of %d ->" % ((x <= 20).sum(), len(x)), N["J4"]); (H / "analysis" / "test.json").write_text(json.dumps(N))
