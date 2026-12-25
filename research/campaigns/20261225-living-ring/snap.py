"""snap.py : selfborn-225906 once more, only to look at it -> analysis/snap.npz (soap at t=0, 40, 200, 900, 1600)"""
import json, numpy as np
import importlib.util
q = importlib.util.spec_from_file_location("go_new", __file__.replace("snap.py", "go.py")); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); H, grow, LAW = m.H, m.grow, m.LAW
P = {**LAW, **json.loads((H / "PLAN2.json").read_text())["cases"]["selfborn-225906"]}
O = grow({**P, "eta": float(P["eta"])}, P["seed"], P["T"], n=48, h=.6, ti=P["ti"], budget=True, n0=48, react=True)
r = json.loads((H / "evidence2" / "selfborn-225906.json").read_text()); print("same soap cells as the record:", [int((o[0] > 100).sum()) for o in O] == r["box"]["cells"])
np.savez_compressed(H / "analysis" / "snap.npz", **{f"t{t}": O[t // 4][0].astype(np.uint8) for t in (0, 40, 200, 900, 1600)}); print("done")
