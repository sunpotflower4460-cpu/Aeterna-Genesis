"""even.py : the even white of living.py as five numbers X, Y, A, B (soap share t_ held; c does not act back on X). Does it beat? Steady point, growth of the small swing, and a run from a 50 % push."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
def law(z, t_, B0, r, kp, a=1., tau=.2): X, Y, A, B = z; k = tau * t_; ro = r * max(1 - t_, 0); return np.array([k * (A - B * X - X + X * X * Y) - kp * t_ * X, k * (B * X - X * X * Y), -k * A + ro * (a - A), -k * B * X + ro * (B0 - B)])
def small(t_, B0, r, kp): s = fsolve(lambda z: law(z, t_, B0, r, kp) / (.2 * t_), [1, B0, 1, B0]); J = np.array([(law(s + 1e-6 * v, t_, B0, r, kp) - law(s - 1e-6 * v, t_, B0, r, kp)) / 2e-6 for v in np.eye(4)]).T; w = np.linalg.eigvals(J); w = w[np.abs(w.imag) > 1e-9]; return s, w[np.argmax(w.real)]
if __name__ == "__main__":
    for t_ in (.02, .04, .08):
        for B0 in (1.6, 1.9, 2.1):
            s, w = small(t_, B0, .2, .009); y = solve_ivp(lambda t, z: law(z, t_, B0, .2, .009), (0, 40000), [1.5 * s[0], *s[1:]], t_eval=np.arange(0, 40000, 8), rtol=1e-8, atol=1e-10).y[0]; print("soap share", t_, "B", B0, "period %.0f" % (2 * np.pi / abs(w.imag)), "swing grows" if w.real > 0 else "swing dies", "%.5f per time" % w.real, "| last quarter swing %.3f" % (np.ptp(y[3750:]) / y[3750:].mean()))
