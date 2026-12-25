"""uniform.py : the even white as four numbers X, Y, A, B (same law as flow2.py, no space). Period and growth of the small swing about the steady state; and the counting rule for beats tried on known curves."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
from scipy.signal import find_peaks
def law(z, t_, B0, r=1., a=1., tau=.2, inside=False):
    X, Y, A, B = z; k = tau * t_; ro = r * max(1 - t_, 0); return np.array([k * (A - B * X - X + X * X * Y), k * (B * X - X * X * Y), -k * A + ro * (a - A), -k * B * X + ro * (B0 - B)])
def small(t_, B0):
    s = fsolve(lambda z: law(z, t_, B0) / (.2 * t_), [1, B0, 1, B0]); e = 1e-6; J = np.array([(law(s + e * v, t_, B0) - law(s - e * v, t_, B0)) / (2 * e) for v in np.eye(4)]).T; w = np.linalg.eigvals(J); w = w[np.abs(w.imag) > 1e-9]; w = w[np.argmax(w.real)] if len(w) else np.nan; return s, w
def beats(y, ev=4., least=3):
    """the rule: peaks standing out by >= 10 % of the mean; >= 3 of them; the last at least .7 of the first"""
    y = np.asarray(y, float); p, q = find_peaks(np.r_[y.min(), y, y.min()], prominence=.1 * y.mean()); ok = (p > 1) & (p < len(y)); p, h = p[ok] - 1, q["prominences"][ok]; return dict(n=int(len(p)), at=(p * ev).tolist(), height=[round(float(x / y.mean()), 3) for x in h], beats=bool(len(p) >= least and h[-1] >= .7 * h[0]))
if __name__ == "__main__":
    for t_ in (.04,):
        for B0 in (1.3, 1.5, 1.7, 1.9, 2., 2.1, 3.2): s, w = small(t_, B0); print("even white, soap share .04, B0", B0, "steady", s.round(3), "small swing: period %.0f, grows by %.5f per time (time to halve or double %.0f)" % (2 * np.pi / abs(w.imag), w.real, abs(np.log(2) / w.real)))
    for B0 in (1.9, 2.1, 2.2, 3.2):
        S = solve_ivp(lambda t, z: law(z, .04, B0), (0, 12000), [1.1, B0, 1, B0], t_eval=np.arange(0, 12000, 4), rtol=1e-8, atol=1e-10).y[0]; print("four numbers, X pushed by 10 % at the start, B0", B0, "t 3000-8000:", beats(S[750:2000]))
    t = np.arange(0, 400, 4.); print("rule on known curves: steady swing", beats(1 + .2 * np.sin(t / 13))["beats"], "| dying swing", beats(1 + .2 * np.exp(-t / 150) * np.sin(t / 13))["beats"], "| 5 % swing", beats(1 + .04 * np.sin(t / 13))["beats"], "| two beats only", beats(1 + .2 * np.sin(t / 32))["beats"], "| slow drift", beats(1 + t / 400)["beats"])
