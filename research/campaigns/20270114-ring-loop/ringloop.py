"""ringloop.py PLAN DIR JOBS [HOW MANY] : 20270112-push-edge/move.py unchanged; only the output folder is here, and a case may ask for finer chemistry steps: m = 4 (as before, .2), 2 (.1), 1 (.05). The run is never touched."""
import sys, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"20270112-push-edge")); import move; move.H=H; _g=move.grow
move.grow=lambda P,*a,**k:_g(P,*a,m=int(P.get("m",4)),**k)
if __name__=="__main__":
    Q=json.loads((H/sys.argv[1]).read_text())["cases"]; d=sys.argv[2]; (H/d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(move.one,[(k,c,d) for k,c in Q.items() if not (H/d/f"{k}.json").exists()][:int(sys.argv[4]) if len(sys.argv)>4 else None]): move.show(r); sys.stdout.flush()
