"""look.py DIR ... : one line a box: rings followed over the last 1200: size, spacing, breath (own.py: median over beats, straight line out), drift; big = a ball with mean soap >= 3500"""
import json, sys, importlib.util, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20270105-own-beat"))
q = importlib.util.spec_from_file_location("own", H.parent / "20270105-own-beat" / "own.py"); own = importlib.util.module_from_spec(q); q.loader.exec_module(own)
def box(f):
    p, B = own.box(f); R = [b for b in B if b["kind"] == "ring"]; m = {k: float(np.mean([b[k] for b in R])) if R else np.nan for k in ("size", "spacing", "breath", "dT")}
    return dict(case=Path(f).stem, seed=p["seed"], b=p["b"], M=p.get("M", 1.), n=len(R), big=max([b["size"] for b in B if b["kind"] != "ring"], default=0) >= 3500, drift=float(np.mean([b["dZ"] / b["size"] for b in R])) if R else np.nan, R=R, **m)
def say(r): print(r["case"], "M %g b %g rings %d size %.0f spacing %.2f breath %.4f drift of spacing %+.2f of size %+.1f %%" % (r["M"], r["b"], r["n"], r["size"], r["spacing"], r["breath"], r["dT"], 100 * r["drift"]), "BIG" if r["big"] else "")
if __name__ == "__main__":
    for d in sys.argv[1:]:
        for f in sorted(Path(d).glob("*.json")): say(box(f))
