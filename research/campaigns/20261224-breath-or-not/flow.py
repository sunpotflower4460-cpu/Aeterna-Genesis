"""flow.py : NOT REGISTERED (after budget.py; FULL_DIR as there) -> flow.json. Where and when does the energy go through a breathing ring?
heat = |grad g|^2 of g = mu - b X (waves longer than 2.1). Sides of the tube: hole side, outer side, top+bottom (90 degrees each). Two beats."""
import json
import numpy as np
from scipy.ndimage import binary_dilation
from budget import *
from pilotr import tori, donut
KL = K2 < 9; res = {}
for k, (b, react) in CASES.items():
    z = np.load(f"{DIR}/full-{k}.npz"); P = {**LAW, "b": b, "chi": 1.5 * b}; N = 88; u, X, Y = [z[q].astype(float)[:N + 1] for q in "uXY"]; A = {q: [] for q in ("es", "ex", "into", "hx", "heat", "g")}
    for a in range(N + 1):
        es, ex, _, _, i, _, mu = terms(u[a], X[a], Y[a], P); G = rfftn(mu - b * X[a]) * KL; p = b / P["chi"] * (np.log(X[a]) - P["chi"] * (1 + u[a])); T = P["D"] * (bt(-K2 * rfftn(X[a])) - P["chi"] * sum(bt(d * rfftn(X[a] * bt(d * rfftn(u[a])))) for d in NY))
        A["es"].append(es.sum()); A["ex"].append(ex.sum()); A["into"].append(i.sum() * react); A["hx"].append(-(p * T).sum()); A["heat"].append(sum(bt(d * G) ** 2 for d in NY)); A["g"].append(bt(G))
    heat, g = np.array(A["heat"]), np.array(A["g"]); mid = lambda v: (v[1:] + v[:-1]) / 2; w = b * mid(X) * np.diff(u, axis=0); tot = lambda v: float(mid(np.array(v)).sum())
    box = dict(work_on_soap=float(w.sum()), heat_soap=float(mid(heat).sum()), soap_energy=float(A["es"][-1] - A["es"][0]), reactions_in=tot(A["into"]), heat_X=tot(A["hx"]), X_energy=float(A["ex"][-1] - A["ex"][0])); print("\n" + k, {q: round(v, 3) for q, v in box.items()}, "soap account off by %.2f %%" % (100 * abs(box["work_on_soap"] - box["heat_soap"] - box["soap_energy"]) / max(box["heat_soap"], 1e-9))); R = []
    for q in tori.shape.report(u[-1] > 0, 20):
        m = q["mask"]
        if int(q["handles"]) != 1 or tori.wraps(m) or donut.ends(m) != 1: continue
        at = np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi; d = binary_dilation(np.pad(m, 3, mode="wrap"), iterations=3)[3:-3, 3:-3, 3:-3]; vm = (np.argwhere(m) - at + 24) % 48 - 24; ax = np.linalg.svd(vm - vm.mean(0), full_matrices=False)[2]; qm = vm @ ax.T; qd = ((np.argwhere(d) - at + 24) % 48 - 24) @ ax.T
        am, ad = np.arctan2(qm[:, 1], qm[:, 0]), np.arctan2(qd[:, 1], qd[:, 0]); bins = np.linspace(-np.pi, np.pi, 25); c = np.array([[np.hypot(*qm[s, :2].T).mean(), qm[s, 2].mean()] for s in (abs(np.angle(np.exp(1j * (am - x)))) < .25 for x in (bins[1:] + bins[:-1]) / 2)]); j = np.clip(np.digitize(ad, bins) - 1, 0, 23); th_ = np.degrees(np.arctan2(qd[:, 2] - c[j, 1], np.hypot(qd[:, 0], qd[:, 1]) - c[j, 0])); side = np.where(abs(th_) < 45, 0, np.where(abs(th_) > 135, 1, 2))
        S = np.maximum(u[:, d] + .5, 0); M = S.sum(1); H_ = heat[:, d].sum(1); core = m[d] & (u[:, d].min(0) > .2); gb = g[:, d][:, core].mean(1); dM = np.gradient(M - np.polyval(np.polyfit(np.arange(N + 1), M, 1), np.arange(N + 1))); swing = lambda v: (np.percentile(v, 97) - np.percentile(v, 3))
        se = [S[:, side == s].sum(1) for s in range(3)]; det = lambda v: v - np.polyval(np.polyfit(np.arange(N + 1), v, 1), np.arange(N + 1)); hs = [heat[:, d][:, side == s].sum() / heat[:, d].sum() for s in range(3)]
        R.append(dict(at=at.round(1).tolist(), soap=M.mean(), heat_per_beat=1e3 * mid(H_).sum() / 2 / M.mean(), work_per_beat=1e3 * w[:, d].sum() / 2 / M.mean(), share_of_box_heat=float(mid(H_).sum() / mid(heat).sum()), share_of_box_cells=float(d.mean()), heat_sides_outer_hole_ends=[float(x) for x in hs], cells_sides=[float((side == s).mean()) for s in range(3)], change_sides=[float(det(x).std() / det(M).std()) for x in se], heat_while_growing=float(H_[dM > 0].sum() / H_.sum()), time_growing=float((dM > 0).mean()), heat_peak_over_mean=float(H_.max() / H_.mean()), pressure_swing=float(swing(gb)), M=M.tolist(), heat=H_.tolist(), pressure=gb.tolist(), Xin=X[:, d][:, core].mean(1).tolist()))
        print("  ring", {a_: (np.round(v, 3).tolist() if isinstance(v, list) else round(float(v), 3)) for a_, v in R[-1].items() if a_ not in ("M", "heat", "pressure", "Xin")})
    res[k] = dict(box=box, rings=R)
(H / "flow.json").write_text(json.dumps(res))
