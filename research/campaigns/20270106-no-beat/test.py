"""test.py : the registered lines N0-N5"""
import sys, numpy as np
from size import H, box
sys.path.insert(0, str(H.parent / "20270105-own-beat"))
import importlib.util; q = importlib.util.spec_from_file_location("own", H.parent / "20270105-own-beat" / "own.py"); own = importlib.util.module_from_spec(q); q.loader.exec_module(own)
Q = {}
for f in sorted((H / "evidence").glob("*.json")):
    r = box(f); k, s = f.stem.split("-"); ok = r["n"] > 0 and (r["beat"] >= .4 if r["B0"] == 1.9 else r["beat"] <= .02)
    if not ok: print("LEFT OUT", f.stem, "rings", r["n"], "beat", r["beat"]); continue
    b = [x for x in own.box(f)[1] if x["kind"] == "ring"] if r["B0"] == 1.9 else []; r["spacing"] = float(np.mean([x["spacing"] for x in b])) if b else np.nan; Q.setdefault(int(s), {})[k] = r
for s, w in sorted(Q.items()): print(s, *(f"{k}: size {w[k]['size']:.0f} rings {w[k]['n']} {'BIG' if w[k]['big'] else '-'} breath {w[k]['breath']:.3f}" + (f" spacing {w[k]['spacing']:.2f}" if w[k]["B0"] == 1.9 else "") + " |" for k in ("nopush", "push15", "push17", "push19") if k in w))
def gap(a, b, same=False): return np.array([w[a]["size"] - w[b]["size"] for _, w in sorted(Q.items()) if a in w and b in w and (not same or w[a]["big"] == w[b]["big"])])
def read(d, no, yes=100): return "not decided (too few)" if len(d) < 7 else "YES" if (d > 0).sum() >= len(d) - 1 and np.median(d) >= yes else "NO" if no(d) <= 50 else "not decided"
n1 = lambda d: np.median(abs(d)); n2 = np.median
for nm, a, b, no in (("N1 beat enlarges", "push19", "push17", n1), ("N2 push without beat enlarges", "push17", "nopush", n2), ("(not a line) push15 - nopush", "push15", "nopush", n2), ("(N3) push17 - push15", "push17", "push15", n1)):
    d, e = gap(a, b), gap(a, b, True); print(nm, read(d, no), "| all", np.round(d), "median %.0f, of |.| %.0f" % (np.median(d), np.median(abs(d))), "| N4 whites whose boxes agree on a big ball", np.round(e), "median %.0f" % np.median(e) if len(e) else "")
R = np.array([w["push19"]["spacing"] - w["nopush"]["spacing"] + 7.298 * (1000 / w["push19"]["size"] - 1000 / w["nopush"]["size"]) for _, w in sorted(Q.items()) if "push19" in w and "nopush" in w]); print("N5", "not decided (too few)" if len(R) < 7 else "YES slower" if (R >= .6).sum() >= len(R) - 1 else "NO" if np.median(abs(R)) <= .3 else "not decided", np.round(R, 2))
