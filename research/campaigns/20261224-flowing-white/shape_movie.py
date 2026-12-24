"""shape_movie.py : the thin white 225707 once more (untouched), soap and flow round the ring that is still there at t=800, for the picture -> analysis/ring.npz"""
import numpy as np
from go import *
P = {**LAW, **json.loads((H / "PLAN.json").read_text())["cases"]["thin-225707"]}; O = grow(P, P["seed"], 280, react=True, ti=P["ti"]); s = np.array([24 - 42, 24 - 40, 24 - 35]); (H / "analysis").mkdir(exist_ok=True)
np.savez_compressed(H / "analysis" / "ring.npz", u=np.array([np.roll(o[0], s, (0, 1, 2))[4:44, 4:44, 4:44] for o in O[25:]]).astype(np.int16), v=np.array([np.roll(o[6], s, (1, 2, 3))[:, 4:44, 4:44, 4:44] for o in O[25:]]).astype(np.float16))
