"""One of the whites of PLAN_phase (g0 3.5, d .3, seed 226306) once more, untouched: phase-turn points and light at six times, and light in/out (book), for the picture and M4 -> analysis/line-ring.npz"""
from phase import *
P = {**LAW, "S0": 0., "g0": 3.5, "d": .3}; b = []; W = (28, 72, 160, 240, 320, 400); k = [0]; T_, I_, A_ = [], [], []
def keep(E, G, Q):
    t = k[0]; k[0] += EV
    if t in W: T_.append(turns(np.angle(E))); I_.append((np.abs(E) ** 2).astype("f2")); A_.append(np.angle(E).astype("f2"))
    return 0
grow(P, 226306, 600, n=64, L=48., every=EV, keep=keep, book=b); b = np.array(b); q = b[b[:, 0] >= 400]; print("light in/out, 400-600:", q[:, 4].mean() / q[:, 5].mean(), "renewal time", q[:, 1].mean() / q[:, 5].mean()); (H / "analysis").mkdir(exist_ok=True); np.savez_compressed(H / "analysis" / "line-ring.npz", t=W, line=np.packbits(np.array(T_)), I=np.array(I_), book=b[::10])
