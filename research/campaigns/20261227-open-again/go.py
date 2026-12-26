"""go.py FILE GROUP JOBS : whites of 20261226-before-the-beat (same code: split.py, holes.py), results kept here. SAVE=dir also keeps the fields u, X, A of every frame there (not in git)."""
import importlib.util, json, os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; B = HERE.parent / "20261226-before-the-beat"; sys.path.insert(0, str(B))
q = importlib.util.spec_from_file_location("go_beat", B / "go.py"); g = importlib.util.module_from_spec(q); sys.modules["go_beat"] = g; q.loader.exec_module(g); g.H = HERE; g0 = g.grow; S = os.environ.get("SAVE")
def grow(P, seed, T, **k):
    O = g0(P, seed, T, **k)
    if S: np.savez_compressed(Path(S) / (P["name"] + ".npz"), u=np.array([o[0] for o in O]), X=np.array([o[1] for o in O], "f2"), A=np.array([o[3] for o in O], "f2"))
    return O
g.grow = grow
if __name__ == "__main__": P = json.loads((HERE / sys.argv[1]).read_text()); g.go({k: {**c, "name": k} for k, c in P[sys.argv[2]].items()}, P["dir"], int(sys.argv[3]))
