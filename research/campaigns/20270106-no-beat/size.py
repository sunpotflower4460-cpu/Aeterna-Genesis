"""size.py DIR ... : one line a box, works with or without a beat.  Rings = one hole, followed from 400 to 1600 (hole looked at every 4).  size = mean over those rings of the mean soap (cells) from 400 on; whole = the same rings' share of the box soap;
beat = median over the rings of the swing of X in the last 400 / its mean; breath = the same for the soap (straight line taken out); big = a ball kept to the end with mean soap >= 3500"""
import json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent
def swing(y): y = np.array(y[-100:], float); t = np.arange(len(y)); return np.ptp(y - np.polyval(np.polyfit(t, y, 1), t)) / y.mean()
def box(f):
    r = json.loads(Path(f).read_text()); p = r["params"]; K = [x for x in r["tracks"] if x["end"] == "kept"]; R = [x for x in K if x["kind"] == "ring"]; z = [np.mean(x["soap"]) for x in R]; B = np.array(r["box"])[75:]
    return dict(case=Path(f).stem, B0=p["B"], b=p["b"], seed=p["seed"], n=len(R), n400=sum(x["kind"] == "ring" for x in r["tracks"]), size=float(np.mean(z)) if R else np.nan, beat=float(np.median([swing(x["X"]) for x in R])) if R else np.nan, breath=float(np.median([swing(x["soap"]) for x in R])) if R else np.nan, X=float(np.mean([np.mean(x["X"]) for x in R])) if R else np.nan, big=max([np.mean(x["soap"]) for x in K if x["kind"] == "ball"], default=0.) >= 3500, soap=float(B[:, 1].mean()), xall=float(np.mean(r["Xmean"][75:])))
if __name__ == "__main__":
    for d in sys.argv[1:]:
        for f in sorted(Path(d).glob("*.json")): q = box(f); print(q["case"], "B0 %g b %g rings %d/%d size %.0f beat %.3f breath %.3f | X in rings %.3f, everywhere %.3f | soap in box %.0f" % tuple(q[k] for k in ("B0", "b", "n", "n400", "size", "beat", "breath", "X", "xall", "soap")), "BIG" if q["big"] else "")
