"""after.py : looks made AFTER the lines of PLAN.json were read (not registered)"""
import json, numpy as np
from read import D, long_
print("1 own waves (out) and waves passing over, by the taiji share, all rings with >= 100 frames; median [quarters]; rings counted once per class")
B = [(0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)]; S = {b: [] for b in B}; within = []
for k, o in D.items():
    for r in o["rings"]:
        if len(r["L"]) < 100: continue
        a = np.array([r["ok"], np.abs(r["out"]), r["over"], r["half"]])
        for b in B:
            m = (a[0] >= b[0]) & (a[0] < b[1])
            if m.sum() >= 3: S[b].append(np.median(a[1:, m], 1))
        h, l = a[0] >= .7, a[0] <= .4
        if h.sum() >= 5 and l.sum() >= 5: within.append((k.split("-")[0], *(np.median(a[i, h]) for i in (1, 2, 3)), *(np.median(a[i, l]) for i in (1, 2, 3))))
for b, v in S.items(): v = np.array(v); print("  taiji %.1f-%.1f" % b, "rings", len(v), "out", np.percentile(v[:, 0], (25, 50, 75)).round(3), "over", np.percentile(v[:, 1], (25, 50, 75)).round(3), "half", np.median(v[:, 2]).round(2))
w = np.array([x[1:] for x in within]); print("  same ring, high and low taiji:", len(w), "rings; own waves weaker in the low looks:", int((w[:, 3] < w[:, 0]).sum()), "; waves passing over stronger:", int((w[:, 4] > w[:, 1]).sum()), "; medians high out, over, half", np.median(w[:, :3], 0).round(3), "low", np.median(w[:, 3:], 0).round(3))
print("2 line per 128^3 and pieces per 128^3 at t 200, 500, 1000, 1500, 2000 (median over boxes)")
for g in ("wide", "narrow", "twin"):
    X = [o for k, o in D.items() if k.startswith(g)]; v = (X[0]["params"]["n"] / 128) ** 3; print("  ", g, [(t, round(float(np.median([o["total"][t - 20][1] for o in X]) / v)), round(float(np.median([sum(o["total"][t - 20][2:4]) for o in X]) / v), 1)) for t in (200, 500, 1000, 1500, 2000)])
print("3 ends of rings that lived >= 100, >= 300: share that met another / shrank away / came apart or line / still there")
for g in ("wide", "narrow", "twin"):
    for m in (100, 300): e = [r["end"] for k, o in D.items() if k.startswith(g) for r in o["rings"] if len(r["L"]) >= m]; print("  ", g, m, len(e), {x: e.count(x) for x in sorted(set(e))})
print("4 length every 100 of the LONG rings")
for k, o in D.items():
    for r in long_(o): print("  ", k, r["t0"], r["how"], [round(x) for x in r["L"][::100]])
print("5 longest stretch with the length inside a factor 1.1, rings with >= 100 frames, stretch >= 100: box, born, stretch, length, width of the ring over the box")
for k, o in D.items():
    for r in o["rings"]:
        L = np.array(r["L"]); b = (0, 0)
        if len(L) < 100: continue
        i = 0
        for j in range(len(L)):
            while L[i:j + 1].max() > 1.1 * L[i:j + 1].min(): i += 1
            if j - i > b[1] - b[0]: b = (i, j)
        if b[1] - b[0] >= 100: print("  ", k, r["t0"], b[1] - b[0], round(float(np.median(L[b[0]:b[1]]))), round(float(np.median(r["ext"][b[0]:b[1]])) / o["params"]["n"], 2))
