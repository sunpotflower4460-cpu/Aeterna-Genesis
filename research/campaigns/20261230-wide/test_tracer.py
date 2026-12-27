"""the fast line finder writes the same bytes as the old one: fields of the pilot state, noise, and a young white"""
import ctypes, glob, os, pickle, subprocess, sys, tempfile, time
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; w = tempfile.mkdtemp(); L = {}
for k, f in (("old", H.parent / "20261228-taiji-ring" / "tracer.c"), ("new", H / "tracer.c")): subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", str(f), "-o", f"{w}/{k}.so", "-lm"], check=True); L[k] = ctypes.CDLL(f"{w}/{k}.so"); L[k].trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]
g = np.random.default_rng(0); n = 128; q = 2 * np.pi * np.fft.fftfreq(n); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2; X = g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3); F = {f"noise smoothed {s}": np.fft.ifftn(np.fft.fftn(X) * np.exp(-s * s * k2 / 2)) for s in (0, 1, 3, 6)}
for p in sys.argv[1:]: F["state"] = pickle.load(open(p, "rb"))[1]
for k, A in F.items():
    A = np.ascontiguousarray(A, "c16"); t = []
    for l in ("old", "new"): s = time.time(); L[l].trace(A.ctypes.data, n, f"{w}/{l}".encode(), 1.); t.append(round(time.time() - s, 2))
    print(k, "same:", open(f"{w}/old", "rb").read() == open(f"{w}/new", "rb").read(), "bytes", os.path.getsize(f"{w}/new"), "seconds old, new", t)
