"""Extra checks on the one candidate that lived on (soap). Same law and stepping as spectral.py, plus: start from a saved state, save the state, poke.
follow.py OUT N h T every START [poke seed]     START: 'seed:224302' or a saved .npy (resampled to N if needed)"""
import sys
import numpy as np
from scipy.fft import rfftn, irfftn
out, n, h, T, every, start, *pk = sys.argv[1:]; n, h, T, every = int(n), float(h), float(T), float(every); dt = .05 * min(1, (h / .6) ** 2); mean, e1, e2, ti = -.75, 2., 2., .3
if start.startswith("seed:"): rng = np.random.default_rng(int(start[5:])); u = .01 * rng.normal(size=(n,) * 3); u += mean - u.mean()
else:
    u = np.load(start); m = len(u)
    if m != n:                                                             # finer grid, same picture (Fourier)
        A = np.fft.fftshift(np.fft.fftn(u)); B = np.zeros((n,) * 3, complex); c = (n - m) // 2; B[c:c + m, c:c + m, c:c + m] = A; u = np.fft.ifftn(np.fft.ifftshift(B)).real * (n / m) ** 3
if pk: r = np.random.default_rng(int(pk[1])).normal(size=(n,) * 3); u = u + float(pk[0]) * (r - r.mean())
k = 2 * np.pi * np.fft.fftfreq(n, h); kz = 2 * np.pi * np.fft.rfftfreq(n, h); k2 = k[:, None, None] ** 2 + k[None, :, None] ** 2 + kz ** 2
ft, bt = rfftn, lambda f: irfftn(f, (n,) * 3); U = ft(u); fc = open(out + ".core", "wb"); fe = open(out + ".csv", "w"); fe.write("t,energy,mean,max\n"); S = k2 * (k2 * k2 + 4 * k2 + 6)
for s in range(round(T / dt) + 1):
    W1, W2 = u ** 3 - u + ti * (1 - u * u), 3 * u * u - 1 - 2 * ti * u; w = bt(-k2 * U) - W1
    if s % round(every / dt) == 0:
        W = (u * u - 1) ** 2 / 4 + ti * (u - u ** 3 / 3); g2 = -(u * bt(-k2 * U)).mean(); E = (w * w).mean() / 2 - e1 / 2 * g2 - e2 * W.mean()
        if not np.isfinite(E): sys.exit("nonfinite")
        fc.write(np.clip(100 * (u + 1), 0, 255).astype("u1").tobytes()); fc.flush(); fe.write(f"{s * dt:g},{E:.10g},{u.mean():.8g},{u.max():.6g}\n"); fe.flush()
    mu = bt(-k2 * ft(w)) - W2 * w + e1 * bt(-k2 * U) - e2 * W1; U = (U * (1 + dt * S) - dt * k2 * ft(mu)) / (1 + dt * S); u = bt(U)
np.save(out + ".npy", u)
