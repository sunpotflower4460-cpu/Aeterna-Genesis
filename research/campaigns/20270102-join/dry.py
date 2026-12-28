"""dry.py M DIR.. : joined rings, patch followed M looks: first look with any / a quarter for 4 looks / half for 8 looks; largest share; share at the end; nearest sender at joining; the line it joined"""
import sys, numpy as np, join
join.Box.patch.__defaults__ = (int(sys.argv[1]),)
def first(m, k): return next((5 * (i + 1) for i in range(len(m) - k + 1) if m[i:i + k].all()), None)
if __name__ == "__main__":
    for d in sys.argv[2:]:
        for r in join.load(d):
            if r["end"] == "bigger" and len(r["o"]): o = r["o"]; print(r["box"], r["t"], "L", r["L"], "->", r["to"], "| followed", 5 * len(o), "points at end", int(o[-1, 0]), "| any", first(o[:, 1] > 0, 1), "quarter", first(o[:, 1] >= .25, 4), "half", first(o[:, 1] >= .5, 8), "| most %.2f end %.2f" % (o[:, 1].max(), o[-1, 1]), "| nearest sender %.0f, closest within 50: %.0f" % (o[0, 3], o[:10, 3].min()), "| rest sends %.2f" % o[0, 4], "after 200: %.2f" % (o[39, 4] if len(o) > 39 else np.nan))
