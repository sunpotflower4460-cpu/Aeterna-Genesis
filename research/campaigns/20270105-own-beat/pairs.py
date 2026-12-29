"""pairs.py : after the registered reading (not registered).  Small balls (< half the ring size, own size steady within 30 %) v rings in the same box: how far apart are their beats, by b?  And the big ball."""
import numpy as np
from own import H, box
S = {}
for f in sorted((H / "evidence").glob("*.json")):
    p, B = box(f); R = [b for b in B if b["kind"] == "ring"]; m = np.mean([b["size"] for b in R]); q = [b for b in B if b["kind"] != "ring"]; s = [b for b in q if b["size"] < m / 2]; big = [b for b in q if b["size"] > 1.5 * m]
    d = np.mean([b["spacing"] for b in R]) - np.mean([b["spacing"] for b in s]) if s else np.nan; S.setdefault(p["seed"], {})[p["b"]] = (m, d)
    print(f.stem, "ring size %.0f" % m, "small balls %d size %.0f" % (len(s), np.mean([b["size"] for b in s]) if s else 0), "rings slower than small balls by %.2f" % d, "big", [(round(b["size"]), round(b["spacing"], 2), len(b["d"]), round(b["breath"], 2)) for b in big], "small breath %.3f" % np.mean([b["breath"] for b in s]))
for s, w in S.items(): print(s, "size at b weak->strong", [round(w[b][0]) for b in sorted(w, reverse=True)], "gap", [round(w[b][1], 2) for b in sorted(w, reverse=True)])
