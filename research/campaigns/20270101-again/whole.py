"""whole.py DIR : lines that were silent all over (>= 90 % of their points <= .12, none >= .3) for >= 40 units; what becomes of them; and the lines that send all over again. A line is followed by its points: the piece at the next look that holds most of them"""
import sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261231-stop")); from read import tracks, med, HI, LO
def pieces(a):   # points with the same kind and length are one piece
    d = {}
    for r in a: d.setdefault((r[2], round(r[3], 3)), []).append(r)
    return [np.array(v) for v in d.values()]
def one(f, N=8):
    V = np.load(f)["rows"].astype(float); w = {}
    for v in tracks(V): w.update({(v[0, 0], t): x for t, x in zip(v[:, 1], med(v[:, 7]))})
    chains, live = [], []
    for t in np.unique(V[:, 1]):
        a = V[V[:, 1] == t]; P = pieces(a); own = {i: j for j, p in enumerate(P) for i in p[:, 0]}; new = []; taken = set(); st = [(p[0, 2], p[0, 3], np.mean([w[(i, t)] >= HI for i in p[:, 0]]), np.mean([w[(i, t)] <= LO for i in p[:, 0]]), len(p)) for p in P]
        for c in live:
            j = [own[i] for i in c["ids"] if i in own]
            if j:
                k = max(set(j), key=j.count); L0, L1 = c["S"][-1][1], st[k][1]
                if j.count(k) >= .6 * len(j) and k not in taken and .75 <= L1 / L0 <= 1.33: taken.add(k); c["ids"] = P[k][:, 0]; c["S"].append(st[k]); c["T"].append(t); new.append(c); continue
            chains.append(c)
        new += [dict(ids=P[k][:, 0], S=[st[k]], T=[t]) for k in range(len(P)) if k not in taken]; live = new
    out = []
    for c in chains + live:
        S = np.array(c["S"]); 
        if len(S) < N: continue
        sil = (S[:, 3] >= .9) & (S[:, 2] == 0); snd = S[:, 2] >= .9; k = np.array([sil[max(0, i - N + 1):i + 1].all() and i >= N - 1 for i in range(len(S))])
        if k.any() and c["T"][-1] >= 150: i = int(np.argmax(k)); z = S[i:]; q = z[:, 2] > 0; out.append(dict(box=f.stem, ring=bool(S[i, 0]), t=c["T"][i], L=S[i, 1], followed=5 * (len(z) - 1), silent_time=5 * int(sil[i:].sum()), first_send=5 * int(np.argmax(q)) if q.any() else None, most=float(z[:, 2].max()), sends_all_40=bool(any(snd[j:j + N].all() for j in range(i, len(S) - N + 1))), Lend=S[-1, 1]))
    return out
if __name__ == "__main__":
    A = [x for f in sorted(Path(sys.argv[1]).glob("*.npz")) for x in one(f)]
    for r in (True, False):
        X = [x for x in A if x["ring"] == r]; print("rings" if r else "lines round the box", "silent all over:", len(X), "followed (sum)", sum(x["followed"] for x in X), "| some point sends again:", sum(x["first_send"] is not None for x in X), "| at least half:", sum(x["most"] >= .5 for x in X), "| all over for 40:", sum(x["sends_all_40"] for x in X))
        for x in sorted(X, key=lambda x: -x["most"])[:8]: print("   ", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in x.items()})
