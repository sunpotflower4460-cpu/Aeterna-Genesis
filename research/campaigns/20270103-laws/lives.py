"""lives.py DIR [TMAX] : every closed ring followed as one line (the piece at the next look that holds most of its points, length within 0.75-1.33 x a look): how long it lived as a ring, and how much of it sent its own waves.
Sending is judged against the law's own waves: free = median 'out' of points whose nearest wall is >= 15 cells; a point sends if out >= .64 free, is silent if <= .26 free (for b .5, c -1.0: .30 and .12, the bars used before)"""
import sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
def pieces(a):
    d = {}
    for r in a: d.setdefault((r[2], round(r[3], 3)), []).append(r)
    return [np.array(v) for v in d.values()]
def one(f, tmax=1e9, frm=100):
    z = np.load(f); V = z["rows"].astype(float); V = V[V[:, 1] <= tmax]; p = json.loads(str(z["params"])); q = V[(V[:, 1] >= frm) & (V[:, 10] >= 15), 7]; free = float(np.median(q)) if len(q) >= 50 else np.nan; out, live = [], []
    for t in np.unique(V[:, 1]):
        P = pieces(V[V[:, 1] == t]); own = {i: j for j, x in enumerate(P) for i in x[:, 0]}; new, taken = [], set(); st = [(t, x[0, 2], x[0, 3], (x[:, 7] >= .64 * free).mean(), (x[:, 7] <= .26 * free).mean(), len(x)) for x in P]
        for c in live:
            j = [own[i] for i in c["ids"] if i in own]; k = max(set(j), key=j.count) if j else None
            if j and j.count(k) >= .6 * len(j) and k not in taken and st[k][1] == 1 and .75 <= st[k][2] / c["S"][-1][2] <= 1.33: taken.add(k); c["ids"] = P[k][:, 0]; c["S"].append(st[k]); new.append(c)
            else: c["end"] = "gone" if not j or (st[k][1] == 1 and st[k][2] < c["S"][-1][2]) else "joined or cut"; out.append(c)
        live = new + [dict(ids=P[k][:, 0], S=[st[k]], end="still there") for k in range(len(P)) if k not in taken and st[k][1] == 1]
    R = []
    for c in out + live:
        S = np.array(c["S"]); S = S[S[:, 0] >= frm]
        if len(S) < 2: continue
        R.append(dict(box=Path(f).stem, b=p["b"], c=p["c"], n=p["n"], t0=S[0, 0], life=S[-1, 0] - S[0, 0], L0=S[0, 2], L1=S[-1, 2], Lmax=S[:, 2].max(), sends=S[:, 3].mean(), silent=S[:, 4].mean(), end=c["end"], late=S[-1, 3]))
    u = V[V[:, 1] >= frm]; return R, dict(box=Path(f).stem, b=p["b"], c=p["c"], free=free, nfree=len(q), T=V[:, 1].max(), points=len(u) / max(len(np.unique(u[:, 1])), 1), lastpoints=int((V[:, 1] == V[:, 1].max()).sum()), sends=(u[:, 7] >= .64 * free).mean(), silent=(u[:, 7] <= .26 * free).mean(), seconds=int(z["seconds"]))
def load(d, tmax=1e9):
    F = sorted(Path(d).glob("*.npz"))
    with ProcessPoolExecutor(4) as ex: return list(ex.map(one, F, [tmax] * len(F)))
if __name__ == "__main__":
    X = load(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1e9); K = {}
    for R, B in X: K.setdefault((B["b"], B["c"]), []).append((R, B))
    for k, v in sorted(K.items()):
        R = [r for x, _ in v for r in x]; B = [b for _, b in v]; l = np.array([r["life"] for r in R]); print("b %.2f c %.2f boxes %d | free waves %.2f | line points mean %.0f, at the end %s | points send %.2f silent %.2f | rings %d, life >= 100: %d, >= 200: %d, >= 400: %d, >= 600: %d, longest %.0f | s %d" % (*k, len(v), np.nanmean([b["free"] for b in B]), np.mean([b["points"] for b in B]), [b["lastpoints"] for b in B][:4], np.mean([b["sends"] for b in B]), np.mean([b["silent"] for b in B]), len(R), *[(l >= a).sum() for a in (100, 200, 400, 600)], l.max() if len(l) else 0, np.mean([b["seconds"] for b in B])))
        for r in sorted(R, key=lambda r: -r["life"])[:4]: print("      ", r["box"], "t %.0f life %.0f length %.0f -> %.0f (max %.0f) sends %.2f silent %.2f %s" % tuple(r[x] for x in ("t0", "life", "L0", "L1", "Lmax", "sends", "silent", "end")))
