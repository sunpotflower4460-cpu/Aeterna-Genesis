"""swim1.py : the 1D laws that seemed to beat, on two grids. Smooth measures: stuff in soap = mean of max(u + .5, 0) ; how far the pattern has moved (phase of the box wave) ; A."""
import json, sys, glob, numpy as np, breath
from concurrent.futures import ProcessPoolExecutor
K = ("F", "g", "k", "b", "chi", "D", "Ds", "mean")
def one(a):
    r, i, n, dt = a; T = 1200
    import scipy.fft as sf
    rng = np.random.default_rng(i); base = rng.normal(size=48)
    old = np.random.default_rng
    class R:                                   # same start on both grids: the coarse noise, smoothly refined
        def __init__(s, x): s.x = x
        def normal(s, size): z = old(s.x).normal(size=48); return sf.irfft(sf.rfft(z), size[0]) * size[0] / 48
    np.random.default_rng = R
    try:
        with np.errstate(all="ignore"): L, O = breath.grow({k: [r[k]] for k in K}, [i], T, n=n, h=28.8 / n, dt=dt, dim=1, every=2)
    finally: np.random.default_rng = old
    u = np.array([x[0][0] / 100. - 1 for x in O]); y = np.maximum(u + .5, 0).mean(1); half = len(y) // 2; f = np.fft.rfft(u, axis=1); j = 1 + abs(f[half:, 1:6]).mean(0).argmax(); mv = np.ptp(np.unwrap(np.angle(f[half:, j]))) / 2 / np.pi * 28.8 / j
    return i, n, dict(soap=breath.lasting(y), A=breath.lasting(L[:, 1, 0]), top=breath.lasting(L[:, 4, 0]), moved=round(float(mv), 2))
if __name__ == "__main__":
    J = []
    for f in sorted(glob.glob(sys.argv[1] + "/scan1-*-away.json")):
        for i, r in enumerate(json.load(open(f))):
            if r["end"] == "beat" or r["soap"].get("yes"): J.append((r, i))
    with ProcessPoolExecutor(4) as ex:
        A = list(ex.map(one, [(r, i, *g) for r, i in J for g in ((48, .05), (96, .025))]))
    for q, (r, i) in enumerate(J):
        print({k: r[k] for k in K}); [print("   n", x[1], x[2]) for x in A[2 * q:2 * q + 2]]
