"""after.py : after the registered reading (not registered). (1) white 229408: when do the boxes part?  (2) N5 with other size corrections  (3) which boxes got a very big ball"""
import json, numpy as np
from size import H, box
import test as T
Q = T.Q; print("---- after")
for k in ("nopush", "push15", "push17", "push19"):
    r = json.loads((H / "evidence" / f"{k}-229408.json").read_text()); K = sorted([x for x in r["tracks"]], key=lambda x: -(x["cells"])); print(k, "soap in box from 100 every 100", [round(b[1]) for b in r["box"][::25]], "\n   largest balls at 400 -> last:", [(x["kind"], x["cells"], x["soap"][-1] if x["soap"] else 0, x["end"], x["t"]) for x in K if x["kind"] == "ball"][:3], "| rings of 100:", [(x["fate"], x["t"]) for x in r["rings"]])
s0, y0, s1, y1 = (np.array([w[k][q] for _, w in sorted(Q.items())]) for k, q in (("nopush", "size"), ("nopush", "spacing"), ("push19", "size"), ("push19", "spacing")))
for nm, f in (("1/size", lambda s: 1000 / s), ("log size", np.log), ("straight", lambda s: s / 1000)):
    for who, s, y in (("no push", s0, y0), ("push", s1, y1)): c = np.polyfit(f(s), y, 1); print("N5 with", nm, "fitted on the 8", who, "boxes: slope %.2f" % c[0], "R", np.round((y1 - c[0] * f(s1)) - (y0 - c[0] * f(s0)), 2))
for k in ("nopush", "push15", "push17", "push19"): print(k, "very big ball in", sum(w[k]["big"] for w in Q.values()), "of 8; ring size with", round(np.mean([w[k]["size"] for w in Q.values() if w[k]["big"]])), "without", round(np.mean([w[k]["size"] for w in Q.values() if not w[k]["big"]])))
