import numpy as np
def chi(m):
    m = np.pad(m, 0); f = lambda *ax: _any(m, ax)
    def _any(q, ax):
        for a in ax: q = q | np.roll(q, 1, a)
        return int(q.sum())
    return f(0, 1, 2) - f(0, 1) - f(0, 2) - f(1, 2) + f(0) + f(1) + f(2) - int(m.sum())
