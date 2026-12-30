"""check.py : (1) M = 1 gives the old records again (push19-229401, soap and X of the first body, 400 to 480); (2) without chemistry, M = .25 at time 4t looks like M = 1 at t"""
import json, numpy as np
import go as g   # go.py puts the flow-food runner under this name (beat.track needs it)
from slow import grow; from pathlib import Path; H = Path(__file__).resolve().parent
P = {**g.LAW, "B": 1.9, "eta": np.inf, "DF": .1, "r": 1., "chi": -.3, "b": -.2, "seed": 229401}; O = grow(P, 229401, 480, ti=P["ti"], n0=48); a = g.beat.track(O); b = json.loads((H.parent / "20270106-no-beat/evidence/push19-229401.json").read_text())["tracks"]
n = len(a[0]["X"]); print("bodies", len(a), len(b), "| X same", all(x["X"] == y["X"][:n] for x, y in zip(a, b)), "soap same", all(x["soap"] == y["soap"][:n] for x, y in zip(a, b)), "records", n)
Q = {**P, "b": 0., "chi": 0.}; f = lambda M, T: np.array(grow({**Q, "M": M}, 1, T, n=24, ti=P["ti"], react=False)[-1][0], float) / 100
x, y = f(1., 60), f(.25, 240); print("no chemistry: soap difference rms %.4f (spread of the soap %.2f)" % (np.sqrt(((x - y) ** 2).mean()), x.std()))
