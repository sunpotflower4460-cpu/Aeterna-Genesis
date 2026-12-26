"""phase.py : when does a ring close, measured from the nearest peak of X inside the soap of its box (- = before the peak)"""
import json, numpy as np
from scipy.signal import find_peaks
from pathlib import Path
H = Path(__file__).resolve().parent
def peaks(r): X = np.array(r["box"]["Xin"][50:] if "Xin" in r["box"] else r["box"]["X"][50:]); return 200 + 4 * find_peaks(X, prominence=.1 * X.mean())[0], float(X.std() / X.mean())
def shut(r):
    k, _ = peaks(r); return [(int(x["t"]), int(x["t"] - k[abs(k - x["t"]).argmin()]) if len(k) else None, x["soap"][-1] if x["soap"] else None) for x in r["tracks"] if x["kind"] == "ring" and x["end"] == "closed"]
if __name__ == "__main__":
    import sys
    for f in sorted((H / sys.argv[1]).glob("*.json")):
        r = json.loads(f.read_text()); k, s = peaks(r); R = [x for x in r["tracks"] if x["kind"] == "ring"]; print(f.stem, "ok", r["ok"], r["seconds"], "s | rings", len(R), [(x["end"], x["t"]) for x in R], "| closed (t, from peak, cells)", shut(r), "| peaks", k.tolist(), "swing %.2f" % s)
        for x in R[:3]: print("   cells every 20:", [int(v) for v in x["soap"][::5]]); print("   X every 20:", [round(v, 2) for v in x["X"][::5]])
