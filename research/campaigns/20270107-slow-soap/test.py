"""test.py [DIR] : the registered lines Q0-Q3"""
import sys, numpy as np
from look import H, box, say
K = 7.298; fl = lambda R: float(np.mean([b["spacing"] + K * 1000 / b["size"] for b in R])); mid = lambda r: [b for b in r["R"] if 850 <= b["size"] <= 1350]
def load(d, names):
    Q = {}
    for f in sorted((H / d).glob("*.json")):
        k, s = f.stem.split("-")[0], int(f.stem.split("-")[-1])
        if k in names: Q.setdefault(s, {})[names[k]] = box(f)
    return Q
R = lambda w: w["push"]["spacing"] - w["nopush"]["spacing"] + K * (1000 / w["push"]["size"] - 1000 / w["nopush"]["size"])
def side(a, b): r = np.median(a) / np.median(b); return r, "NOT THE BREATH" if (np.array(a) >= .6).sum() >= len(a) - 1 and r >= .75 else "THE BREATH" if r <= .5 else "between / not decided"
if __name__ == "__main__":
    S, F = load(sys.argv[1] if len(sys.argv) > 1 else "evidence", dict(push="push", nopush="nopush")), load("../20270106-no-beat/evidence", dict(push19="push", nopush="nopush")); ok = []
    for s, w in S.items():
        for k in ("nopush", "push"): say(F[s][k]); say(w[k]) if k in w else None
        good = len(w) == 2 and all(q["n"] for q in w.values()) and w["push"]["breath"] <= .4 * F[s]["push"]["breath"]; print("   Q0", s, "counts" if good else "LEFT OUT", "breath kept %.2f" % (w["push"]["breath"] / F[s]["push"]["breath"])); ok += [s] * good
    a, b = [R(S[s]) for s in ok], [R(F[s]) for s in ok]; r, t = side(a, b) if ok else (np.nan, ""); print("Q0 counted", len(ok)); print("Q1", t if len(ok) >= 7 else "not decided (too few)", "ratio %.2f" % r, "| slow", np.round(a, 2), "| M 1", np.round(b, 2))
    e = [s for s in ok if all(mid(q[s][k]) for q in (S, F) for k in ("push", "nopush"))]; e2 = [s for s in ok if all(mid(S[s][k]) for k in ("push", "nopush"))]
    if e: a, b = ([fl(mid(q[s]["push"])) - fl(mid(q[s]["nopush"])) for s in e] for q in (S, F)); r, t = side(a, b); print("Q2", t if len(e) >= 5 else "too few", "whites", e, "ratio %.2f" % r, np.round(a, 2), np.round(b, 2), "| slow boxes alone", [round(fl(mid(S[s]["push"])) - fl(mid(S[s]["nopush"])), 2) for s in e2])
    d = [fl(S[s]["nopush"]["R"]) - fl(F[s]["nopush"]["R"]) for s in S if S[s].get("nopush", dict(n=0))["n"]]; print("Q3", "holds" if abs(np.median(d)) <= .3 else "does not hold", np.round(d, 2))
