"""read3.py : what the 104 small 3D pilots gave (unregistered). Rings by strength of the push b*A inside the box."""
import json, glob, numpy as np
R = [r for f in sorted(glob.glob("pilots/scan3-*.json")) for r in json.load(open(f))]; X = [r for r in R if r["ok"] and r["last"][0] > .01]
print(len(R), "runs; not finite", sum(not r["ok"] for r in R), "; soap formed", len(X))
q = lambda r: abs(r["P"]["b"]) * r["last"][3]; Q = np.quantile([q(r) for r in X], [0, .25, .5, .75, 1])
for a, b in zip(Q[:-1], Q[1:]):
    Y = [r for r in X if a <= q(r) <= b]; d = [x for r in Y for x in r["donuts"]]; l = [x for r in Y for x in r["balls"]]; f = lambda t: (sum(x["beat"] is not None for x in t), sum(bool(x["beat"] and x["beat"]["yes"]) for x in t))
    print(f"push {a:.3f}-{b:.3f}: runs {len(Y)}, with a donut living >=100: {sum(any(x['life'] >= 100 for x in r['donuts']) for r in Y)}, donuts judged/beating {f(d)}, balls judged/beating {f(l)}, boxes beating {sum(r['box']['yes'] for r in Y)}")
for r in X:
    for n in ("donuts", "balls"):
        for x in r[n]:
            if x["beat"] and x["beat"]["yes"]: print(n, r["seed"], {k: round(v, 3) for k, v in r["P"].items()}, "push", round(q(r), 3), "life", x["life"], "t0", x["t0"], x["beat"])
    if r["box"]["yes"]: print("box", r["seed"], r["box"])
