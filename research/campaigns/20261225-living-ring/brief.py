"""brief.py GLOB : one short block per run"""
import json, sys, glob
import numpy as np
for f in sorted(glob.glob(sys.argv[1])):
    r = json.load(open(f)); b = r["box"]; g = lambda q: " ".join("%.2f" % x for x in b[q][::50]); print(r["case"], "" if r["ok"] else "BROKEN", "soap", g("soap"), "| A", g("A"), "| B", g("B")); print("   pieces all/one hole/net", [(len(p), sum(k == 1 and not w for _, k, w in p), sum(k > 1 or w for _, k, w in p)) for p in b["pieces"]][::2], "rings of 100:", [(x["fate"], x["t"]) for x in r["rings"]])
    for x in r["tracks"]: X = np.array(x["X"] or [0]); s = x["soap"] or [0]; print("     ", x["kind"], x["end"], x["t"], "soap", s[:: max(1, len(s) // 5)], "beats", x["beat"]["n"], x["beat"]["at"][-3:], x["beat"]["height"][-3:])
