"""read2.py : the lines of PLAN2.json -> result2.json"""
import json, sys
import numpy as np
from pathlib import Path
import read
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "20261225-flow-food")); from beat import beats
PL = json.loads((H / "PLAN2.json").read_text()); D = H / "evidence2"
def look(r):
    o = read.look(r); T0 = 200; o["late"] = [[x["kind"], x["end"], bool(len(x["X"]) > 110 and beats(x["X"][100:])["beats"])] for x in r["tracks"]]; o["closed_at_soap"] = [x["soap"][-1] for x in r["tracks"] if x["kind"] == "ring" and x["end"] == "closed"]; return o
def lines(o):
    g = lambda q: [v for k, v in o.items() if k.rsplit("-", 1)[0] == q]; s = lambda q, k: sum(v[k] for v in g(q)); fr = lambda a, b: a / b if b else 0.; L = {}
    def stays(q, nm):
        d = [abs(b / a - 1) for v in g(q) for a, b in v["size"]]; return [bool(fr(s(q, "kept"), s(q, "rings200")) >= .8), sum(v["kept"] > 0 for v in g(q)) >= 5, bool(d and np.median(d) <= .1), fr(s(nm, "kept100"), s(nm, "rings100")) <= .1], f'{s(q, "kept")}/{s(q, "rings200")}, boxes {sum(v["kept"] > 0 for v in g(q))}, size median {np.median(d) if d else np.nan:.3f} most {max(d, default=np.nan):.3f}, nomake {s(nm, "kept100")}/{s(nm, "rings100")}'
    L["M1"] = stays("quiet", "nomakeq"); b = fr(s("selfborn", "beating"), s("selfborn", "kept")) >= .8; a = stays("selfborn", "nomakes"); L["M2"] = [a[0] + [b], a[1] + f', beating {s("selfborn", "beating")}']
    nf = g("nofoodb") + g("nofoods"); k = [x[2] for v in g("selfborn") for x in v["late"] if x[0] == "ring" and x[1] == "kept"]; late = sum(x[2] for v in nf for x in v["late"]); kk = [s("nofoodb", "kept100") + s("nofoods", "kept100"), s("nofoodb", "rings100") + s("nofoods", "rings100")]; L["M3"] = [[fr(*kk) <= .1, late == 0, fr(sum(k), len(k)) >= .8], f"no food: kept {kk}, late beats {late}; selfborn late {sum(k)}/{len(k)}"]
    A, B = g("edgebeat"), g("edgequiet"); e = [x["lost_at"] - y["lost_at"] for x, y in zip(A, B)]; L["M4"] = ["shortens" if all(x < 0 for x in e) and np.median(e) <= -100 else "lengthens" if all(x > 0 for x in e) and np.median(e) >= 100 else "undecided", e]
    m = [(float(np.median(x["closed_at_soap"])) if x["closed_at_soap"] else None, float(np.median(y["closed_at_soap"])) if y["closed_at_soap"] else None) for x, y in zip(A, B)]; L["M5"] = [all((x is None or 800 <= x <= 880) and (y is None or 740 <= y <= 800) and (None in (x, y) or x > y) for x, y in m), m]; return L
if __name__ == "__main__":
    o = {k: look(json.loads((D / f"{k}.json").read_text())) for k in PL["cases"] if (D / f"{k}.json").exists()}
    for k, v in o.items(): print(k, json.dumps({q: v[q] for q in ("ok", "rings100", "kept100", "rings200", "kept", "ends", "beating", "beats", "spacing", "lost_at", "use_per_soap", "closed_at_soap", "soap_end")}), v.get("size"))
    print(len(o), "of", len(PL["cases"])); L = lines(o)
    for k, v in L.items(): print(k, v)
    if len(o) == len(PL["cases"]): (H / "result2.json").write_text(json.dumps(dict(cases=o, lines=L), indent=1, default=lambda v: v.item()))
