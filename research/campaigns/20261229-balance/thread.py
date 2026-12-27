"""thread.py DIR ... : does a round ring hold longer with a line through its hole? For each ring with a clear thread (reading not 0 in >= 5 frames, and in more than half of its readings): the time it goes on staying one ring within a factor 1.25 of its length, from the first threaded frame, against every ring WITHOUT thread of the same white at a round moment with a length within 15 %. Score = share of those it outlasts (ties half); chance = .5"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent
def stay(L, i): j = i; return next((j - i for j in range(i, len(L)) if not 1 / 1.25 <= L[j] / L[i] <= 1.25), len(L) - i)
G = {}
for d in sys.argv[1:]:
    for f in sorted((H / d).glob("*.json")): G.setdefault(f.stem.rsplit("-", 1)[0], []).append(json.loads(f.read_text()))
S = []
for g, O in G.items():
    P, T = [], []
    for o in O:
        for r in o["rings"]:
            q = [(i, v) for i, v in enumerate(r["thread"]) if v is not None]; n = [i for i, v in q if v != 0]
            if len(n) >= 5 and len(n) > len(q) / 2: T.append((o["case"], r, n[0]))
            elif not n and q: i = q[0][0]; P += [(r["L"][k], stay(r["L"], k)) for k in range(i, len(r["L"]), 10) if r["round"][k] >= .7]
    for k, r, i in T:
        c = [s for l, s in P if abs(l / r["L"][i] - 1) <= .15]; s = stay(r["L"], i)
        if len(c) >= 10: S.append((k, s)); m = np.mean([(s > x) + .5 * (s == x) for x in c]); S[-1] = (k, round(r["L"][i]), s, float(np.median(c)), round(float(m), 2), len(r["L"]) - i, r["end"])
print("threaded rings (box, length, stays, median of like ones without thread, score, lives on, end):"); [print("  ", s) for s in S]
if S:
    b = {}; [b.setdefault(s[0], []).append(s[4]) for s in S]; g = np.random.default_rng(0); v = list(b.values()); d = [np.mean(np.concatenate([v[i] for i in g.integers(len(v), size=len(v))])) for _ in range(1000)]; m = np.mean([s[4] for s in S]); print("rings", len(S), "boxes", len(v), "mean score %.2f (5-95 %%: %.2f .. %.2f)" % (m, *np.percentile(d, (5, 95))), "->", "not decided" if len(S) < 6 else "a thread helps" if m >= .7 and np.percentile(d, 5) > .5 else "no help seen" if m < .6 else "not decided")
