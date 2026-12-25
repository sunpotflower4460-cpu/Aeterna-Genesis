"""sizes.py : existing records only. Did the balls and rings change size while the balls' spacing came to the rings'? (soap cells averaged over each beat, so the beat's own breathing drops out)"""
import json
import numpy as np
from step import rec, rises, H
def per_beat(x, f=1.): t = rises(x["X"], 400); s = np.array(x["soap"], float) * f; T = 400 + 4 * np.arange(len(s)); return t, np.array([s[(T >= a) & (T < b)].mean() for a, b in zip(t, t[1:])])
if __name__ == "__main__":
    for k in ("long-flow-225701", *[f"{f}-{s}" for f in ("flow", "none") for s in range(225711, 225716)]):
        print(k)
        for x in rec(k)["tracks"]:
            if x["end"] == "kept": t, s = per_beat(x); d = np.diff(t); print("  ", x["kind"], "size by beat", s.round(0).astype(int).tolist(), "spacing", d.round(1).tolist())
