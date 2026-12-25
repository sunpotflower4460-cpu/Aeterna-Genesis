"""follow.py : does the spacing of `who` depend on where in its beat `whom` is?  Interval of who starts at phase p of whom's beat; rule cos(2 pi (p - p0)), p0 fixed from box 225716. Chance = clocks with a random spacing 70-100 and random start put in place of whom."""
import json, sys
import numpy as np
from step import H, E, rises
from calibrate import pieces, wob
def dev(s): d = np.diff(s); k = np.arange(len(d)); return d - np.polyval(np.polyfit(k, d, 1), k)
def ph(s, g):
    a = s[:-1]; g = np.r_[g[0] - (g[1] - g[0]) * np.arange(3, 0, -1), g, g[-1] + (g[-1] - g[-2]) * np.arange(1, 4)]; i = np.searchsorted(g, a, side="right") - 1; return (a - g[i]) / (g[i + 1] - g[i])
def corr(S, g, p0): x = np.concatenate([np.cos(2 * np.pi * (ph(s, g) - p0)) for s in S]); y = np.concatenate([dev(s) for s in S]); return float(np.corrcoef(x, y)[0, 1]) if x.std() > 1e-9 else 0.
def best(S, g): q = np.concatenate([ph(s, g) for s in S]); y = np.concatenate([dev(s) for s in S]); M = np.c_[np.cos(2 * np.pi * q), np.sin(2 * np.pi * q), np.ones(len(q))]; c = np.linalg.lstsq(M, y, rcond=None)[0]; return round(float(np.arctan2(c[1], c[0]) / 2 / np.pi % 1), 3), round(float(np.hypot(*c[:2])), 2)
def test(S, g, p0, n=4000, seed=0):
    r = np.random.default_rng(seed); o = corr(S, g, p0); c = [corr(S, g[0] - r.uniform(0, 1) * T + T * np.arange(40), p0) for T in r.uniform(70, 100, n)]; return dict(corr=round(o, 3), p=round((sum(x >= o for x in c) + 1) / (n + 1), 4), best_phase_and_size=best(S, g))
def sets(f):
    """kinds by the rule of the plan (kept to 1600). Rings and the very big ball may change size; small balls as in ways.box (range < 30 %). Corrected before any line was read: pieces() silently dropped rings / big balls whose size changed by 30 % or more"""
    T = [x for x in json.loads(f.read_text())["tracks"] if x["end"] == "kept"]; z = lambda x: np.mean(x["soap"]); R = [x for x in T if x["kind"] == "ring"]; m = np.mean([z(x) for x in R]) if R else np.nan; c = lambda x: rises(x["X"], 400); B = [x for x in T if x["kind"] == "ball" and z(x) > 1.5 * m]
    return dict(small=[c(x) for x in T if x["kind"] == "ball" and z(x) < m / 2 and np.ptp(x["soap"]) < .3 * z(x)], ring=[c(x) for x in R], big=c(max(B, key=z)) if B else None)
def mean_clock(R): n = min(len(s) for s in R); return np.mean([s[:n] for s in R], 0)
if __name__ == "__main__":
    q = sets(H / "evidence" / "plain-225716.json"); p0 = best(q["small"], q["big"])[0]; e0 = best([q["big"]], mean_clock(q["ring"]))[0]; print("from 225716: small after big p0 =", p0, "| big after rings e0 =", e0)
    for f in [H / "evidence" / "plain-225716.json", H / "evidence" / "nopush-225716.json"] + [E / "evidence" / f"none-{s}.json" for s in (225712, 225714)]: q = sets(f); print(f.stem, "small after big", test(q["small"], q["big"], p0), "| big after rings", test([q["big"]], mean_clock(q["ring"]), e0), "| wobble small %.2f big %.2f" % (np.median([wob(s) for s in q["small"]]), wob(q["big"])))
