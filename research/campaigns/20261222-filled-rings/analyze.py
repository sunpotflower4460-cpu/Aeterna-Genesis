"""python analyze.py DIR -> analysis/results.json"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = {p.stem: json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json"))}
def row(r, key="tree"):
    T = r[key]; big = .25 * r["params"]["amount"]
    return dict(case=r["case"], torus=any(v["torus3"] and v["amount0"] >= big for v in T), divisions=sum(v["fate"] == "divide" for v in T),
                full_turns=sum(v["full_turn"] for v in T), generations=max(v["gen"] for v in T), pieces_end=len(r["pieces" + key[4:]][-1]),
                merges=sum(v["fate"] == "merge" for v in T), first_torus=min((4 * v["born"] + 4 * next(i for i, (a, b, c) in enumerate(zip(v["handles"], v["handles"][1:], v["handles"][2:])) if a == b == c == 1) for v in T if v["torus3"]), default=None),
                kept=r["energy"]["N2"][-1] / r["energy"]["N2"][0])
arms = {}
for n, r in R.items():
    if r["returncode"] == 0 and "tree" in r: arms.setdefault(n.rsplit("-s", 1)[0], []).append(row(r))
c = lambda a, f: (sum(bool(f(r)) for r in arms.get(a, [])), len(arms.get(a, [])))
T, D, F = (lambda r: r["torus"]), (lambda r: r["divisions"]), (lambda r: r["full_turns"])
P = dict(H1=dict(wind=c("wind", T), calm=c("calm", T)), H2=dict(wind=c("wind", D), calm=c("calm", D)), H3=dict(wind=c("wind", F)),
         H4=dict(stop=c("stop", D)), H5=dict(worst=max(abs(r["kept"] - 1) for v in arms.values() for r in v)))
P["H1"]["hit"] = c("wind", T)[0] >= 7 and c("calm", T)[0] == 0
P["H2"]["hit"] = c("wind", D)[0] >= 7 and c("calm", D)[0] == 0
P["H3"]["hit"] = c("wind", F)[0] >= 5
P["H4"]["hit"] = c("stop", D)[0] <= 2
P["H5"]["hit"] = P["H5"]["worst"] < 1e-3
P["thr05"] = [row(r, "tree05") for r in R.values() if "tree05" in r]
P["flat2d"] = [(n, r["pieces2d"][::10]) for n, r in R.items() if "pieces2d" in r]
(HERE / "analysis").mkdir(exist_ok=True); (HERE / "analysis/results.json").write_text(json.dumps(dict(predictions=P, runs=arms), indent=1))
for k in ("H1", "H2", "H3", "H4", "H5"): print(k, P[k])
for v in arms.values():
    for r in v: print(r)
print("thr 0.5"); [print(r) for r in P["thr05"]]; print(*P["flat2d"], sep="\n")
