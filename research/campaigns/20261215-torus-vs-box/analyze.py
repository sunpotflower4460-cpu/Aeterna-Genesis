"""Read every run of PLAN.json and score the registered predictions. python analyze.py RUNDIR"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "PLAN.json").read_text())
FILL, REBOUND, FLOW_MIN, WFRAC = 0.9, 1.2, 1e-3, 0.9


def one(path):
    d = np.load(path)
    t, nbar, vort, ndef, flow = d["t"], d["nbar"], d["vort"], d["ndef"], d["flow"]
    i_fill = int(np.argmax(nbar >= FILL)) if np.any(nbar >= FILL) else None
    r = {"t_fill": float(t[i_fill]) if i_fill is not None else None,
         "V0": float(vort[0]), "V_fill": float(vort[i_fill]) if i_fill is not None else None}
    if i_fill is not None:
        after = vort[i_fill + 1:]
        r["V_max_after_fill"] = float(after.max()) if after.size else None
        r["rebound"] = bool(after.size and after.max() > REBOUND * vort[i_fill])
    nz = np.nonzero(ndef > 0)[0]
    r["t_last"] = float(t[nz[-1]]) if nz.size else 0.0
    r["censored"] = bool(ndef[-1] > 0)
    r["ndef_end"] = int(ndef[-1])
    r["flow_end"] = float(flow[-1])
    r["persistent_flow"] = bool(ndef[-1] == 0 and flow[-1] >= FLOW_MIN)
    if d["wind"].shape[1]:
        w, f = d["wind"][-1], d["wfrac"][-1]
        r["wind_end"] = [int(x) for x in w]
        r["wfrac_end"] = [float(x) for x in f]
        r["nonzero_winding"] = bool(any(wi != 0 and fi >= WFRAC for wi, fi in zip(w, f)))
    return r


def main(rundir):
    rundir = Path(rundir)
    res = {}
    for case, c in PLAN["cases"].items():
        f = rundir / f"{c['space']}-{c['dim']}d-n{c['n']}-s{c['seed']}.npz"
        res[case] = one(f) if f.exists() else None
    out = {"runs": res, "scores": score(res)}
    (HERE / "analysis").mkdir(exist_ok=True)
    (HERE / "analysis" / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out["scores"], indent=1, ensure_ascii=False))


def group(res, space, dim, n):
    return {c["seed"]: res[k] for k, c in PLAN["cases"].items()
            if c["space"] == space and c["dim"] == dim and c["n"] == n and res[k] is not None}


def score(res):
    s = {}
    for dim, n in ((3, 48), (2, 256), (3, 64)):
        tor, box = group(res, "torus", dim, n), group(res, "box", dim, n)
        key = f"{dim}d-n{n}"
        k_w = sum(r.get("nonzero_winding", False) for r in tor.values())
        k_tf = sum(r["persistent_flow"] for r in tor.values())
        k_bf = sum(r["persistent_flow"] for r in box.values())
        pairs = [sd for sd in tor if sd in box]
        earlier = sum(box[sd]["t_last"] < tor[sd]["t_last"] for sd in pairs)
        s[key] = {"torus_runs": len(tor), "box_runs": len(box),
                  "torus_nonzero_winding": k_w, "torus_persistent_flow": k_tf, "box_persistent_flow": k_bf,
                  "pairs": len(pairs), "box_vanishes_earlier": earlier,
                  "torus_censored": sum(r["censored"] for r in tor.values()),
                  "box_censored": sum(r["censored"] for r in box.values())}
        if dim == 3 and n == 48:
            s["H1"] = verdict(k_w >= 3 and k_bf == 0, k_w <= 1 or k_bf >= 1)
            s["H2"] = verdict(earlier >= 6, earlier <= 4)
        if dim == 2:
            s["H4a"] = verdict(k_w >= 3 and k_bf == 0, k_w <= 1 or k_bf >= 1)
    main_runs = [r for k, r in res.items() if r is not None and PLAN["cases"][k]["n"] in (48, 256)]
    no_fill = sum(r["t_fill"] is None for r in main_runs)
    zero_at_fill = sum(r["t_fill"] is not None and (r["V_fill"] == 0 or r["V_fill"] >= r["V0"]) for r in main_runs)
    rebounds = sum(bool(r.get("rebound")) for r in main_runs)
    s["H3"] = {"runs": len(main_runs), "never_filled": no_fill, "zero_or_not_lower_at_fill": zero_at_fill,
               "rebounds": rebounds,
               "verdict": verdict(no_fill == 0 and zero_at_fill == 0 and rebounds == 0,
                                  zero_at_fill >= 1 or rebounds >= 2)}
    f3 = np.mean([r["censored"] for k, r in res.items() if r and PLAN["cases"][k]["dim"] == 3
                  and PLAN["cases"][k]["n"] == 48])
    f2 = np.mean([r["censored"] for k, r in res.items() if r and PLAN["cases"][k]["dim"] == 2])
    s["H4b"] = {"frac_vortices_left_3d": float(f3), "frac_vortices_left_2d": float(f2),
                "verdict": verdict(f2 >= f3, f2 < f3)}
    return s


def verdict(hit, miss):
    return "hit" if hit else ("miss" if miss else "neither")


if __name__ == "__main__":
    main(sys.argv[1])
