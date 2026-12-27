"""move.py : after the fact. Do rings that hold their size travel? Speed of the middle of the ring over 10 time units (cells per time unit), for round rings, against the rate of size over the same time"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "20261228-taiji-ring"
def seg(o, W=10):
    n, h = o["params"]["n"], o["params"]["h"]; out = []
    for j, r in enumerate(o["rings"]):
        a = np.array(r["at"], float); L = r["L"]
        for i in range(0, len(L) - W, W):
            if r.get("round") and min(r["round"][i:i + W + 1]) >= .7:
                d = (a[i + W] - a[i] + n / 2) % n - n / 2; out.append((L[i], ((L[i + W] ** 2 - L[i] ** 2) * (h / 2 / np.pi) ** 2 / 2 / W), float(np.linalg.norm(d)) / W * h, r["ok"][i], j, r["t0"] + i))
    return out
if __name__ == "__main__":
    S = {"calm": C.glob("evidence/calm*"), "b.5 c-1": [*C.glob("edge/edge10*"), *C.glob("stay/*")], "b.5 c-1.1": C.glob("edge/edge11*"), "b.25 c-1.4": (H / "confirm").glob("b0.25*"), "b1 c-.72": (H / "confirm").glob("b1.0*")}
    for g, F in S.items():
        X = np.array([s[:4] for f in F for s in seg(json.loads(f.read_text())) if 60 <= s[0] < 150]); print(g, len(X), "| speed by rate <-1, -1..-.3, -.3..+.3, >.3:", [(len(q), round(float(np.median(q[:, 2])), 3)) for a, b in ((-99, -1), (-1, -.3), (-.3, .3), (.3, 99)) if len(q := X[(X[:, 1] >= a) & (X[:, 1] < b)])], "corr rate-speed", round(float(np.corrcoef(X[:, 1], X[:, 2])[0, 1]), 2), "rate-taiji", round(float(np.corrcoef(X[:, 1], X[:, 3])[0, 1]), 2))
    for d, k in ((C / "stay", "big-227601"), (C / "stay", "big-227604"), (H / "confirm", "b0.25c-1.4-228106")):
        o = json.loads((d / f"{k}.json").read_text()); Z = seg(o); j = max({z[4] for z in Z}, key=lambda j: sum(z[4] == j for z in Z)); print(k, "time, length, rate, speed:", [(int(z[5]), round(z[0]), round(z[1], 2), round(z[2], 3)) for z in Z if z[4] == j][::3]); r = o["rings"][j]; print("   path", r["at"][::40], "threads", sorted({str(v) for v in r.get("thread", [])}), "\n   length of all lines", [t[1] for t in o["total"][::60]])
