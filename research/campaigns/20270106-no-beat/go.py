"""go.py PLAN DIR JOBS : cases -> DIR/ (skips what is done; the flow-food runner)"""
import importlib.util, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "20261225-flow-food"))
q = importlib.util.spec_from_file_location("ffgo", H.parent / "20261225-flow-food" / "go.py"); g = importlib.util.module_from_spec(q); sys.modules["ffgo"] = g; q.loader.exec_module(g)
if __name__ == "__main__": g.go(json.loads((H / sys.argv[1]).read_text())["cases"], str(H / sys.argv[2]), int(sys.argv[3]))
