"""python analyze.py DIR -> analysis/results.json.  'free' = before any piece has run through the periodic box."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
T3 = lambda v: any(a == b == c == 1 for a, b, c in zip(v["handles"], v["handles"][1:], v["handles"][2:]))


def row(r, k=""):
    P, T = r["pieces" + k], r["tree" + k]
    touch = next((i for i, f in enumerate(P) if any(x[2] == -9 for x in f)), len(P))
    div = [v for v in T if v["fate"] == "divide" and v["end"] < touch]
    tori = [sum(x[2] == 1 for x in f) for f in P[:touch]]
    hold = lambda n: any(min(tori[i:i + 3]) >= n for i in range(len(tori) - 2))
    N2 = r["N2"]
    return dict(case=r["case"], first_touch=4 * touch if touch < len(P) else None, torus=hold(1), two_tori=hold(2), first_torus=next((4 * i for i, n in enumerate(tori) if n), None),
                divisions=len(div), first_division=min((4 * v["end"] for v in div), default=None),
                torus_divides=sum(1 for v in div if 1 in v["handles"][-3:] and T3(v)), pieces_at_touch=[(x[1], x[2]) for x in P[min(touch, len(P)) - 1]],
                amount=[round(N2[i]) for i in (0, 25, 50, -1)])


R = {p.stem: json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json"))}
A = {}
for n, r in R.items():
    if r["returncode"] == 0 and "tree" in r:
        A.setdefault(n.rsplit("-s", 1)[0], []).append(row(r))
c = lambda a, f: [sum(bool(f(r)) for r in A.get(a, [])), len(A.get(a, []))]
P = dict(F1={a: c(a, lambda r: r["torus"]) for a in A}, F2={a: c(a, lambda r: r["divisions"]) for a in A}, F3={a: c(a, lambda r: r["two_tori"]) for a in A},
         F4={a: c(a, lambda r: r["torus_divides"]) for a in A}, F5=dict(grew=c("fed30", lambda r: r["amount"][-1] > 2 * r["amount"][0]), shrank_after_stop=c("stop", lambda r: r["amount"][-1] < r["amount"][2])),
         F6=c("calm30", lambda r: r["amount"][-1] > 2 * r["amount"][0] and not r["torus"] and not r["divisions"]))
hit = dict(F1=P["F1"].get("fed30", [0])[0] >= 3, F2=P["F2"].get("fed30", [0])[0] >= 3, F3=P["F3"].get("fed30", [0])[0] >= 3 and P["F3"].get("none", [9])[0] <= 1,
           F4=P["F4"].get("fed30", [9])[0] <= 1, F5=P["F5"]["grew"][0] == 4 and P["F5"]["shrank_after_stop"][0] == 4, F6=P["F6"] == [2, 2])
(HERE / "analysis").mkdir(exist_ok=True)
(HERE / "analysis/results.json").write_text(json.dumps(dict(predictions=P, hit=hit, runs=A, threshold05=[row(r, "05") for r in R.values() if "tree05" in r], flat2d={n: r["pieces2d"][::10] for n, r in R.items() if "pieces2d" in r}), indent=1))
if __name__ == "__main__":
    for k in P: print(k, "HIT" if hit[k] else "MISS", P[k])
    for v in A.values():
        for r in v: print(r)
    print("threshold 0.5")
    for r in R.values():
        if "tree05" in r: print(row(r, "05"))
    for n, r in R.items():
        if "pieces2d" in r: print(n, r["pieces2d"][::10], [round(x) for x in r["N2"][::20]])
