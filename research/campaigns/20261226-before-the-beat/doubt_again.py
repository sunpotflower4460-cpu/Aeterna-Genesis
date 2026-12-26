"""doubt_again.py : not registered. P3 and M4 with other limits for 'lost', and with joined rings left out -> analysis/doubt_again.txt"""
import json
import numpy as np
from holes import life
from phase import H
F = lambda k: [x for x in json.loads((H / "again" / f"{k}.json").read_text())["follow"]]
for n, a, b, S in (("P3 hungry now - avg", "hungry_now", "hungry_avg", range(226001, 226007)), ("M4 beat - quiet", "edgebeat", "edgequiet", range(225901, 225907))):
    for stay in (4, 40, 100, 200, 300):
        for j in (False, True):
            m = lambda q, s: [life(x, 1400, stay=stay)[0] for x in F(f"{q}-{s}") if not (j and life(x, 1400)[1] == "joined")]; d = [float(np.median(m(a, s)) - np.median(m(b, s))) for s in S]; c = [(sum(t < 1400 for s in S for t in m(q, s)), sum(len(m(q, s)) for s in S)) for q in (a, b)]
            print(n, "| shut >=", stay, "| joined left out" if j else "|", d, "median", np.median(d), "| lost by 1400:", c)
