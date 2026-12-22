"""Who came from whom. Rings = closed vortex curves that do not wind round the box, smoothed length >= LMIN.

Successive frames (every 2 time units) are linked by proximity: every point of a curve votes for the nearest
curve of the other frame (periodic distance, at most RMAX). A link is kept if at least 25 % of the points of
either curve vote for the other. Kinds of birth of a ring:
  split    one parent curve, at least two child curves, the parent linked to no other parent
  exchange several parents and several children (reconnection between different curves)
  merge    several parents, one child
  appear   no parent (below the threshold before, or new)
"""
import numpy as np
from scipy.spatial import cKDTree
import common

LMIN, RMAX = 18.0, 4.0


def frame(ls):
    out = []
    for p, closed, w in ls:
        L = common.smooth_length(p, closed)
        kind = "ring" if closed and w == (0, 0, 0) else "through" if closed else "open"
        out.append(dict(p=p, L=L, kind=kind, ring=kind == "ring" and L >= LMIN))
    return out


def link(a, b, shape):
    """set of (i, j) links between curves of frames a and b"""
    if not a or not b:
        return set()
    box = np.array(shape, float)
    A = [np.mod(c["p"], box) % box for c in a]
    B = [np.mod(c["p"], box) % box for c in b]
    ia, ib = np.repeat(np.arange(len(A)), [len(x) for x in A]), np.repeat(np.arange(len(B)), [len(x) for x in B])
    out = set()
    for X, Y, ix, iy, rev in ((A, B, ia, ib, 0), (B, A, ib, ia, 1)):
        d, n = cKDTree(np.concatenate(Y), boxsize=box).query(np.concatenate(X), distance_upper_bound=RMAX)
        ok = np.isfinite(d)
        M = np.zeros((len(X), len(Y)))
        np.add.at(M, (ix[ok], iy[n[ok]]), 1)
        M /= np.array([len(x) for x in X])[:, None]
        for i, j in np.argwhere(M >= .25):
            out.add((int(j), int(i)) if rev else (int(i), int(j)))
    return out


def analyse(frames, shape):
    """frames: output of common.read_lines"""
    F = [frame(l) for _, _, l in frames]
    t = np.array([f[0] for f in frames])
    ev = dict(split=[], exchange=[], merge=[], appear=[])
    links = []
    gen = [{i: 0 for i, c in enumerate(F[0])}] if F else []
    for n in range(1, len(F)):
        lk = link(F[n - 1], F[n], shape)
        links.append(lk)
        par = {j: [i for i, jj in lk if jj == j] for j in range(len(F[n]))}
        chi = {i: [j for ii, j in lk if ii == i and F[n][j]["L"] >= LMIN] for i in range(len(F[n - 1]))}
        g = {}
        for j, c in enumerate(F[n]):
            P = par[j]
            g[j] = max([gen[-1][i] for i in P], default=0)
            if not c["ring"]:
                continue
            if not P:
                ev["appear"].append((t[n], j))
            elif len(P) == 1:
                if len(chi[P[0]]) >= 2 and all(par[q] == P for q in chi[P[0]]):
                    g[j] += 1
                    ev["split"].append((t[n], j, F[n - 1][P[0]]["kind"], F[n - 1][P[0]]["L"], c["L"]))
            else:
                ev["exchange" if any(len(chi[i]) >= 2 for i in P) else "merge"].append((t[n], j))
        gen.append(g)
    return dict(t=t, F=F, cycles=cycles(t, F, links), links=links, gen=gen, ev=ev,
                rings=np.array([sum(c["ring"] for c in f) for f in F]),
                through=np.array([sum(c["kind"] == "through" for c in f) for f in F]),
                length=np.array([sum(c["L"] for c in f) for f in F]))


def cycles(t, F, links, grow=1.5):
    """Full turns: a ring born by a split (its parent, a ring, linked to it and at least one other ring and to no
    other parent), followed frame to frame while it keeps its identity (exactly one parent, exactly one child), that
    grows to at least `grow` times its birth length and then itself splits into at least two rings.
    Reconnection with another curve ends the identity (not counted). Returns all split-born rings:
    (birth, end, L_birth, L_max, fate) with fate split / gone / contact / open(end of record)."""
    par = [None] + [{} for _ in links]
    chi = [{} for _ in links] + [{}]
    for n, lk in enumerate(links):
        for i, j in lk:
            par[n + 1].setdefault(j, []).append(i)
            chi[n].setdefault(i, []).append(j)

    def is_split(n, i):
        """curve i of frame n divides into >= 2 rings between n and n+1, touching nothing else"""
        c = chi[n].get(i, [])
        return F[n][i]["ring"] and len(c) >= 2 and all(par[n + 1][j] == [i] for j in c) and \
            sum(F[n + 1][j]["ring"] for j in c) >= 2

    out = []
    for n in range(len(links)):
        for i in range(len(F[n])):
            if not is_split(n, i):
                continue
            for j in chi[n][i]:
                if not F[n + 1][j]["ring"]:
                    continue
                m, q, L0 = n + 1, j, F[n + 1][j]["L"]
                Lm = L0
                while True:
                    if m == len(links):
                        fate = "open"
                    elif is_split(m, q):
                        fate = "split"
                    else:
                        c = chi[m].get(q, [])
                        if not c:
                            fate = "gone"
                        elif len(c) == 1 and par[m + 1][c[0]] == [q]:
                            m, q = m + 1, c[0]
                            Lm = max(Lm, F[m][q]["L"])
                            continue
                        else:
                            fate = "contact"
                    break
                out.append((float(t[n + 1]), float(t[m]), L0, Lm, fate, fate == "split" and Lm >= grow * L0))
    return out
