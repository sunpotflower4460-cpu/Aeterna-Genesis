"""explore.py : NOT registered. The beat of this white comes about every 120, outside the range (25-90, 16-80) in which C2 and swing of read.py look. Here: shrink = (max-min)/mean of soap in a stretch of 150; beats found as peaks of waste per soap; what the hole flow does in a shrink and between."""
import json
import numpy as np
from scipy.signal import find_peaks
from scipy.stats import spearmanr
from read import D, c, partial
sh = lambda v: float((v.max() - v.min()) / v.mean()); o = {}
def beats(L): w = L[:, c["waste"]] / L[:, 0]; return find_peaks(w, height=2.5 * np.median(w), distance=8)[0]
R = [(a, s, x, np.array(x["log"])) for a in D for s, r in D[a].items() for x in r]
for a in D:
    K = [(x, L) for q, _, x, L in R if q == a and x["fate"] == "kept"]; G = [np.diff(beats(L)) * 4 for _, L in K]; F = [x["t"] for q, _, x, _ in R if q == a and x["fate"] == "closed"]
    o[a] = dict(kept=len(K), gap=float(np.median(np.concatenate(G))) if K else None, shrink_first=[round(sh(L[:38, 0]), 2) for _, L in K], shrink_last=[round(sh(L[-38:, 0]), 2) for _, L in K], soap_ratio=[round(float(L[62:, 0].mean() / L[:31, 0].mean()), 2) for _, L in K], lost_times={f: sorted(x["t"] for q, _, x, _ in R if q == a and x["fate"] == f) for f in ("closed", "joined")})
    lag = [min(((x["t"] - 100) / 4 - b for b in beats(L)), key=abs, default=np.nan) * 4 for q, _, x, L in R if q == a and x["fate"] == "closed"]; o[a]["closed: time after the nearest beat"] = lag
A = [(a, s, x, L) for a, s, x, L in R if a in ("mid", "thin") and len(L) >= 38]; S = np.array([sh(L[:38, 0]) for *_, L in A]); hi = S > np.median(S); f = lambda k: np.array([L[:38, c[k]].sum() / L[:38, 0].sum() for *_, L in A])
o["L5 again with shrink"] = {k: [float(f(k)[~hi].mean()), float(f(k)[hi].mean())] for k in ("useA", "useB", "flowA", "backA", "spreadA")}; o["L5 again with shrink"]["shrink halves"] = [float(S[~hi].mean()), float(S[hi].mean())]
A = [(a, s, x, L) for a, s, x, L in R if a in ("mid", "thin") and x["fate"] == "kept"]; near = lambda L: np.isin(np.arange(len(L)), [i + d for i in beats(L) for d in (-1, 0, 1, 2, 3)])
o["hole flow"] = {a: dict(speed_in_beat=float(np.median([abs(L[near(L), c["through"]]).mean() for q, *_, L in A if q == a])), speed_between=float(np.median([abs(L[~near(L), c["through"]]).mean() for q, *_, L in A if q == a])), net_way_100_400=[round(float(4 * L[:, c["through"]].sum()), 2) for q, *_, L in A if q == a], way_back_and_forth=[round(float(4 * abs(L[:, c["through"]]).sum()), 2) for q, *_, L in A if q == a]) for a in ("mid", "thin")}
for k, v in o.items(): print(k, v)
