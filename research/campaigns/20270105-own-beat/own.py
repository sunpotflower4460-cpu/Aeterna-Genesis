"""own.py DIR ... : soap bodies kept to the end.  spacing = mean time between beats from t = 400; breath = median over beats of (largest - smallest soap in that beat) / mean, after taking out a straight line;
drift = (last 4 spacings - first 4), with the drift of the body's own size over the same beats"""
import json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261225-in-step"))
from step import rises
def body(x):
    s, z = rises(x["X"], 400), np.array(x["soap"], float); t = 400 + 4 * np.arange(len(z))
    if len(s) < 9: return None
    d = np.diff(s); I = [(t >= a) & (t < b) for a, b in zip(s, s[1:])]; m = np.array([z[i].mean() for i in I]); w = [np.ptp(z[i] - np.polyval(np.polyfit(t[i], z[i], 1), t[i])) / z[i].mean() for i in I]
    return dict(kind=x["kind"], size=z.mean(), spacing=d.mean(), breath=float(np.median(w)), dT=d[-4:].mean() - d[:4].mean(), dZ=m[-4:].mean() - m[:4].mean(), d=d, m=m)
def box(f): r = json.loads(Path(f).read_text()); return r["params"], [b for b in map(body, (x for x in r["tracks"] if x["end"] == "kept")) if b]
def closing(S):
    """S = lists of bodies, one list a box: does a body whose size drifts more than its box mates also change its spacing more?"""
    a, c = [], []
    for B in S:
        R = [b for b in B if b["kind"] == "ring"]
        if len(R) > 1: x, y = np.array([b["dZ"] / b["size"] for b in R]), np.array([b["dT"] for b in R]); a += list(x - x.mean()); c += list(y - y.mean())
    a, c = np.array(a), np.array(c); return len(a), float(np.corrcoef(a, c)[0, 1]), float(a @ c / (a @ a)) if len(a) > 2 else np.nan, float(a.std())
if __name__ == "__main__":
    G = {}
    for d in sys.argv[1:]:
        for f in sorted(Path(d).glob("*.json")):
            p, B = box(f); G.setdefault((p["b"], p["chi"], p["D"]), []).append(B); R = [b for b in B if b["kind"] == "ring"]
            if R: print(f.stem, "b %g chi %g D %g" % (p["b"], p["chi"], p["D"]), "rings %d size %.0f spacing %.2f breath %.3f drift of spacing %+.2f of size %+.1f %%" % (len(R), *[np.mean([b[k] for b in R]) for k in ("size", "spacing", "breath", "dT")], 100 * np.mean([b["dZ"] / b["size"] for b in R])))
    for k, S in sorted(G.items()): print("closing", k, "rings %d corr %.2f slope %.1f (spacing per 100 %% of size), scatter of size drift %.4f" % closing(S))
