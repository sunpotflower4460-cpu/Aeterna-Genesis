"""holes.py : a ring is followed ON while its hole is shut (beat.track stopped at the first shut frame, also if the hole came back one beat later).
hole: 1 / 0 every 4. It ends only by joining (same rule as beat.track), by going, or by getting a second hole."""
import numpy as np
def follow(O, fate, t0=200, ev=4):
    live, out = [], []
    for m, k, w in fate.pieces(O[t0 // ev][0]):
        if not w and k == 1 and fate.donut.ends(m) == 1: L = dict(m=m, X=[], soap=[], hole=[]); live.append(L); out.append(L)
    for i in range(t0 // ev, len(O)):
        P = fate.pieces(O[i][0]); nx = []
        for L in live:
            b, j = max(((int((L["m"] & m).sum()), j) for j, (m, _, _) in enumerate(P)), default=(0, -1)); m, k, w = P[j] if b else (None, 0, False)
            L["end"] = "gone" if not b else "joined" if w or m.sum() > 1.35 * L["m"].sum() else "changed" if k > 1 else "end of run"; L["t"] = i * ev
            if L["end"] == "end of run": L["m"] = m; L["X"].append(float(f"{O[i][1][m].mean():.5g}")); L["soap"].append(int(m.sum())); L["hole"].append(int(k)); nx.append(L)
        live = nx
    for L in out: L.pop("m")
    return out
def life(L, T, t0=200, ev=4, stay=200):
    """lost: the hole shuts and stays shut >= stay (one beat), or the ring joins / goes / changes. -> (time of loss, T if not lost), how, list of (start, length) of all shuts"""
    h = np.array(L["hole"] + [1]); S = []; i = 0
    while i < len(h) - 1:
        if h[i] == 0:
            j = i
            while j < len(h) - 1 and h[j] == 0: j += 1
            S.append((t0 + ev * i, ev * (j - i), j == len(h) - 1)); i = j
        else: i += 1
    for s, n, last in S:
        if n >= stay: return s, "shut for good", [x[:2] for x in S]
    if L["end"] != "end of run": return L["t"], L["end"], [x[:2] for x in S]
    if S and S[-1][2]: return T, "shut at the end, less than a beat", [x[:2] for x in S]
    return T, "kept", [x[:2] for x in S]
