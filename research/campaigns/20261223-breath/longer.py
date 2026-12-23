"""longer.py seed : one scan3 pilot again, exactly the same start, nothing touched, three times as long"""
import sys, json, glob, numpy as np, scan3, breath
r = next(r for f in sorted(glob.glob("pilots/scan3-*.json")) for r in json.load(open(f)) if r["seed"] == int(sys.argv[1]))
L, O = breath.grow({k: [v] for k, v in r["P"].items()}, [r["seed"]], 900, n=32, every=4); same = bool(abs(L[75, :, 0] - r["last"]).max() < 1e-4); T = [x for x in scan3.follow(np.array([x[0][0] for x in O]), 4) if x["life"] >= 100]
json.dump(dict(seed=r["seed"], P=r["P"], same_as_before=same, tracks=T), open(f"pilots/longer-{r['seed']}.json", "w")); print(r["seed"], "same until 300:", same)
for x in T: print("  ", "donut" if x["plain"] > .5 * len(x["y"]) else "one hole" if x["kind"] else "ball", x["t0"], x["life"], x["beat"], [round(v) for v in x["y"][::15]])
