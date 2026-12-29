"""go.py JOBS : PLAN.json -> evidence/ (skips what is done)"""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261225-flow-food"))
import importlib.util; q = importlib.util.spec_from_file_location("ffgo", H.parent / "20261225-flow-food" / "go.py"); g = importlib.util.module_from_spec(q); sys.modules["ffgo"] = g; q.loader.exec_module(g)
if __name__ == "__main__": g.go(json.loads((H / "PLAN.json").read_text())["cases"], str(H / "evidence"), int(sys.argv[1]))
