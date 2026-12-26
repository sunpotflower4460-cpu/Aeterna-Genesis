"""shape.py : what happens to the shape of one ring before the beat: box 225801 again, both ways on / push averaged -> analysis/shape_*.npz, shape_*.txt"""
import sys, json, numpy as np
from scipy import ndimage as nd
from split import H, grow, run
import go
w = sys.argv[1]; P = {**go.LAW, "cb": .06, "a0": 1., "kd": .003, "r": .2, "B": 2.1, "g": 0., "kp": .008, **({"puavg": 1, "tm": 200.} if w == "steady" else {})}
O = grow({**P, "eta": np.inf}, 225801, 580, n=48, h=.6, ti=P["ti"], budget=True); O = [o[:2] for o in O]; rec = json.loads((H.parent / "20261225-living-ring/evidence/edgebeat-225801.json").read_text() if w == "both" else (H / "pilots/make.json").read_text())
R = [x for x in rec["tracks"] if x["kind"] == "ring"]; print(w, "cells of box, largest difference from the record", max(abs(int((o[0] > 100).sum()) - c) for o, c in zip(O, rec["box"]["cells"])))
c0 = np.array(R[0]["at"]) / .6 if max(R[0]["at"]) > 0 else None; F = []
c = np.round(c0).astype(int)
for i in range(50, len(O)):
    u = O[i][0].astype(float) / 100 - 1; X = O[i][1]; m = (u > 0); sh = tuple(24 - c); u, X = (np.roll(q, sh, (0, 1, 2)) for q in (u, X)); m = u > 0; L, n = nd.label(m); z = nd.distance_transform_edt(L == 0, return_indices=True)[1]; k = L[tuple(z[:, 24, 24, 24])]; b = L == k
    x = np.argwhere(b).astype(float); g = x.mean(0); s = np.linalg.eigh(np.cov((x - g).T)); d = np.argwhere(np.ones_like(b)) - g; ax = s[1][:, 0]; zz = d @ ax; rr = np.sqrt(np.maximum((d ** 2).sum(1) - zz ** 2, 0)).reshape(b.shape); zz = zz.reshape(b.shape)
    pl = abs(zz) < .7; hole = (~b & pl & (rr < 9)); hl, _ = nd.label(np.pad(hole, 0)); a0 = (rr < 2.) & pl; F.append((4 * i, int(b.sum()), float(((u + 1.3) / 2)[b].sum()), float(u[b].max()), float(np.percentile(u[b], 50)), float(X[b].mean()), float(np.sqrt(s[0][-2:].sum()) * .6), float(np.sqrt(s[0][0]) * .6), float(u[a0].mean()), float(((~b) & a0).mean())))
F = np.array(F); np.savez_compressed(H / "analysis" / f"shape_{w}.npz", F=F, u=np.array([np.roll(o[0], tuple(24 - c), (0, 1, 2)) for o in O[50:]])); print("t cells soap u_max u_mid X R_rms half_thickness u_at_hole hole_open"); [print(*np.round(f, 3)) for f in F[::3]]
