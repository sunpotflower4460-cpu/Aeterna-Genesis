"""reach.py : the food A obeys  0 = -tau th A + DF lap A + r (1 - th)+ (a - A) : X is not in it. So A inside is set by the soap ALONE, before any beat. Check: solve that line for the recorded soap and compare with the recorded A. Only reads records."""
import sys, json, numpy as np
from pathlib import Path
from scipy.sparse.linalg import cg, LinearOperator
from scipy.fft import rfftn, irfftn
H = Path(__file__).resolve().parent
def solve(t, p, n=48, h=.6):
    k = 2 * np.pi * np.fft.fftfreq(n, h); g = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(x * x for x in g); c = p["tau"] * t + p["r"] * np.maximum(1 - t, 0); D = p["DF"]; N = n ** 3
    op = LinearOperator((N, N), lambda v: (c * v.reshape(t.shape) + D * irfftn(k2 * rfftn(v.reshape(t.shape)), t.shape)).ravel(), dtype=float); pre = LinearOperator((N, N), lambda v: irfftn(rfftn(v.reshape(t.shape)) / (c.mean() + D * k2), t.shape).ravel(), dtype=float)
    x, info = cg(op, (p["r"] * np.maximum(1 - t, 0) * p["a"]).ravel(), rtol=1e-8, M=pre, maxiter=2000); return x.reshape(t.shape)
if __name__ == "__main__":
    for f in sorted((H / sys.argv[1]).glob("*.npz")):
        Z = np.load(f); p = json.loads(f.with_suffix(".json").read_text())["params"]; t = Z["th"].astype(float); A = solve(t, p); m = t > .5; print(f.stem, "A inside: recorded %.5f, from the soap alone %.5f, rms difference anywhere %.5f (spread %.3f)" % (Z["A"][m].mean(), A[m].mean(), np.sqrt(((A - Z["A"]) ** 2).mean()), Z["A"].std()))
