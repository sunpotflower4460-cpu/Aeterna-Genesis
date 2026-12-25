"""step.py : do rings of one box beat at the same time because they were born alike (1) or because they adjust to each other (2)?  Reads existing records only. `python3 step.py test` = invented clocks with a known answer; `python3 step.py` = the records -> result.json"""
import json, sys
import numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.stats import spearmanr
H = Path(__file__).resolve().parent; E = H.parent / "20261225-flow-food"
def rises(y, t0, ev=4., skip=1):
    """times when y climbs through the middle between the valley before and the top after it (steep there, so well timed)"""
    y = np.asarray(y, float); s = CubicSpline(np.arange(len(y)) * ev * skip, y); x = np.arange(0, (len(y) - 1) * ev * skip, .02); z = s(x); mid = (np.quantile(z, .02) + np.quantile(z, .98)) / 2; i = np.where((z[:-1] < mid) & (z[1:] >= mid))[0]; i = i[np.r_[True, np.diff(i) > 1500]]; return t0 + x[i]
def align(S):
    """same beat number = nearest to the first ring's beats"""
    n = max(len(s) for s in S); ref = max(S, key=len); M = np.full((len(S), n), np.nan)
    for a, s in enumerate(S):
        for t in s:
            k = int(np.argmin(abs(ref - t)))
            if abs(ref[k] - t) < 40: M[a, k] = t
    return M[:, ~np.isnan(M).any(0)]
rms = lambda M, box, same: np.sqrt(np.mean([(M[i] - M[j]) ** 2 for i in range(len(M)) for j in range(i) if (box[i] == box[j]) == same], 0))
def lines(M, group, box, pos, rng, n=4000):
    """M rings x beats; pairs only inside a group (flow with flow). Labels of boxes shuffled inside the group."""
    G = [np.where(group == g)[0] for g in np.unique(group)]
    def stat(b):
        P = [(i, j) for g in G for a, i in enumerate(g) for j in g[:a]]; d2 = np.array([(M[i] - M[j]) ** 2 for i, j in P]); s = np.array([b[i] == b[j] for i, j in P]); q = lambda k, s: np.sqrt(d2[s][:, k].mean()); return q(-1, s), q(-1, ~s), q(-1, s) / q(0, s), q(-1, ~s) / q(0, ~s), q(0, s), q(0, ~s)
    o = stat(box); null = []
    for _ in range(n):
        b = box.copy()
        for g in G: b[g] = rng.permutation(b[g])
        null.append(stat(b))
    N = np.array(null); near, dist, B = [], [], []
    for i in range(len(M)):
        for j in range(i):
            if box[i] == box[j] and group[i] == group[j] and pos[i] is not None and pos[j] is not None: w = (np.array(pos[i]) - pos[j] + 24) % 48 - 24; dist.append(.6 * np.sqrt((w ** 2).sum())); near.append(abs(M[i, -1] - M[j, -1])); B.append((group[i], box[i]))
    near, dist = np.array(near), np.array(dist); rho = spearmanr(dist, near)[0]; U = sorted(set(B)); I = [np.array([q for q, z in enumerate(B) if z == u]) for u in U]; c = 0
    for _ in range(n): z = near.copy(); [z.__setitem__(q, rng.permutation(z[q])) for q in I]; c += spearmanr(dist, z)[0] >= rho
    boxes = [u for u in {(g, b) for g, b in zip(group, box)} if ((group == u[0]) & (box == u[1])).sum() > 1]; R = []
    D2 = {u: np.array([(M[i] - M[j]) ** 2 for i in range(len(M)) for j in range(i) if (group[i], box[i]) == u and (group[j], box[j]) == u]) for u in boxes}
    for _ in range(n): z = np.concatenate([D2[boxes[q]] for q in rng.integers(0, len(boxes), len(boxes))]).mean(0); R.append(np.sqrt(z[-1] / z[0]))
    return dict(gap_first=[o[4], o[5]], gap_last=[o[0], o[1]], growth=[o[2], o[3]], growth_same_95=np.quantile(R, [.025, .975]).tolist(), L1_p=float((np.sum(N[:, 0] <= o[0]) + 1) / (n + 1)), L2_p=float((np.sum(N[:, 2] / N[:, 3] <= o[2] / o[3]) + 1) / (n + 1)), L3_rho=float(rho), L3_p=(c + 1) / (n + 1), pairs_near=len(near), range_dist=[float(dist.min()), float(dist.max())])
def drift(S, err):
    """long run: pairs whose spacing differs clearly early; does the difference stop?"""
    M = align(S); m = M.shape[1]; k = np.arange(5); out = []
    for i in range(len(M)):
        for j in range(i): d = M[i] - M[j]; a, b = np.polyfit(k, d[:5], 1)[0], np.polyfit(k, d[-5:], 1)[0]; e = err * np.sqrt(2) / np.sqrt(((k - 2) ** 2).sum()); out.append(dict(pair=[j, i], early=a, late=b, clear=bool(abs(a) >= 3 * e), stops=bool(abs(b) < abs(a) / 2), goes_on=bool(a * b > 0 and abs(b) >= abs(a) / 2), gap=[d[0], d[m // 2], d[-1]]))
    return out, float(e)
def verdict(r, D):
    c = [x for x in D if x["clear"]]; L1, L2, L3 = r["L1_p"] < .05, r["L2_p"] < .05, r["L3_p"] < .05; L4 = bool(c) and sum(x["stops"] for x in c) >= len(c) / 2; go = bool(c) and sum(x["goes_on"] for x in c) > len(c) / 2; return dict(L1=L1, L2=L2, L3=L3, L4_stops=L4, L4_goes_on=go, clear_pairs=len(c), answer="2" if L1 and L2 and (L3 or L4) else "1" if (not L1 and not L3 and r["growth_same_95"][0] > 1 and go) else "cannot be decided")
def invented(K, rng, sizes=(6, 2, 6, 3, 3, 1, 1, 5, 3, 4), sT=.9, s0=1.5, sbox=1.5, err=.3, beats=8, reach=None):
    M, g, b, P = [], [], [], []
    def run(n, m): 
        T = 86.7 + sT * rng.normal(size=n); t = rng.normal(size=n) * s0 + sbox * rng.normal(); X = [t]; p = rng.uniform(0, 48, (n, 3)); w = (p[:, None] - p[None] + 24) % 48 - 24; w = np.exp(-.6 * np.sqrt((w ** 2).sum(-1)) / reach) if reach else np.ones((n, n)); np.fill_diagonal(w, 0); w = w / max(n - 1, 1)
        if reach: w = w / max(w.sum(1).mean(), 1e-9)
        for _ in range(m - 1): d = t[:, None] - t[None]; t = t + T - K * (w * d).sum(1); X.append(t)
        return np.array(X).T, p
    for q, n in enumerate(sizes): x, p = run(n, beats); M.append(x); g += [q // 5] * n; b += [q % 5] * n; P += list(p)
    M = np.concatenate(M); M = M + err * rng.normal(size=M.shape); L, _ = run(5, 14); L = L + err * rng.normal(size=L.shape); return M, np.array(g), np.array(b), P, list(L)
if __name__ == "__main__" and sys.argv[1:] == ["test"]:
    rng = np.random.default_rng(5); t = np.arange(0, 700, 4.); y = 1 + .9 * np.maximum(np.sin(2 * np.pi * (t - 3.3) / 86.7), -.3) ** 1; print("rises of a known curve, error", np.round(rises(y, 0) - (np.arange(20) * 86.7)[:0].sum(), 2)[:4])
    for K, reach in ((0, None), (.02, None), (.05, None), (.1, None), (.2, None), (.5, None), (.2, 6.), (.5, 6.)):
        c = {}
        for _ in range(100): M, g, b, P, L = invented(K, rng, reach=reach); v = verdict(lines(M, g, b, P, rng, 200), drift(L, .3)[0])["answer"]; c[v] = c.get(v, 0) + 1
        print("pull per beat", K, "reach", reach, "answers of 100:", c, flush=True)
def rec(k, d="evidence"): return json.loads((E / d / f"{k}.json").read_text())
def ringbeats(r, skip=1, off=0):
    """beats of every ring of t=100 kept to the end: W made per soap (follows X, recorded every 4 since t=100); the first beat (birth) is left out"""
    L = [np.array(x["log"]) for x in r["rings"] if x["fate"] == "kept"]; return [rises((l[:, 10] / l[:, 0])[off::skip], 100 + 4 * off, skip=skip)[1:] for l in L], [x["at"] for x in r["rings"] if x["fate"] == "kept"], [l[75:, 0].mean() for l in L]
if __name__ == "__main__" and len(sys.argv) == 1:
    S, g, b, P, Z, er = [], [], [], [], [], []
    for a, f in enumerate(("flow", "none")):
        for s in range(225711, 225716):
            r = rec(f"{f}-{s}"); q, p, z = ringbeats(r); S += q; P += p; Z += z; g += [a] * len(q); b += [s] * len(q); h0, h1 = ringbeats(r, 2, 0)[0], ringbeats(r, 2, 1)[0]
            for u, v in zip(h0, h1): n = min(len(u), len(v)); w = u[:n] - v[:n]; er += list(w[abs(w) < 20])
    M, g, b = align(S), np.array(g), np.array(b); err = float(np.std(er) / np.sqrt(2)); rng = np.random.default_rng(1); r = lines(M, g, b, P, rng); q, p, z = ringbeats(rec("long-flow-225701")); D, e = drift(q, err); o = dict(beats=M.shape[1], rings=len(M), first_beat=[float(M[:, 0].min()), float(M[:, 0].max())], timing_error=err, error_of_slope=e, lines=r, long=D, verdict=verdict(r, D))
    for a, f in enumerate(("flow", "none")):
        m = g == a; o[f] = {k: v for k, v in lines(M[m], g[m], b[m], [x for x, y in zip(P, m) if y], rng, 1000).items()}
    o["gap_by_beat"] = dict(same=np.sqrt(np.mean([(M[i] - M[j]) ** 2 for i in range(len(M)) for j in range(i) if g[i] == g[j] and b[i] == b[j]], 0)).tolist(), other=np.sqrt(np.mean([(M[i] - M[j]) ** 2 for i in range(len(M)) for j in range(i) if g[i] == g[j] and b[i] != b[j]], 0)).tolist())
    # described only, no line
    per = np.array([np.polyfit(np.arange(M.shape[1]), m, 1)[0] for m in M]); o["spacing_of_each"] = per.round(2).tolist(); o["size_of_each"] = np.round(Z, 0).tolist(); o["box_of_each"] = [f"{['flow','none'][x]}-{y}" for x, y in zip(g, b)]; o["spacing_vs_size"] = [float(v) for v in spearmanr(per, Z)]
    T = rec("long-flow-225701")["tracks"]; K = [(x["kind"], rises(x["X"], 400), float(np.mean(x["soap"]))) for x in T if x["end"] == "kept"]; o["long_all"] = [dict(kind=k, size=z, rises=t.round(2).tolist()) for k, t, z in K]; o["long_rings_since_100"] = [x.round(2).tolist() for x in q]
    (H / "result.json").write_text(json.dumps(o, indent=1, default=lambda v: v.item())); print(json.dumps({k: v for k, v in o.items() if k not in ("long_all", "long_rings_since_100")}, default=lambda v: v.item()).replace('}, ', '},\n '))
