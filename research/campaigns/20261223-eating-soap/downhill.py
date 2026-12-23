"""downhill.py : the fed law written another way. Making and falling apart in balance, kd (mean - u), is exactly the flow down
  E2 = soap energy + (kd/2) mean |grad phi|^2,  lap phi = mean - u     (soap that neither eats nor decays, but pushes itself away at a distance, as charged matter does)
so E2 may only fall, and a lasting beat is impossible in this law. Checked here on the numbers: E2 along a fed box."""
import json, sys
import numpy as np
from scipy.fft import rfftn, irfftn
import eat
n, h, kd = 48, .6, .01; k = 2 * np.pi * np.fft.fftfreq(n, h); a = np.meshgrid(k, k, 2 * np.pi * np.fft.rfftfreq(n, h), indexing="ij"); k2 = sum(q * q for q in a); k2[0, 0, 0] = np.inf; far = []; med = np.median
rng = np.random.default_rng(0); v = rng.normal(size=(n,) * 3); v -= v.mean(); V = rfftn(v); g = irfftn(-np.where(np.isinf(k2), 0, k2) * (kd * V / k2), v.shape); print("two forms of the law differ by", float(abs(g + kd * v).max()))
def spy(u, *x, **y):
    d = u - u.mean(); far.append(kd / 2 * float((d * irfftn(rfftn(d) / k2, u.shape)).mean())); return med(u, *x, **y)
eat.np.median = spy; F, E = eat.grow(sys.argv[1], "fed", -.9, kd, .03, 200, 1, 224609); e = np.array([x[5] for x in E]); t = e + far; up = np.diff(t)
r = dict(first=float(t[0]), last=float(t[-1]), rises=int((up > 0).sum()), largest_rise=float(up.max()), largest_fall=float(up.min()), soap_energy_alone_rises=int((np.diff(e) > 0).sum()), food_range=float(np.ptp([x[2] for x in E]))); print(r); json.dump(r, open("downhill.json", "w"))
