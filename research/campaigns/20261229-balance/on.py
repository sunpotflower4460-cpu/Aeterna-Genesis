"""on.py : the one case of PLAN_on.json; rings.grow with the same steps, slab by slab on 4 threads. `test` compares the numbers with rings.grow"""
import json, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import scipy.fft as sf
import rings
old = rings.grow
def grow(c):
    n, h, dt = c["n"], c["h"], c["dt"]; g = np.random.default_rng(c["seed"]); q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None] ** 2
    A = .01 * (g.normal(size=(n,) * 3) + 1j * g.normal(size=(n,) * 3)); E = np.exp(dt * (1 - (1 + 1j * c["b"]) * k2)); e = round(c["every"] / dt); half = np.exp(dt / 2 * (1 - (1 + 1j * c["b"]) * k2)); S = [slice(i, i + n // 8) for i in range(0, n, n // 8)]
    with ThreadPoolExecutor(4) as ex, sf.set_workers(4):
        def react(s): a2 = abs(A[s]) ** 2; A[s] = A[s] * np.exp(-.5j * c["c"] * np.log1p(2 * dt * a2)) / np.sqrt(1 + 2 * dt * a2)
        def lin(X, M):
            F = sf.fftn(X); list(ex.map(lambda s: np.multiply(F[s], M[s], out=F[s]), S)); return sf.ifftn(F)
        A = lin(A, half)
        for i in range(1, round(c["T"] / dt) + 1):
            list(ex.map(react, S))
            if i % e == 0: B = lin(A, half); yield i * dt, B; A = lin(B, half)
            else: A = lin(A, E)
if __name__ == "__main__":
    P = json.loads((rings.H / sys.argv[1]).read_text())
    if len(sys.argv) > 2:
        c = dict(next(iter(P["cases"].values())), T=4); r = []
        for f in (old, grow):
            t = time.time()
            for _, A in f(c): pass
            r.append(A.copy()); print(f.__module__, round(time.time() - t, 1), "s")
        print("identical:", np.array_equal(*r)); sys.exit()
    rings.grow = grow; (rings.H / P["dir"]).mkdir(exist_ok=True); so = str(Path(tempfile.mkdtemp()) / "tracer.so"); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", str(rings.T / "tracer.c"), "-o", so, "-lm"], check=True)
    for k, c in P["cases"].items(): rings.say(rings.one((k, c, P["dir"], so)))
