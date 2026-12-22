from pilot import *
def k(a):
    kind, amt, m, W, tilt, seed = a
    p, q = fields.drop(48, amt, seed=seed) if kind == "drop" else fields.ring(48, 9, amt, m, seed=seed, tilt=tilt)
    fr, E, rho = run(p, q, W, 260, dt=.1, keep=10)
    L = [round(sum(c["L"] for c in lineage.frame(f[2]))) for f in fr[::10]]
    s = [[(x["cells"], x["handles"]) for x in shape.report(r[1] > .3)] for r in rho]
    return a, "N2 %.3f" % (E["N2"][-1] / E["N2"][0]), "L", L, "\n   ", " ".join("%d:%s" % (10 * i, "+".join("%d%s" % (c, "" if h == 0 else "o" if h == 1 else "*%d" % h) for c, h in v)) for i, v in enumerate(s))
if __name__ == "__main__":
    import sys
    J = {"a": [("ring", 600, m, 0, t, s) for m, t, s in ((3, 37, 1), (3, 37, 2), (4, 20, 1), (2, 37, 1))],
         "b": [("drop", a, 0, W, 0, 1) for a, W in ((600, .5), (600, .7), (1500, .5), (1500, .7), (600, .9), (3000, .7), (3000, .5), (1500, .9))]}[sys.argv[1]]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(k, J): print(*r, flush=True)
