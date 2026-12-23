"""waiting.py : ADDED while the runs of PLAN.json were going, at the user's request, before any result was read. For reference only: the registered test and thresholds (readout.py) are unchanged and decide alone.
Question: does the hole of the same ring stay open LONGER with a twist than without?
 - kind of a ring = turns at t=140, same rings, same box seeds, as in readout.py (rows are taken from there)
 - closed at t_end = closed then (seen every 20). Open at the end = not closed yet. Merged, or lost in another way = open until then, unknown after.
 - score: in each ring that got both kinds, every twisted copy against every untwisted one: +1 twisted surely stayed open longer, -1 surely shorter, 0 equal or cannot be known. Mean per ring, then mean over rings.
 - chance: kinds shuffled within a ring, 20000 times, both sides given.
 - told besides: mean open time from t=140 to the end of the run (Kaplan-Meier area) for each kind. This is not paired.
python waiting.py test : made-up data.   python waiting.py : reads evidence/ -> waiting.json"""
import json, sys
from pathlib import Path
import numpy as np


def versus(a, b):
    """a, b = (time, closed?)"""
    if b[1] and (a[0] > b[0] or (a[0] == b[0] and not a[1])): return 1
    if a[1] and (b[0] > a[0] or (a[0] == b[0] and not b[1])): return -1
    return 0


def groups(q):
    out = []
    for x in q:
        for g in out:
            if g[0]["seed"] == x["seed"] and np.linalg.norm((x["at"] - g[0]["at"] + 24) % 48 - 24) < 4: g.append(x); break
        else: out.append([x])
    return [g for g in out if 0 < sum(x["tw"] for x in g) < len(g)]


def paired(q, T, seed=0, N=20000):
    G = groups(q)
    if not G: return dict(rings_with_both=0)
    M = [(np.array([[versus(c(x, T), c(y, T)) for y in g] for x in g]), np.array([x["tw"] for x in g])) for g in G]; st = lambda ls: float(np.mean([m[np.ix_(l, ~l)].mean() for (m, _), l in zip(M, ls)])); d = st([t for _, t in M]); rng = np.random.default_rng(seed); null = np.array([st([rng.permutation(t) for _, t in M]) for _ in range(N)])
    return dict(rings_with_both=len(G), score=round(d, 4), p_longer=float((1 + (null >= d - 1e-12).sum()) / (N + 1)), p_shorter=float((1 + (null <= d + 1e-12).sum()) / (N + 1)))


def c(x, T): return (T, False) if x["end"] is None else (x["t_end"], x["end"] == "hole closed")


def mean_open(q, T):
    s, area, t0, d = 1., 0., 140, [c(x, T) for x in q]
    for t in sorted({a for a, k in d if k}): area += s * (t - t0); s *= 1 - sum(k and a == t for a, k in d) / sum(a >= t for a, _ in d); t0 = t
    return dict(rings=len(q), mean_open_time=round(area + s * (T - t0), 1), closing_times=sorted(a for a, k in d if k), still_open=sum(x["end"] is None for x in q), lost_from_sight=sorted(a for (a, k), x in zip(d, q) if not k and x["end"] is not None)) if q else None


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        assert [versus((600, False), (300, True)), versus((200, True), (300, True)), versus((200, False), (300, True)), versus((600, False), (600, False)), versus((300, False), (300, True)), versus((300, True), (300, True))] == [1, -1, 0, 0, 1, 0]
        g = np.random.default_rng(1)
        for gain in (0, 200):
            p = []
            for r in range(20):
                q = []
                for s in range(30):
                    base = g.uniform(160, 500)
                    for k in range(4): tw = bool(g.random() < .4); t = 20 * round((base + g.normal() * 60 + gain * tw) / 20); q.append(dict(seed=s, at=np.zeros(3), tw=tw, end=None if t >= 600 else "hole closed", t_end=None if t >= 600 else t))
                p.append(paired(q, 600, r, 400)["p_longer"] if r < 6 or gain == 0 else 0)
            print("made-up gain", gain, "p < .05 in", sum(x < .05 for x in p[:6 if gain else 20]), "of", 6 if gain else 20, "scores e.g.", paired(q, 600, 0, 400)["score"], mean_open([x for x in q if x["tw"]], 600)["mean_open_time"], mean_open([x for x in q if not x["tw"]], 600)["mean_open_time"])
    else:
        import readout
        o = {}
        for pre, T in (("push", 600), ("fine", 1000)): q = list(readout.rows(pre)); o[pre] = dict(same_ring=paired(q, T), twisted=mean_open([x for x in q if x["tw"]], T), untwisted=mean_open([x for x in q if not x["tw"]], T)); print(pre, json.dumps(o[pre]))
        json.dump(o, open(Path(__file__).resolve().parent / "waiting.json", "w"), indent=1)
