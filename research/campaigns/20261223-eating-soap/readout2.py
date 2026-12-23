"""readout2.py : registered reading of evidence2/ against PLAN2.json -> result2.json"""
import itertools, json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN2.json").read_text())["cases"]; R = {k: json.loads((H / "evidence2" / f"{k}.json").read_text()) for k in C}
def test(seeds):
    a, b = (np.array([[R[f"{w}-{s}"]["n_first"], R[f"{w}-{s}"]["n_kept"]] for s in seeds]) for w in ("fed", "still")); d = []
    for s in itertools.product((0, 1), repeat=len(seeds)):
        s = np.array(s)[:, None]; x, y = np.where(s, b, a).sum(0), np.where(s, a, b).sum(0); d.append(x[1] / x[0] - y[1] / y[0])
    d = np.array(d); return dict(fed=a.sum(0).tolist(), still=b.sum(0).tolist(), fed_boxes=a.tolist(), still_boxes=b.tolist(), diff=round(float(d[0]), 4), p_helps=float((d >= d[0] - 1e-12).mean()), p_hurts=float((d <= d[0] + 1e-12).mean()))
o = dict(new=test(range(224641, 224653)), old=test(range(224601, 224613)))
for w in ("fed", "still", "thin"):
    r = [v for k, v in R.items() if k.startswith(w)]; lost = [(k, d["until"]) for k, v in R.items() if k.startswith(w) for d in v["donuts"] if not d["kept"]]; f = [x for v in r for x in v["fates"]]; al = [x for x in f if not x["merged"]]
    o[w] = dict(born=sum(v["n_first"] for v in r), kept=sum(v["n_kept"] for v in r), lost=lost, merged_donuts=sum(x["merged"] and x["start"] == "donut" for x in f), merged=sum(x["merged"] for x in f), pieces=len(f), unmerged_kind_changes=sum(x["start"] != x["end"] for x in al), breath=sum(bool(d["breath"] and d["breath"]["yes"]) for v in r for d in v["donuts"]), drift_max=max(d["drift"] for v in r for d in v["donuts"] if d["kept"]), end_boxes=[v["plain_end"] for v in r], uneven=round(float(np.mean([np.std(c) / np.mean(c) for c in ([d["c_end"] for d in v["donuts"] if d["kept"]] for v in r) if len(c) > 1])), 4))
json.dump(o, open(H / "result2.json", "w"), indent=1); [print(k, json.dumps(v)) for k, v in o.items()]
