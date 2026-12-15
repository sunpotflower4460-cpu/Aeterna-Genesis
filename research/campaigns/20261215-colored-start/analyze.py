"""Score T6's registered predictions. python analyze.py RUNDIR"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "PLAN.json").read_text())


def load(rundir, c):
    f = Path(rundir) / f"{c['start']}-{c['dim']}d-n{c['n']}-s{c['seed']}.npz"
    return np.load(f) if f.exists() else None


def t_fill(d):
    ok = np.nonzero(d["nbar"] >= 0.9)[0]
    return float(d["t"][ok[0]]) if ok.size else None


def main(rundir):
    runs, by = {}, {}
    for k, c in PLAN["cases"].items():
        d = load(rundir, c)
        if d is None:
            runs[k] = None
            continue
        i20 = int(np.argmin(np.abs(d["t"] - 20.0)))
        runs[k] = {"t_fill": t_fill(d), "band_t0": float(d["band"][0]), "band_t20": float(d["band"][i20]),
                   "ndef_end": int(d["ndef"][-1]), "flow_end": float(d["flow"][-1]),
                   "wind_end": d["wind"][-1].tolist(), "wfrac_end": d["wfrac"][-1].tolist()}
        by[(c["start"], c["dim"], c["seed"])] = runs[k]
    scores = {}
    for dim in (3, 2):
        seeds = sorted({c["seed"] for c in PLAN["cases"].values() if c["dim"] == dim})
        col = [by.get(("coloured", dim, s)) for s in seeds]
        whi = [by.get(("white", dim, s)) for s in seeds]
        lin = [by.get(("linear", dim, s)) for s in seeds]
        filled = sum(r is not None and r["t_fill"] is not None for r in col)
        delays = [None if (c is None or w is None or c["t_fill"] is None or w["t_fill"] is None)
                  else c["t_fill"] - w["t_fill"] for c, w in zip(col, whi)]
        ratios = [None if (c is None or l is None) else c["band_t20"] / max(l["band_t20"], 1e-300)
                  for c, l in zip(col, lin)]
        n = len(seeds)
        scores[f"{dim}d"] = {
            "coloured_filled": filled, "delays": delays, "band_ratio_t20": ratios,
            "H1": "hit" if filled == n else "miss",
            "H2": ("hit" if all(x is not None and x >= 50 for x in delays) else
                   "miss" if sum(x is None or x < 50 for x in delays) >= 2 else "neither"),
            "H3": "hit" if all(x is not None and x >= 1000 for x in ratios) else "miss"}
    out = {"runs": runs, "scores": scores}
    (HERE / "analysis").mkdir(exist_ok=True)
    (HERE / "analysis" / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(scores, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
