"""held.py DIR ... : rings that FIT in the box (largest side <= .75 of it), followed as one line from t = 100.
stretch = consecutive looks in which the ring fits; round = median roundness >= .6; quiet spell = at least half of its points silent for 20 units; sending bars scale with the law's own waves as in 20270103-laws/lives.py
held = one stretch, round, no silent spell in it, on average at least half of its points send, lasting >= 400 units.  kept = held and, at some look >= 400 units after its first, still >= .8 x its first length (so slow shrinkers do not count)"""
import sys, json, os, warnings, numpy as np; warnings.filterwarnings("ignore", "All-NaN")
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "20270103-laws"))
from lives import pieces, round_
from after import span
def one(f):
    z = np.load(f); V = z["rows"].astype(float); p = json.loads(str(z["params"])); n = p["n"]; q = V[(V[:, 1] >= 100) & (V[:, 10] >= 15), 7]; free = float(np.median(q)) if len(q) >= 50 else np.nan; live, out = [], []
    def st(t, x): return (t, x[0, 3], (x[:, 7] >= .64 * free).mean(), (x[:, 7] <= .26 * free).mean(), round_(x[:, 4:7], x[0, 3], n), span(x[:, 4:7], n) if x[0, 3] < 1000 else 9.)
    for t in np.unique(V[V[:, 1] >= 100, 1]):
        P = pieces(V[V[:, 1] == t]); own = {i: j for j, x in enumerate(P) for i in x[:, 0]}; new, taken = [], set()
        for c in live:
            j = [own[i] for i in c["ids"] if i in own]; k = max(set(j), key=j.count) if j else None
            if j and j.count(k) >= .6 * len(j) and k not in taken and P[k][0, 2] == 1 and .75 <= P[k][0, 3] / c["S"][-1][1] <= 1.33: taken.add(k); c["ids"] = P[k][:, 0]; c["S"].append(st(t, P[k])); new.append(c)
            else: out.append(c)
        live = new + [dict(ids=P[k][:, 0], S=[st(t, P[k])]) for k in range(len(P)) if k not in taken and P[k][0, 2] == 1]
    R = []
    for c in out + live:
        S = np.array(c["S"]); m = np.r_[False, S[:, 5] <= .75, False]; e = np.flatnonzero(np.diff(m.astype(int)))
        for a, b in zip(e[::2], e[1::2]):
            s = S[a:b]
            if len(s) >= 5 and np.nanmedian(s[:, 4]) >= .6: d = s[:, 3] >= .5; fell = (np.convolve(d, np.ones(4), "valid") == 4).any(); R.append(dict(box=Path(f).stem, t0=s[0, 0], life=s[-1, 0] - s[0, 0], L0=s[0, 1], L1=s[-1, 1], sends=s[:, 2].mean(), fell=bool(fell), grow=[s[i + 10, 1] > s[i, 1] for i in range(0, len(s) - 10, 10)], quiet=d.mean(), late=(s[80:, 1].max() / s[0, 1]) if len(s) > 80 else 0.))
    return (p["b"], p["c"]), Path(f).stem, R, dict(T=V[:, 1].max(), sends=(V[V[:, 1] >= 100, 7] >= .64 * free).mean(), silent=(V[V[:, 1] >= 100, 7] <= .26 * free).mean(), free=free, points=(V[:, 1] >= 100).sum() / max(len(np.unique(V[V[:, 1] >= 100, 1])), 1))
def held(r): return r["life"] >= 400 and not r["fell"] and r["sends"] >= .5
def load(ds, skip=("A-228900", "A-228901")):
    F = [f for d in ds for f in sorted(Path(d).glob("*.npz")) if f.stem not in skip]; K = {}
    with ProcessPoolExecutor(int(os.environ.get("PROCS", 4))) as ex:
        for k, b, R, B in ex.map(one, F): K.setdefault(k, []).append((b, R, B))
    return K
def kept(r): return held(r) and r["late"] >= .8
if __name__ == "__main__":
    np.seterr(all="ignore")
    for k, v in sorted(load(sys.argv[1:]).items()):
        R = [r for _, x, _ in v for r in x]; g = [y for r in R for y in r["grow"]]; o = [r for r in R if r["life"] >= 100]; H = [r for r in R if held(r)]
        print("b %.2f c %.2f boxes %d | points %.0f, send %.2f silent %.2f | fitting rings living >= 100: %d, fell silent %d; >= 200: %d, >= 400: %d; longest %.0f | stretches growing %d/%d = %.2f | HELD %d in %d boxes, KEPT %d in %d boxes" % (*k, len(v), np.mean([b["points"] for *_, b in v]), np.mean([b["sends"] for *_, b in v]), np.mean([b["silent"] for *_, b in v]), len(o), sum(r["fell"] for r in o), sum(r["life"] >= 200 for r in R), sum(r["life"] >= 400 for r in R), max([r["life"] for r in R], default=0), sum(g), len(g), np.mean(g) if g else np.nan, len(H), len({r["box"] for r in H}), sum(map(kept, H)), len({r["box"] for r in H if kept(r)})))
        for r in sorted((r for r in R if r["life"] >= 300), key=lambda r: -r["life"])[:6]: print("      %s t %.0f life %.0f length %.0f -> %.0f sends %.2f, silent looks %.2f%s" % (*[r[x] for x in ("box", "t0", "life", "L0", "L1", "sends", "quiet")], "  HELD KEPT" if kept(r) else "  HELD" if held(r) else ""))
