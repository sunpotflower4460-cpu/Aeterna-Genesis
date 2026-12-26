"""shape2.py : shape of the ring itself (shape.py kept the soap fields but looked at a ball: wrong unit of the place). Same fields, no new run -> analysis/ring_shape.txt, ring_shape.npz"""
import json, numpy as np
from scipy import ndimage as nd
from split import H
rec = {"both": json.loads((H.parent / "20261225-living-ring/evidence/edgebeat-225801.json").read_text()), "steady": json.loads((H / "pilots/make.json").read_text())}; out = {}; keep = {}
for w, r in rec.items():
    R = [x for x in r["tracks"] if x["kind"] == "ring"][0]; c = np.round(np.array(R["at"]) / .6).astype(int); U = np.load(H / "analysis" / f"shape_{w}.npz")["u"]; m = np.round(R["at"]).astype(int); U = np.array([np.roll(u, tuple(c - m), (0, 1, 2)) for u in U]); keep[w] = U; F = []; prev = None
    for i, u8 in enumerate(U):
        u = u8.astype(float) / 100 - 1; L, n = nd.label(u > 0)
        if prev is None: k = max((k for k in range(1, n + 1)), key=lambda k: -abs((L == k).sum() - R["soap"][0]))
        else: k = np.bincount(L[prev & (L > 0)], minlength=n + 1)[1:].argmax() + 1
        b = L == k; prev = b; x = np.argwhere(b).astype(float); g = x.mean(0); ax = np.linalg.eigh(np.cov((x - g).T))[1][:, 0]; d = np.argwhere(np.ones_like(b)) - g; z = d @ ax; q = np.sqrt(np.maximum((d ** 2).sum(1) - z ** 2, 0)); v = u.ravel()
        flat = abs(z) < .8; e = np.arange(0, 14, .5); pr = np.array([v[flat & (q >= a) & (q < a + 1)].mean() for a in e]); s = (e + .5) * .6; up = np.where(pr > 0)[0]; inn = np.interp(0, pr[max(up[0] - 1, 0):up[0] + 1], s[max(up[0] - 1, 0):up[0] + 1]) if up[0] else 0.; o_ = up[-1]; ou = s[o_] + (s[o_ + 1] - s[o_]) * pr[o_] / (pr[o_] - pr[o_ + 1])
        j = pr.argmax(); hh = np.arange(-8, 8.5, .5); ph = np.array([v[(abs(q - (e[j] + .5)) < 1) & (abs(z - a) < .5)].mean() for a in hh]); F.append((200 + 4 * i, b.sum(), R["soap"][i] if i < len(R["soap"]) else np.nan, R["X"][i] if i < len(R["X"]) else np.nan, inn, ou, (ph > 0).sum() * .3, pr.max(), pr[0]))
    out[w] = np.array(F)
for w, F in out.items(): print(w, "\nt  cells  cells_record  X  hole_radius  outer_radius  height  u_most  u_middle_of_hole"); [print(*np.round(f, 2)) for f in F[::3]]
np.savez_compressed(H / "analysis" / "ring_shape.npz", **out)
