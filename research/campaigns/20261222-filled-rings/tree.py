"""Family tree of the pieces of fluid 2. A piece = connected region with |q|^2 > THR and at least LEAST volume.
Pieces of successive frames are linked when they share cells (each piece is followed to every later piece holding at
least 20 % of either). A division counts only if at least two children are still separate `HOLD` frames later.
torus = exactly one hole (handle), no cavity, for at least 2 successive frames."""
import numpy as np
import shape

THR, LEAST, HOLD = .3, 60., 3


def frames(rho, h=1., thr=THR):
    out = []
    for r in rho:
        P = [x for x in shape.report(r > thr) if x["cells"] * h ** 3 >= LEAST]
        for x in P:
            x["vol"] = x["cells"] * h ** 3
            x["amount"] = float(r[x["mask"]].sum() * h ** 3)
        out.append(P)
    return out


def tree(F):
    n = len(F)
    kids = [[[j for j, b in enumerate(F[t + 1]) if (o := (a["mask"] & b["mask"]).sum()) >= .2 * a["cells"] or o >= .2 * b["cells"]] for a in F[t]] for t in range(n - 1)] + [[[] for _ in F[-1]]]
    par = [[[] for _ in F[0]]] + [[[i for i in range(len(F[t])) if j in kids[t][i]] for j in range(len(F[t + 1]))] for t in range(n - 1)]

    def later(t, i, k):       # set of descendants k frames on
        s = {i}
        for m in range(t, min(t + k, n - 1)):
            s = {j for q in s for j in kids[m][q]}
        return s
    nodes, open_ = [], {i: dict(born=0, gen=0, parent=None, start=0) for i in range(len(F[0]))}
    live = {}
    for i in open_:
        nodes.append(dict(born=0, gen=0, parent=None, amount0=F[0][i]["amount"], handles=[F[0][i]["handles"] if not F[0][i]["cavities"] else -1], fate="open", end=n - 1))
        live[i] = len(nodes) - 1
    for t in range(n - 1):
        new = {}
        for j in range(len(F[t + 1])):
            P = par[t + 1][j]
            hd = F[t + 1][j]["handles"] if not F[t + 1][j]["cavities"] else -1
            if len(P) == 1 and len(kids[t][P[0]]) == 1:
                k = live[P[0]]
            else:
                if len(P) == 1:                       # candidate division: do at least two children stay apart?
                    sib = kids[t][P[0]]
                    sets = [later(t + 1, q, HOLD) for q in sib]
                    apart = sum(bool(s) and all(s.isdisjoint(o) for m, o in enumerate(sets) if m != a) for a, s in enumerate(sets)) >= 2
                    q = live[P[0]]
                    if not apart:                     # flicker: the biggest child carries the identity on
                        big = max(sib, key=lambda x: F[t + 1][x]["cells"])
                        if j == big:
                            new[j] = q
                            nodes[q]["handles"].append(hd)
                            continue
                        nodes.append(dict(born=t + 1, gen=nodes[q]["gen"], parent=q, amount0=F[t + 1][j]["amount"], handles=[hd], fate="open", end=n - 1, flicker=True))
                    else:
                        nodes[q]["fate"], nodes[q]["end"] = "divide", t
                        nodes.append(dict(born=t + 1, gen=nodes[q]["gen"] + 1, parent=q, amount0=F[t + 1][j]["amount"], handles=[hd], fate="open", end=n - 1))
                else:
                    for q in P:
                        if nodes[live[q]]["fate"] == "open":
                            nodes[live[q]]["fate"], nodes[live[q]]["end"] = "merge", t
                    g = max([nodes[live[q]]["gen"] for q in P], default=0)
                    nodes.append(dict(born=t + 1, gen=g, parent=None, amount0=F[t + 1][j]["amount"], handles=[hd], fate="open", end=n - 1, merged=len(P)))
                new[j] = len(nodes) - 1
                continue
            nodes[k]["handles"].append(hd)
            new[j] = k
        for i in range(len(F[t])):
            if not kids[t][i] and nodes[live[i]]["fate"] == "open":
                nodes[live[i]]["fate"], nodes[live[i]]["end"] = "gone", t
        live = new
    for v in nodes:
        s = v["handles"]
        v["torus"] = any(a == b == 1 for a, b in zip(s, s[1:]))
        v["torus3"] = any(a == b == c == 1 for a, b, c in zip(s, s[1:], s[2:]))
        v["full_turn"] = bool(v["parent"] is not None and not v.get("flicker") and nodes[v["parent"]]["fate"] == "divide" and v["torus"] and v["fate"] == "divide")
    return nodes


if __name__ == "__main__":          # instrument check on drawn shapes (no simulation)
    x = np.stack(np.meshgrid(*[np.arange(64)] * 3, indexing="ij")).astype(float)
    ball = lambda c, r: (sum((x[a] - c[a]) ** 2 for a in range(3)) < r * r).astype(float)
    tor = lambda c, R, r: (np.hypot(np.hypot(x[0] - c[0], x[1] - c[1]) - R, x[2] - c[2]) < r).astype(float)
    A = [ball((32, 32, 20), 9)] * 3 + [tor((32, 32, 20), 8, 4)] * 3
    B = [ball((20, 32, 20), 7) + ball((44, 32, 20), 7)] * 4 + [tor((20, 32, 20), 6, 3) + ball((44, 32, 20), 7)] * 3
    C = [ball((14, 32, 20), 5) + ball((27, 32, 20), 5) + ball((44, 32, 20), 7)] * 5
    N = tree(frames(A + B + C))
    print("PASS" if len(N) == 5 and sum(v["full_turn"] for v in N) == 1 and max(v["gen"] for v in N) == 2 and N[0]["torus3"] else "FAIL", "family tree with one full turn")
    N = tree(frames(A[:3] + [B[0]] + A[:3] + A[:3]))
    print("PASS" if all(v["fate"] != "divide" for v in N) else "FAIL", "a flicker is not a division")
