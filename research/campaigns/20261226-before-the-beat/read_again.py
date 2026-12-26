"""read_again.py : lines P3, P4 (pull-food), M4, L1, L11 (living-ring) read again with holes.life -> again.json. Written before again/ was read by this rule."""
import json, sys
import numpy as np
from holes import life
from phase import H
sys.path.append(str(H.parent / "20261225-flow-food")); from uniform import beats
def look(k, d, old):
    r = json.loads((H / d / f"{k}.json").read_text()); T = r["params"]["T"]; E = [life(x, T) for x in r["follow"]]; o = json.loads((H.parent / old / ("evidence2" if k.startswith("edge") else "evidence") / f"{k}.json").read_text()); W = [beats(x["X"]) if len(x["X"]) > 20 else dict(n=0, at=[]) for x in r["follow"]]
    ro = [x for x in o["tracks"] if x["kind"] == "ring"]
    return dict(ok=bool(r["ok"]), same_as_record=r["box"]["cells"] == o["box"]["cells"][-len(r["box"]["cells"]):], rings=len(E), kept=sum(t >= T for t, _, _ in E), ends=[(e, t) for t, e, _ in E], lost_at=float(np.median([t for t, _, _ in E])) if E else None, old_lost_at=float(np.median([T if x["end"] == "kept" else x["t"] for x in ro])) if ro else None, old_kept=sum(x["end"] == "kept" for x in ro), beating=sum(t >= T and w["n"] >= 3 and any(a + 200 > .6 * T for a in w["at"]) for (t, _, _), w in zip(E, W)), spacing=float(np.median(np.concatenate([np.diff(w["at"]) for w in W if w["n"] > 1] or [[np.nan]]))), shuts=[S for _, _, S in E])
def diff(o, a, b, key="lost_at"): S = sorted(k.rsplit("-", 1)[1] for k in o if k.startswith(a + "-")); return [o[f"{a}-{s}"][key] - o[f"{b}-{s}"][key] for s in S if o[f"{a}-{s}"][key] is not None and o[f"{b}-{s}"][key] is not None]
def lines(o):
    L = {}; e = np.array(diff(o, "hungry_now", "hungry_avg")); L["P3"] = ["helps" if len(e) >= 5 and (e > 0).sum() >= len(e) - 1 and np.median(e) >= 50 else "harms" if len(e) >= 5 and (e < 0).sum() >= len(e) - 1 and np.median(e) <= -50 else "undecided", e.tolist(), "old rule", diff(o, "hungry_now", "hungry_avg", "old_lost_at")]
    g = lambda q: [v for k, v in o.items() if k.startswith(q + "-")]; s = lambda q, k: sum(v[k] for v in g(q))
    for q in ("fed_now", "fed_avg"): L["P4" if q == "fed_now" else "P4 avg (told)"] = [bool(s(q, "kept") >= .8 * s(q, "rings") and s(q, "beating") >= .8 * s(q, "kept")), f'kept {s(q, "kept")}/{s(q, "rings")}, beating {s(q, "beating")}, old rule kept {s(q, "old_kept")}']
    e = np.array(diff(o, "edgebeat", "edgequiet")); L["M4"] = ["helps" if len(e) == 6 and (e > 0).all() and np.median(e) >= 100 else "harms" if len(e) == 6 and (e < 0).all() and np.median(e) <= -100 else "undecided", e.tolist(), "old rule", diff(o, "edgebeat", "edgequiet", "old_lost_at")]
    if g("alive"): K, N, n = 16 + s("alive", "kept"), 16 + s("alive", "rings"), 4 + sum(v["kept"] > 0 for v in g("alive")); L["L1"] = [bool(K >= .8 * N and n >= 5), f"{K}/{N}, boxes {n}/6"]
    if g("fine"): f = g("fine")[0]; L["L11"] = [bool(f["kept"] >= .8 * f["rings"] and f["beating"] >= .8 * f["kept"]), f'{f["kept"]}/{f["rings"]}, spacing {f["spacing"]}']
    return L
if __name__ == "__main__":
    o = {}; n = 0
    for p in ("PLAN_again.json", "PLAN_alive.json"):
        P = json.loads((H / p).read_text()); n += len(P["cases"])
        for k in P["cases"]:
            if (H / P["dir"] / f"{k}.json").exists(): o[k] = look(k, P["dir"], "20261225-living-ring" if k.startswith(("edge", "alive", "fine")) else "20261225-pull-food")
    for k, v in o.items(): print(k, json.dumps(v))
    print(len(o), "of", n)
    if len(o) == n: L = lines(o); [print(k, v) for k, v in L.items()]; (H / "again.json").write_text(json.dumps(dict(cases=o, lines=L), indent=1))
