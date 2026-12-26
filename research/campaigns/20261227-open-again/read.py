"""read.py [DIR] : the lines of PLAN.json -> result.json. A shut = the hole closes; open = it opens again within one beat; shut = stays shut >= one beat; unknown = the record of the ring ends before that"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; BEAT = dict(h3=200, h35=200, n4=200, f4=48, e3=120); W = (780, 900)
def shuts(r, beat):
    o = []; T0 = r["params"]["T0"]
    for q, x in enumerate(r["follow"]):
        h = x["hole"]; i = 0
        while i < len(h):
            if h[i]: i += 1; continue
            j = i
            while j < len(h) and h[j] == 0: j += 1
            n = 4 * (j - i); o.append(dict(box=r["case"], ring=q, t=T0 + 4 * i, n=n, size=x["soap"][i], out="shut" if n >= beat else "open" if j < len(h) else None)); i = j
    return o
def auc(a, b): return float(np.mean([(x > y) + .5 * (x == y) for x in a for y in b])) if a and b else None
def cut(S):
    """the size that parts open from shut with the fewest errors (middle of the best stretch)"""
    if len({s["out"] for s in S}) < 2: return None
    c = np.arange(500, 1301, 5); e = np.array([sum((s["size"] >= k) != (s["out"] == "open") for s in S) for k in c]); return float(c[e == e.min()].mean()), int(e.min()), len(S)
if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "evidence"; G = {g: [] for g in BEAT}; nr = {}
    for f in sorted((H / d).glob("*.json")):
        r = json.loads(f.read_text()); g = f.stem.rsplit("-", 1)[0]; s = shuts(r, BEAT[g]); G[g] += s; nr[f.stem] = (r["ok"], len(r["follow"]), len(s))
    K = {g: [s for s in v if s["out"]] for g, v in G.items()}; w = lambda S: [s for s in S if W[0] <= s["size"] < W[1]]; sh = lambda S: (sum(s["out"] == "open" for s in S), len(S), len({s["box"] for s in S})); L = {}
    A, B = K["h3"] + K["e3"], K["n4"] + K["f4"]; o, z = ([s["size"] for s in A if s["out"] == q] for q in ("open", "shut")); L["O1"] = [None if min(len(o), len(z)) < 5 else bool(auc(o, z) >= .8), auc(o, z), len(o), len(z)]
    a, b = sh(w(A)), sh(w(B)); L["O2"] = [None if min(a[1], b[1]) < 8 or min(a[2], b[2]) < 3 else bool(a[0] >= .6 * a[1] and b[0] <= .3 * b[1]), "ti .3", a, "ti .4", b]
    p, q = sh(w(K["n4"])), sh(w(K["f4"])); L["O3"] = [None if min(p[1], q[1]) < 4 else bool(p[0] <= .3 * p[1] and q[0] <= .3 * q[1]), "hungry", p, "fast", q]
    c = [cut(A), cut(K["h35"]), cut(B)]; L["O4"] = [None if None in c else bool(c[0][0] < c[1][0] < c[2][0]), c]
    y = [L[k][0] for k in ("O1", "O2", "O3")]; L["answer"] = "size at the shut against a limit set by ti" if all(y) else "cannot be decided" if None in y else "not so"
    e = [0, 700, 740, 780, 820, 860, 900, 950, 2000]; L["told: open/known by size " + str(e[1:])] = {g: [f'{sum(s["out"] == "open" for s in v if i <= s["size"] < j)}/{sum(i <= s["size"] < j for s in v)}' for i, j in zip(e, e[1:])] + [f"unknown {len(G[g]) - len(v)}"] for g, v in K.items()}
    first = {}; [first.setdefault((s["box"], s["ring"]), s) for g in K for s in sorted(G[g], key=lambda s: s["t"])]; L["told: only the first shut of a ring, in the window"] = {t: sh(w([s for k, s in first.items() if s["out"] and k[0].split("-")[0] in gs])) for t, gs in ((".3", ("h3", "e3")), (".4", ("n4", "f4")))}
    L["boxes: ok, rings, shuts"] = nr
    for k, x in L.items(): print(k, json.dumps(x)[:1500])
    if d == "evidence": (H / "result.json").write_text(json.dumps(L, indent=1))
