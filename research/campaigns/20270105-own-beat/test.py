"""test.py [DIR] : the registered lines P0-P3"""
import sys, numpy as np
from own import H, box
if __name__ == "__main__":
    D = H / (sys.argv[1] if len(sys.argv) > 1 else "evidence"); W, pts = {}, []
    for f in sorted(D.glob("*.json")):
        p, B = box(f); R = [b for b in B if b["kind"] == "ring"]
        if not R: print(f.stem, "no ring kept with enough beats"); continue
        m = {k: float(np.mean([b[k] for b in R])) for k in ("size", "spacing", "breath", "dT")}; m["dz"] = float(np.mean([b["dZ"] / b["size"] for b in R])); m["fair"] = m["spacing"] - .007 * (m["size"] - 1000); W.setdefault(p["seed"], {})[p["b"]] = m; pts.append((m["dz"], m["dT"])); print(f.stem, "rings", len(R), {k: round(v, 3) for k, v in m.items()})
    ok = {s: w for s, w in W.items() if -.2 in w and -.002 in w}; d = [w[-.2]["fair"] - w[-.002]["fair"] for w in ok.values()]; raw = [w[-.2]["spacing"] - w[-.002]["spacing"] for w in ok.values()]; P0 = bool(ok) and all(w[-.2]["breath"] >= 3 * w[-.002]["breath"] for w in ok.values()); few = len(ok) < 3
    print("P0", P0, "| counted whites", len(ok)); print("P1", "not decided" if few or not P0 else "yes" if all(x >= 1 for x in d) or all(x <= -1 for x in d) else "no" if all(abs(x) <= .3 for x in d) else "not decided", "D", np.round(d, 2), "before taking out size", np.round(raw, 2))
    one = []
    for w in ok.values(): y = np.diff([w[b]["fair"] for b in sorted(w, reverse=True)]); one.append(len(w) == 4 and (all(y >= -.1) or all(y <= .1)))
    print("P2", sum(one) >= 3, one); x, y = np.array(pts).T; c = np.corrcoef(x, y)[0, 1]; print("P3", "not decided" if len(x) < 10 else "yes" if c >= .7 else "no" if c <= .3 else "between", "corr %.2f from %d boxes" % (c, len(x)))
