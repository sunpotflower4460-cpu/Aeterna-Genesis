"""Score the registered predictions. python analyze.py EVIDENCE_DIR -> analysis/results.json"""
import collections, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
R = {p.stem: json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json")) if p.stem != "record"}
arm = lambda a: [r for n, r in R.items() if n.rsplit("-s", 1)[0] == a and r["returncode"] == 0]

def last(r):                      # total vortex length at the end
    return r["length"][-1]

def row(r):
    t = np.array(r["t"]); late = t >= 400
    cy = r["cycles"]; fates = collections.Counter(c[4] for c in cy)
    rings = np.array(r["rings"])
    up = 0; lo = 10**9             # largest rise of the ring count after t = 200 (min so far -> later max)
    for x in rings[t >= 200]:
        lo = min(lo, x); up = max(up, x - lo)
    return dict(case=r["case"], alive=last(r) > 0, L_end=last(r), L_late=float(np.mean(np.array(r["length"])[late])),
                rings_late=float(rings[late].mean()), rings_max_late=int(rings[late].max()), rise=int(up),
                ring_splits_late=sum(1 for e in r["events"]["split"] if e[0] >= 400 and e[2] == "ring"),
                appear=len(r["events"]["appear"]), split_born=len(cy), fates=dict(fates),
                full_turns=sum(bool(c[5]) for c in cy), seconds=r["seconds"])

out = {a: [row(r) for r in arm(a)] for a in ("wind", "stop", "nowind", "still", "straight", "twisted", "jet", "fine")}
al = lambda a: (sum(r["alive"] for r in out[a]), len(out[a]))
flat = [r2["n_curves"] for r2 in arm("flat2d")]
rises = [int(max(np.array(x[50:]) - np.minimum.accumulate(x[50:]))) for x in flat]
fates = collections.Counter(); [fates.update(r["fates"]) for r in out["wind"]]
born = sum(r["split_born"] for r in out["wind"])
turns = sum(r["full_turns"] > 0 for r in out["wind"])
P = {
 "H1": dict(wind=al("wind"), stop=al("stop"), hit=al("wind")[0] >= 6 and al("stop")[0] <= 2),
 "H2": dict(splits=[r["ring_splits_late"] for r in out["wind"]], rise=[r["rise"] for r in out["wind"]],
            hit=sum(r["ring_splits_late"] >= 5 and r["rise"] >= 5 for r in out["wind"]) >= 6),
 "H3": dict(full_turn_runs=turns, contact_share=fates["contact"] / max(born, 1), fates=dict(fates), hit=turns <= 2 and fates["contact"] >= .7 * born),
 "H4": dict(straight=al("straight"), twisted=al("twisted"), hit=al("twisted")[0] - al("straight")[0] >= 3),
 "H5": dict(still_curves_max=[max(r["n_curves"]) for r in arm("still")], appear=[r["appear"] for r in out["wind"]],
            hit=all(max(r["n_curves"]) == 0 for r in arm("still")) and sum(r["appear"] for r in out["wind"]) == 0),
 "H6": dict(jet=al("jet"), hit=al("jet")[0] <= 4),
 "H7": dict(rise_2d=rises, end_2d=[x[-1] for x in flat], hit=all(x <= 1 for x in rises)),
}
(HERE / "analysis").mkdir(exist_ok=True)
(HERE / "analysis/results.json").write_text(json.dumps(dict(predictions=P, runs=out), indent=1))
print(json.dumps(P, indent=1))
for a, v in out.items():
    print(a)
    for r in v: print("  ", {k: r[k] for k in ("case", "alive", "L_late", "rings_late", "rise", "ring_splits_late", "full_turns", "fates")})
