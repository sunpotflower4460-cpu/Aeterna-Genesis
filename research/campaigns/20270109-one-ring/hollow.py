"""hollow.py : post-hoc. Is the big 'ball' hollow? water pieces that the soap shuts off from the outside water, in every kept film; size of the shut-in water, and food/soap there cannot be read from these films (soap only)"""
import numpy as np
from pathlib import Path
from where import bodies
from scipy import ndimage as nd
H = Path(__file__).resolve().parent
for f in sorted((H / "evidence").glob("*.npz")):
    s = np.load(f)["soap"]; o = []
    for k in range(len(s)):
        l, n = nd.label(np.pad(~(s[k] > 100), 0)); p = np.arange(n + 1)
        def r(i):
            while p[i] != i: i = p[i]
            return i
        for ax in range(3):
            a, b = np.take(l, 0, ax), np.take(l, -1, ax)
            for i, j in set(zip(a[(a > 0) & (b > 0)], b[(a > 0) & (b > 0)])): p[max(r(i), r(j))] = min(r(i), r(j))
        c = np.bincount(np.array([r(i) for i in range(n + 1)])[l][l > 0]) if n else [0]; o.append(sorted(int(x) for x in c if x)[:-1])
    print(f.stem, "shut-in water by film (t 400, 500, ...):", o, "| largest body", bodies(s[0] > 100)[0][0], "->", bodies(s[-1] > 100)[0][0])
