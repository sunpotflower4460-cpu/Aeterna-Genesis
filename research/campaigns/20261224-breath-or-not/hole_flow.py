"""hole_flow.py : NOT REGISTERED (after budget.py) -> hole_flow.json. How dense is the heat in the hole, in the soap, outside? And does soap go through the hole along the axis, straight across it from one side of the ring to the other, or to and from its middle?  J = -grad g."""
import json
import numpy as np
from budget import *
res = {}
for k, (b, react) in CASES.items():
    z = np.load(f"{DIR}/full-{k}.npz"); P = {**LAW, "b": b, "chi": 1.5 * b}; u, X, Y = [z[q].astype(float)[:88:2] for q in "uXY"]; J = []
    for a in range(len(u)): _, _, _, _, _, _, mu = terms(u[a], X[a], Y[a], P); G = rfftn(mu - b * X[a]) * (K2 < 9); J.append([-bt(d * G) for d in NY])
    J = np.array(J, "f4"); q = (J ** 2).sum(1).mean(0); I = np.indices((n,) * 3).reshape(3, -1).T
    for r in json.loads((H / "flow.json").read_text())[k]["rings"]:
        at = np.array(r["at"]); v = (I - at + 24) % 48 - 24; near = np.linalg.norm(v, axis=1) < 13; w = np.maximum(u.mean(0).ravel()[near] + .5, 0); ax = np.linalg.svd(v[near] * np.sqrt(w)[:, None], full_matrices=False)[2]; c = v @ ax.T; rh = np.hypot(c[:, 0], c[:, 1]); um = u.mean(0).ravel()
        hole = (rh < 2) & (abs(c[:, 2]) < 2); tube = near & (um > 0); shell = (rh < 14) & (abs(c[:, 2]) < 6) & (um < 0) & (rh > 11); Q = q.ravel(); Jz = np.einsum("tdi,d->ti", J.reshape(len(J), 3, -1)[:, :, hole], ax[2]).mean(1); Jh = J.reshape(len(J), 3, -1)[:, :, hole]; mv = Jh.mean(2); mv = mv - np.outer(mv @ ax[2], ax[2]); ac = float((mv ** 2).sum(1).mean() / Q[hole].mean()); e = c[hole][:, :2] / np.maximum(rh[hole], 1e-9)[:, None]; rad = np.einsum("tdi,di->ti", Jh, (e @ ax[:2]).T); rs = float(((rad - 0) ** 2).mean() / Q[hole].mean()); inn = rad.mean(1); al = ((np.einsum("tdi,d->ti", J.reshape(len(J), 3, -1)[:, :, hole], ax[2]) ** 2).mean() / Q[hole].mean())
        o = dict(at=r["at"], hole=Q[hole].mean(), tube=Q[tube].mean(), outside=Q[shell].mean(), box=Q.mean(), along_axis_share=al, across_share=ac, inward_out_rms=float(np.sqrt((inn ** 2).mean())), across_rms=float(np.sqrt((mv ** 2).sum(1).mean())),  through_mean=Jz.mean(), through_rms=np.sqrt((Jz ** 2).mean()), through_max=Jz.max(), through_min=Jz.min(), u_in_hole=um[hole].mean()); o = {a: (x if a == "at" else float(x)) for a, x in o.items()}; o["Jz"] = Jz.tolist(); res.setdefault(k, []).append(o)
        print(k, r["at"], "heat density / box mean: hole %.2f tube %.2f outside %.2f" % (o["hole"] / o["box"], o["tube"] / o["box"], o["outside"] / o["box"]), "| straight across %.2f, along axis %.2f | rms: across %.4f, to/from the middle %.4f | through: mean %.4f rms %.4f min %.4f max %.4f" % (ac, al, o["across_rms"], o["inward_out_rms"], o["through_mean"], o["through_rms"], o["through_min"], o["through_max"]), "u hole %.2f" % o["u_in_hole"])
(H / "hole_flow.json").write_text(json.dumps(res))
