"""EXPLORATION on the registered records: do the bursts of ring number come with a loss of fluid density
(the wind tearing the fluid), and how many clean divisions happen while the fluid is intact (density >= 0.85; vortex cores alone lower the mean a little)?"""
import glob, json
import numpy as np
out = []
for f in sorted(glob.glob("evidence/runs/wind-*.json") + glob.glob("evidence/runs/fine-*.json")):
    r = json.load(open(f)); t = np.array(r["t"]); n = np.array(r["rings"])
    rho = np.interp(t, r["energy"]["t"], r["energy"]["dens"])
    sp = [e for e in r["events"]["split"] if e[2] == "ring" and e[0] >= 100]
    births = {(e[0], round(e[3], 3)) for e in sp}
    d = [(b, float(np.interp(b[0], t, rho))) for b in births]
    late = t >= 100; calm = late & (rho >= .85)
    out.append(dict(case=r["case"], corr=float(np.corrcoef(n[late], rho[late])[0, 1]), dens_min=float(rho[late].min()),
        dens_at_max_rings=float(rho[late][n[late].argmax()]), calm_share=float(calm.sum() / late.sum()), rings_max_calm=int(n[calm].max()),
        divisions=len(births), divisions_calm=sum(x >= .85 for _, x in d)))
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in out[-1].items()})
json.dump(out, open("exploration/burst.json", "w"), indent=1)
