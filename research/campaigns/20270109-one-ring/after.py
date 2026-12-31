"""after.py : checks thought of AFTER reading test.py. NOT registered, no verdict rests on them."""
import json, numpy as np
from pathlib import Path
from test import rings, half, SL
H = Path(__file__).resolve().parent; R = rings("evidence"); C = [r for r in R if abs(r["dA"]) >= .003]
print("1. where the soap went: cells first5 -> last5 beats, per box, all bodies that live to the end; box total first/last record")
for f in sorted((H / "evidence").glob("*.json")):
    r = json.loads(f.read_text()); o = {"ring": [], "ball": []}
    for b in r["bodies"]:
        if len(b["beats"]) >= 12:
            c = [x["cells"] for x in b["beats"]]; o[b["kind"]].append((np.mean(c[:5]), np.mean(c[-5:])))
    ends = [b["end"] for b in r["bodies"] if b["end"] != "kept"]; g = lambda k: np.array(o[k]).reshape(-1, 2); a, b = g("ring"), g("ball"); i = int(b[:, 1].argmax()) if len(b) else None
    print(f.stem, "rings %d: %+.0f" % (len(a), (a[:, 1] - a[:, 0]).sum()), "balls %d: %+.0f" % (len(b), (b[:, 1] - b[:, 0]).sum()), "largest ball %.0f -> %.0f" % tuple(b[i]) if len(b) else "", "small balls %+.0f" % ((b[:, 1] - b[:, 0]).sum() - (b[i, 1] - b[i, 0])) if len(b) else "", "box", r["box"][0], r["box"][-1], ends or "")
print("2. straight line of beat change on change of A, rings as points")
for n, s in (("all", R), ("not pushed", [r for r in R if r["push"] > -.1]), ("pushed", [r for r in R if r["push"] < -.1]), ("growing (A falls .003)", [r for r in C if r["dA"] < 0]), ("shrinking", [r for r in C if r["dA"] > 0])):
    x, y = np.array([r["dA"] for r in s]), np.array([r["dT"] for r in s]); p = np.polyfit(x, y, 1); print("  %-22s rings %3d slope %.0f beat change at no change of A %+.2f corr %.3f | mean ratio %.2f" % (n, len(s), p[0], p[1], np.corrcoef(x, y)[0, 1], y.mean() / (SL * x.mean())))
print("3. steady rings by push:", {n: (len(s), round(float(np.median(np.abs(s))), 2), round(float(np.max(np.abs(s))), 2), round(float(np.mean(s)), 2)) for n, s in ((n, [r["dT"] for r in R if abs(r["dA"]) < .001 and (r["push"] < -.1) == p]) for n, p in (("not pushed", False), ("pushed", True)))}, "(rings, median, max, mean)")
print("4. does the beat turn back? every changing ring, 3-beat means: net change and longest way back")
z = []
for r in C:
    y = np.convolve(r["g"]["spacing"], np.ones(3) / 3, "valid"); s = np.sign(y[-1] - y[0]); w = s * y; back = float((np.maximum.accumulate(w) - w).max()); z.append((r["box"], r["i"], round(float(y[-1] - y[0]), 2), round(back, 2)))
print("  back/net median %.2f max %.2f" % (np.median([b / abs(n) for _, _, n, b in z]), np.max([b / abs(n) for _, _, n, b in z])), "\n  half-way beat of the beat minus of A, by push:", {p: round(float(np.median([half(r["g"]["spacing"]) - half(r["g"]["A"]) for r in C if (r["push"] < -.1) == p])), 1) for p in (False, True)})
print("5. the odd white 229609 and the growing 229610, ring by ring: beat spacing")
for r in R:
    if r["box"] in ("b200-229609", "b200-229610", "b200-229608"): print(" ", r["box"], r["i"], "T", np.round(r["g"]["spacing"], 1).tolist(), "\n      size", np.round(r["g"]["cells"]).astype(int).tolist(), "\n      A", np.round(r["g"]["A"], 4).tolist())
print("6. last five beats: is it still changing? median |change of size| per beat in the last 5, changing rings: %.2f %%, first 5: %.2f %%" % tuple(100 * np.median([abs(r["g"]["cells"][s][-1] / r["g"]["cells"][s][0] - 1) / 4 for r in C]) for s in (slice(-5, None), slice(0, 5))))
