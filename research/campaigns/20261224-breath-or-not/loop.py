"""loop.py : NOT REGISTERED -> loop.json. Hole: 48 rays from the middle of the ring at the height of the tube, first and last place where u = 0 (the soap's edge), mean over the rays, every 4. Work of the beat only. compare.py's work also holds the slow settling of a ring (a still ring gave -0.8..2.6), so here every place's X and u are detrended (2nd order) and only the piece's own beat is kept: X = Re(x e^iwt), u = Re(v e^iwt), energy given to the soap per beat = b * loop integral of X du = -pi b sum Im(conj(x) v)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import binary_dilation, map_coordinates
import compare
from compare import run, LAW, H
def hole(U, m, at):
    v = (np.argwhere(m) - np.array(at) + 24) % 48 - 24.; ax = np.linalg.svd(v - v.mean(0), full_matrices=False)[2]; q = v @ ax.T; A = np.arctan2(q[:, 1], q[:, 0]); r = np.arange(0, 20, .1); P = []
    for a in np.arange(48) * 2 * np.pi / 48: k = abs(np.angle(np.exp(1j * (A - a)))) < .25; z = q[k, 2].mean(); P.append((np.outer(r * np.cos(a), ax[0]) + np.outer(r * np.sin(a), ax[1]) + z * ax[2] + np.array(at)) % 48)
    P = np.array(P); I, E = [], []
    for u in U:
        w = map_coordinates(np.pad(u, 2, mode="wrap"), P.reshape(-1, 3).T + 2, order=1).reshape(48, -1); i = []; e = []
        for y in w:
            c = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
            if not len(c) or y[0] >= 0: continue
            c = c[0]; d = np.where((y[c + 1:-1] >= 0) & (y[c + 2:] < 0))[0]
            if len(d): d = d[0] + c + 1; i.append(r[c] - .1 * y[c] / (y[c + 1] - y[c])); e.append(r[d] + .1 * y[d] / (y[d] - y[d + 1]))
        I.append(round(float(np.mean(i)), 4) if len(i) == 48 else None); E.append(round(float(np.mean(e)), 4) if len(i) == 48 else None)
    return I, E
def one(a):
    b, react, s = a; P = {**LAW, "b": b, "chi": 1.5 * b, "hseed": 1}; O = run.rhythm.grow(P, s, 400, n=48, react=react)[-51:]; U = np.array([o[0] for o in O], np.float32) / 100 - 1; X = np.array([o[1] for o in O]); L = json.loads((H / "pilots" / (f"b{abs(b)}-{s}.json" if react else f"still-{s}.json")).read_text())["rings"]; t = np.arange(51) * 4.; h = np.hanning(51); V = np.vander(t / 200, 3); Q = np.eye(51) - V @ np.linalg.pinv(V); res = []
    from pilotr import tori, donut
    pieces = [q["mask"] for q in tori.shape.report(O[-1][0] > 100, 20) if int(q["handles"]) == 1]
    for x in L:
        m = min(pieces, key=lambda m: np.linalg.norm((np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi - x["at"] + 24) % 48 - 24)); g = binary_dilation(np.pad(m, 3, mode="wrap"), iterations=3)[3:-3, 3:-3, 3:-3]; w0 = 2 * np.pi / (x["beat"]["period"] if react else 43.3); e = np.exp(-1j * w0 * t) * h * 2 / h.sum() @ Q; cx, cu = e @ X[:, g], e @ U[:, g]; M = np.maximum(U[-44:][:, g] + .5, 0).sum(1).mean()
        w = -np.pi * b * float((np.conj(cx) * cu).imag.sum()) / M * 1e3; full = np.pi * abs(b) * float((abs(cx) * abs(cu)).sum()) / M * 1e3; ho, ou = hole(U, m, x["at"]); res.append(dict(seed=s, C=x["beat"]["C"], amount=np.maximum(U[:, g] + .5, 0).sum(1).round(2).tolist(), hole=ho, outer=ou, work=round(float(w), 4), share_of_most=round(float(w / max(full, 1e-12)), 3)))
    return f"b{abs(b)}-{s}" if react else f"still-{s}", res
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: o = dict(ex.map(one, [(b, k, s) for s in (225104, 225101) for b, k in ((-.2, True), (-.1, True), (-.025, True), (-.1, False))]))
    for k, v in o.items(): print(k, "median", np.median([x["work"] for x in v]), [(x["work"], x["share_of_most"], x["hole"][0], x["hole"][-1]) for x in v])
    (H / "loop.json").write_text(json.dumps(o, indent=1))
