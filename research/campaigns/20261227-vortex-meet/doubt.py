"""doubt.py : after the fact, not registered. Is 'against' measured the right way round? What are the meetings that leave nothing?"""
import json, subprocess, tempfile
import numpy as np
from pathlib import Path
from meet import H, V, beside, common, lineage
w = tempfile.mkdtemp(); subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(V / "solver.c"), "-o", w + "/s", "-lm"], check=True)
common.pair((32,) * 3, 6, 0, 0).astype(complex).tofile(w + "/i"); subprocess.run([w + "/s", w + "/i", w + "/o", *map(str, (32, 32, 32, .1, .2, 0, 1e9, 1, 0, 1, 1, 0, 1))], check=True); F = lineage.frame(common.read_lines(w + "/o.lines")[0][2])
print("1. two lines PLACED against each other, 6 apart (a test of the ruler only): share side by side, against =", [round(x, 2) for x in beside(F[0], F[1], np.array([32.] * 3))], "(must be 1, +1)")
D = {f.stem: json.loads(f.read_text()) for f in sorted((H / "evidence").glob("*.json"))}; D = {k: r for k, r in D.items() if "meetings" in r}
print("2. meetings, by how the shorter curve lies to the other (known outcome): nothing left / all")
for g in ("calm", "fed"):
    E = [(k, e) for k, r in D.items() if k.startswith(g) for e in r["meetings"] if e["later"] is not None and e["beside"]]; q = lambda c: f'{sum(e["later"] == [] for _, e in E if c(e["beside"]))}/{sum(c(e["beside"]) for _, e in E)}'
    print("  ", g, "side by side >= .8 and along (<= -.5):", q(lambda b: b[0] >= .8 and b[1] <= -.5), "| >= .8 and against (>= .5):", q(lambda b: b[0] >= .8 and b[1] >= .5), "| >= .8, neither:", q(lambda b: b[0] >= .8 and abs(b[1]) < .5), "| < .8, against:", q(lambda b: b[0] < .8 and b[1] >= .5), "| < .8, rest:", q(lambda b: b[0] < .8 and b[1] < .5))
print("3. calm boxes one by one: nothing left / all ; median against ; share of meetings with >= .8 side by side")
for k, r in D.items():
    e = [e for e in r["meetings"] if e["later"] is not None and e["beside"]]; print("  ", k, sum(x["later"] == [] for x in e), len(e), round(float(np.median([x["beside"][1] for x in e])), 2), round(float(np.mean([x["beside"][0] >= .8 for x in e])), 2), "sparse from", r["sparse_from"], "ambiguous cells", r["ambiguous"])
print("4. untouched rings (>= 20): length at birth, by whether it was longer at the end (fed)")
R = [x for k, r in D.items() if k.startswith("fed") for x in r["rings"] if x["t1"] - x["t0"] >= 20]
for a, b in ((18, 30), (30, 45), (45, 70), (70, 120), (120, 1e9)): z = [x["L"][-1] > x["L"][0] for x in R if a <= x["L"][0] < b]; print("  ", a, b, sum(z), "/", len(z))
