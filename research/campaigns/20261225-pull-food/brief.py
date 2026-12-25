"""brief.py GLOB.. : short print of records (pilots only)"""
import json, sys, glob
import numpy as np
for f in sorted(sum((glob.glob(g) for g in sys.argv[1:]), [])):
    r = json.load(open(f)); b = r["box"]
    if "useA_in" not in b: print(f, "old record, no intake"); continue
    q = lambda k, i=100: float(np.sum(b[k][i:]) / np.sum(b["inside"][i:])); R = [x for x in r["tracks"] if x["kind"] == "ring"]
    print(f, r["params"]["seed"], "ok" if r["ok"] else "BROKEN", f'{r["seconds"]}s', "| per soap from 400: A %.4f B %.4f X %.3f" % (q("useA_in"), q("useB_in"), q("X")), "| soap", [round(x, 3) for x in b["soap"][::50]], "\n   rings", [(x["end"], x["t"], x["soap"][0], x["soap"][-1], x["beat"]["n"], x["beat"]["height"][-1:]) for x in R], "balls", [x["soap"][0] for x in r["tracks"] if x["kind"] == "ball"])
