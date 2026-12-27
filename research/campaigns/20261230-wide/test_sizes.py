"""one process reading boxes of changing size gives the same bytes as a fresh old tracer"""
import ctypes, subprocess, sys, tempfile, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; w = tempfile.mkdtemp(); g = np.random.default_rng(1)
def lib(f, k): subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", str(f), "-o", f"{w}/{k}.so", "-lm"], check=True); L = ctypes.CDLL(f"{w}/{k}.so"); L.trace.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double]; return L
N = lib(H / "tracer.c", "new")
for j, n in enumerate((128, 192, 128, 64, 192)):
    q = 2 * np.pi * np.fft.fftfreq(n); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2; A = np.ascontiguousarray(np.fft.ifftn(np.fft.fftn(g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3)) * np.exp(-4.5 * k2)))
    O = lib(H.parent / "20261228-taiji-ring" / "tracer.c", f"old{j}"); a = O.trace(A.ctypes.data, n, f"{w}/o".encode(), 1.); b = N.trace(A.ctypes.data, n, f"{w}/n".encode(), 1.); print(n, a, b, "same:", open(f"{w}/o", "rb").read() == open(f"{w}/n", "rb").read())
