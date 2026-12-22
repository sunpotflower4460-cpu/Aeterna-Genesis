"""Instrument checks on synthetic fields and curves; no study run is used. python verify.py SOLVER"""
import subprocess, sys, tempfile
import numpy as np
import common, lineage

def rings(shape, rs):
    x = np.stack(np.meshgrid(*[np.arange(n) + 0.0 for n in shape], indexing="ij"))
    psi = np.ones(shape, complex)
    for (cx, cy, cz), R in rs:
        rho = np.hypot(x[0] - cx, x[1] - cy) - R
        z = x[2] - cz
        a = np.hypot(rho, z); b = np.hypot(rho + 2 * R, z)
        psi = psi * np.exp(1j * (np.arctan2(z, rho) - np.arctan2(z, rho + 2 * R))) * a / np.sqrt(a * a + 2)
    return psi

def shot(psi, W=0, g=.2, T=0, every=2, closed=1, h=1):
    d = tempfile.mkdtemp()
    psi.astype(complex).tofile(d + "/i")
    subprocess.run([sys.argv[1], d + "/i", d + "/o", *map(str, psi.shape), *map(str, (.05, g, W, 1e9, 1, T, every, closed, 0, h))], check=True)
    return common.read_lines(d + "/o.lines"), np.genfromtxt(d + "/o.csv", delimiter=",", names=True)

ok = lambda n, c, *x: (print("PASS" if c else "FAIL", n, *x), c)[1]
res = []
S = (48, 48, 48)
fr, _ = shot(rings(S, [((23.6, 23.6, 23.3), 9)]))
c = lineage.frame(fr[0][2])
res.append(ok("one ring", len(c) == 1 and c[0]["ring"] and abs(c[0]["L"] / (18 * np.pi) - 1) < .1, [round(k["L"], 1) for k in c]))
fr, _ = shot(np.roll(rings(S, [((23.6, 23.6, 23.3), 9)]), (24, 24, 24), (0, 1, 2)))
c2 = lineage.frame(fr[0][2])
res.append(ok("ring across the seam", len(c2) == 1 and c2[0]["ring"] and abs(c2[0]["L"] - c[0]["L"]) < 1))
fr, _ = shot(common.pair(S, 16, 0, 0))
c = lineage.frame(fr[0][2])
res.append(ok("two through lines, no ring", [k["kind"] for k in c] == ["through"] * 2))
# energy budget without wind and friction, and a ring shrinks without wind / a big one grows in wind along its motion
fr, E = shot(rings(S, [((23.6, 23.6, 23.3), 9)]), g=0, T=40)
res.append(ok("energy kept without friction", abs(E["E"][-1] / E["E"][0] - 1) < 2e-3, E["E"][[0, -1]]))
L = [[k["L"] for k in lineage.frame(l)] for W in (0, .7, -.7) for _, _, l in [shot(rings(S, [((23.6, 23.6, 23.3), 9)]), W=W, T=40)[0][-1]]]
res.append(ok("ring: no wind shrinks, one wind direction grows it, the other shrinks it", sum(L[0]) < 55 and max(sum(L[1]), sum(L[2])) > 60 and min(sum(L[1]), sum(L[2])) < 50, L))
# synthetic genealogy: A -> A + B (split), B grows and splits; and a contact
def circ(x, R, n=None):
    a = np.linspace(0, 2 * np.pi, int(R * 9), endpoint=False)
    return (np.stack([x + R * np.cos(a), 30 + R * np.sin(a), 30 + 0 * a], 1).astype("f4"), 1, (0, 0, 0))
f = [[circ(25, 8)], [circ(21, 4), circ(29.5, 4)], [circ(20, 4), circ(31, 5)], [circ(18, 4), circ(32, 7)], [circ(16, 4), circ(28.5, 3.5), circ(36, 3.5)]]
a = lineage.analyse([(2.0 * i, 0, x) for i, x in enumerate(f)], (64, 64, 64))
res.append(ok("one full turn found", sum(c[-1] for c in a["cycles"]) == 1 and len(a["cycles"]) == 4, a["cycles"]))
sys.exit(not all(res))
