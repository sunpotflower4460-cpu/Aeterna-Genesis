"""follow_go.py run JOBS | extra JOBS | read : PLAN_follow.json -> evidence/, result_follow.json"""
import json, sys
import numpy as np
from ways import H, box
from calibrate import pieces, wob
from follow import sets, test, mean_clock
PL = json.loads((H / "PLAN_follow.json").read_text()); P0, E0 = .488, .693
def case(w, s): return {**PL["base"], "seed": s, **(dict(b=0., chi=0.) if w == "nopush" else {})}
def kind(r):
    T = r["tracks"]; z = lambda x: np.mean(x["soap"]) if x["soap"] else x["cells"]; R = [z(x) for x in T if x["kind"] == "ring" and x["end"] == "kept"]
    if any(x["kind"] == "ball" and x["end"] == "kept" and z(x) >= 3000 for x in T): return "with"
    return "without" if R and not any(z(x) > 1.5 * np.mean(R) for x in T) else "neither"
def look(w, s):
    f = H / "evidence" / f"{w}-{s}.json"; r = json.loads(f.read_text()); b = box(r); o = dict(kind=kind(r), rings=b["rings"], small=b["small_balls"], beating=b["beating"], other=b["other"], size=b.get("size"), spacing=b.get("spacing"), difference=b.get("difference"), error=b.get("error")); q = sets(f)
    if q["small"]: o["wobble_small"] = round(float(np.median([wob(x) for x in q["small"]])), 3)
    if q["ring"]: o["wobble_ring"] = round(float(np.median([wob(x) for x in q["ring"]])), 3)
    if o["kind"] == "with":
        o["wobble_big"] = round(wob(q["big"]), 3); o["big_spacing"] = round(float(np.diff(q["big"]).mean()), 2)
        if q["small"]: o["B"] = test(q["small"], q["big"], P0)
        if q["ring"]: o["E"] = test([q["big"]], mean_clock(q["ring"]), E0)
    if o["difference"]: z = o["size"]; g = .0115 * ((z["ring"][1] - z["ring"][0]) - (z["ball"][1] - z["ball"][0])); c = o["difference"][1] - o["difference"][0]; o["size_says"] = [round(g, 3), round(c, 3)]; o["size_explains"] = bool(g * c > 0 and abs(g) >= abs(c) / 2)
    return o
def many(q): return None if len(q) < 2 else bool(sum(not x for x in q) <= (1 if len(q) > 2 else 0))
if __name__ == "__main__":
    if sys.argv[1] in ("run", "extra"):
        import go; C = {f"{w}-{s}": case(w, s) for w in ("plain", "nopush") for s in PL[w]} if sys.argv[1] == "run" else {f"plain-{s}": case("plain", s) for s in PL["spare"]}; go.go(C, str(H / "evidence"), int(sys.argv[2]))
    else:
        o = {k: look(*k.split("-")) for k in [f"plain-{s}" for s in PL["plain"] + PL["spare"]] + [f"nopush-{s}" for s in PL["nopush"]] if (H / "evidence" / f"{k}.json").exists()}; p = [v for k, v in o.items() if k[0] == "p"]; n = [v for k, v in o.items() if k[0] == "n"]; W = [v for v in p if v["kind"] == "with"]; N = [v for v in p if v["kind"] == "without"]; nw = [v for v in n if v["kind"] == "with"]
        L = dict(A=many([v.get("wobble_small", 0) >= .6 for v in W]), B=many(["B" in v and v["B"]["p"] < .05 and v["B"]["best_phase_and_size"][1] >= .5 for v in W]), C=many([bool(v["difference"]) and abs(v["difference"][1]) <= .25 for v in N]), D=many([v.get("wobble_small", 9) <= .3 and bool(v["difference"]) and abs(v["difference"][1]) >= .8 for v in n]), E=many(["E" in v and v["wobble_big"] >= .1 and v["E"]["p"] < .05 and v["E"]["best_phase_and_size"][1] >= .1 for v in W]) if nw else None)
        if L["E"] and any(v["wobble_big"] > .05 for v in nw): L["E"] = False
        ex = bool(N) and sum(v.get("size_explains", False) for v in N) >= len(N) / 2; first = all(L[q] for q in "ABCD") and not ex; o["lines"], o["sizes_explain"], o["with"], o["without"] = L, ex, len(W), len(N); o["answer"] = ("they draw each other" if L["E"] else "small balls are drawn by their surroundings") if first else "same spacing, but being drawn cannot be said" if L["C"] and L["B"] is False else "cannot be decided"
        (H / "result_follow.json").write_text(json.dumps(o, indent=1)); [print(k, json.dumps(v)) for k, v in o.items()]
