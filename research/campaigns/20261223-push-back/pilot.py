import sys, time, push, fate
from pathlib import Path
o, mean, b, seed, T, *x = sys.argv[1:]; F, P = push.grow(o, float(mean), float(b), int(seed), float(T), **({"D": float(x[0])} if x else {}), hseed=int(x[1]) if len(x) > 1 else 0); print(Path(o).name, "fill", round(float((F[-1] > 100).mean()), 3), "pieces", len(push.ring.tori.shape.report(F[-1] > 100, 20)))
for L in fate.fate(F, P): a, z = L["log"][0], L["log"][-1]; print("  ", a[0], "->", L["t_end"] or "end", L["end"], "turns", [r[2] if r[3] >= .95 else "?" for r in L["log"]], "R", a[5], z[5], "tube", a[6], z[6])
