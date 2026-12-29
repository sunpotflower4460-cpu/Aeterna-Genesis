"""picture.py -> analysis/own-beat.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from own import H, box
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"})
C = {-.002: "#9ec5f4", -.07: "#5598e7", -.13: "#256abf", -.2: "#0d366b"}; M = dict(zip(C, "osD^")); W = {}
for f in sorted((H / "evidence").glob("*.json")):
    p, B = box(f); R = [b for b in B if b["kind"] == "ring"]; z = np.mean([b["size"] for b in R]); s = [b for b in B if b["kind"] != "ring" and b["size"] < z / 2]; n = min(len(b["d"]) for b in R)
    W.setdefault(p["seed"], {})[p["b"]] = dict(R=R, z=z, s=np.mean([b["spacing"] for b in R]), gap=np.mean([b["spacing"] for b in R]) - np.mean([b["spacing"] for b in s]), d=np.mean([b["d"][:n] for b in R], 0), m=np.mean([b["m"][:n] for b in R], 0))
f, ax = plt.subplots(1, 3, figsize=(17, 5.4)); a = ax[0]
for b in C: Q = [r for w in W.values() for r in w[b]["R"]]; a.scatter([r["size"] for r in Q], [r["spacing"] for r in Q], color=C[b], marker=M[b], s=42, edgecolor="white", lw=.6, label=f"push {abs(b):g}")
a.set_title("Bigger rings beat slower; push adds a little\neach mark = one ring (68 rings, 16 boxes)"); a.set_xlabel("size of the ring (cells)"); a.set_ylabel("time between beats"); a.legend(frameon=False, loc="lower right")
a = ax[1]
for s, w in W.items():
    x = w[-.002]; a.plot(x["m"], x["d"], color="#5598e7", lw=2); a.scatter(x["m"][0], x["d"][0], s=50, facecolor="white", edgecolor="#5598e7", zorder=3); a.scatter(x["m"][-1], x["d"][-1], s=50, color="#5598e7", zorder=3); a.annotate(f"white {str(s)[-1]}", (x["m"][0], x["d"][0]), xytext=(8, -14 if s % 10 in (2, 3) else 6), textcoords="offset points", color="#52514e")
a.set_title("Almost no push: when size changes, the beat follows\nopen = early, filled = late (mean of the rings in a box)"); a.set_xlabel("size of the ring (cells)"); a.set_ylabel("time between beats")
a = ax[2]
for (s, w), c, m in zip(W.items(), ("#2a78d6", "#1baf7a", "#eda100", "#4a3aa7"), "osD^"): a.plot([abs(b) for b in C], [w[b]["gap"] for b in C], color=c, marker=m, lw=2, ms=8, label=f"white {str(s)[-1]}")
a.set_title("Stronger push: rings and small balls beat more alike\n(seen afterwards, not registered)"); a.set_xlabel("push of the beat on the soap"); a.set_ylabel("rings slower than small balls by (time)"); a.set_ylim(0); a.legend(frameon=False)
plt.tight_layout(); plt.savefig("analysis/own-beat.png", dpi=120)
