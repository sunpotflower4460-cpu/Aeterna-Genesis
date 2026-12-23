"""readout.py : registered reading of evidence/ -> result.json"""
import json
from pathlib import Path
from scipy.stats import fisher_exact
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN.json").read_text())["cases"]; R = {k: json.loads((H / "evidence" / f"{k}.json").read_text()) for k in C}; o = {}
for w in ("slow", "fast"):
    r = {k: v["donuts"] for k, v in R.items() if k.startswith(w)}; ds = [d for v in r.values() for d in v]; cl = [d for d in ds if d["twist_born"] is not None]; tw = [d for d in cl if d["twist_born"]]; un = [d for d in cl if not d["twist_born"]]
    o[w] = dict(boxes=len(r), donuts=len(ds), clear=len(cl), twisted=len(tw), turns=sorted(d["twist_born"] for d in tw), boxes_with_twist=sum(any(d["twist_born"] for d in v) for v in r.values()), twisted_form_kept=sum(d["form_kept"] for d in tw), twisted_both_kept=sum(d["twist_kept"] for d in tw), untwisted=len(un), untwisted_form_kept=sum(d["form_kept"] for d in un), untwisted_twist_same=sum(d["twist_kept"] for d in un), lost=[(k, d["twist_born"], [(l["t"], l["cells"], l["plain"], l["twist"], l["agree"], l["strength"]) for l in d["log"]]) for k, v in r.items() for d in v if not d["twist_kept"]], strength_end=dict(twisted=[d["log"][-1]["strength"] for d in tw], untwisted=[min(d["log"][-1]["strength"] for d in un), max(d["log"][-1]["strength"] for d in un)]) if un else None)
a, b = o["slow"], o["fast"]; o["boxes_with_twist_slow_vs_fast_p"] = float(fisher_exact([[a["boxes_with_twist"], 16 - a["boxes_with_twist"]], [b["boxes_with_twist"], 8 - b["boxes_with_twist"]]])[1])
json.dump(o, open(H / "result.json", "w"), indent=1); [print(k, json.dumps(v)) for k, v in o.items()]
