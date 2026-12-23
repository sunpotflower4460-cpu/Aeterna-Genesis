"""readout2.py : registered reading of evidence2/ -> result2.json"""
import itertools, json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; C = json.loads((H / "PLAN2.json").read_text())["cases"]; R = {k: json.loads((H / "evidence2" / f"{k}.json").read_text()) for k in C}; o = {}
def tally(pre, D):
    b = []; lost = []; turns = []; same = keep = form = unk = un = ukeep = 0
    for k, r in R.items():
        if not k.startswith(pre): continue
        ds = [(i, j, d) for i, q in enumerate(r["rhythms"]) if q["D"] == D for j, d in enumerate(q["donuts"])]; cl = [d for _, _, d in ds if d["twist_born"] is not None]; tw = [d for d in cl if d["twist_born"]]; unk += len(ds) - len(cl); b.append([len(tw), len(cl)]); turns += [d["twist_born"] for d in tw]; keep += sum(d["twist_kept"] for d in tw); form += sum(d["form_kept"] for d in tw); un += len(cl) - len(tw); ukeep += sum(d["twist_kept"] for d in cl if not d["twist_born"])
        lost += [(k, d["twist_born"], [(l["t"], l["plain"], l["twist"], l["agree"], l["strength"]) for l in d["log"]]) for d in cl if not d["twist_kept"]]
        for j in {j for _, j, _ in ds}: s = {d["twist_born"] for _, jj, d in ds if jj == j} - {None}; same += len(s) > 1
    b = np.array(b); return b, dict(boxes=b.tolist(), twisted=int(b[:, 0].sum()), clear=int(b[:, 1].sum()), share=round(float(b[:, 0].sum() / b[:, 1].sum()), 3), boxes_with=int((b[:, 0] > 0).sum()), turns={t: turns.count(t) for t in set(turns)}, twisted_form_kept=form, twisted_both_kept=keep, untwisted=un, untwisted_same=ukeep, unclear=unk, donuts_with_different_turns=same, lost=lost)
a, o["short"] = tally("box", .01875); b, o["long"] = tally("box", .0375); _, o["fine"] = tally("fine", .01875)
d = []
for s in itertools.product((0, 1), repeat=len(a)): m = np.array(s)[:, None]; x, y = np.where(m, b, a).sum(0), np.where(m, a, b).sum(0); d.append(x[0] / x[1] - y[0] / y[1])
d = np.array(d); o["short_minus_long"] = dict(diff=round(float(d[0]), 4), p=float((d >= d[0] - 1e-12).mean())); g = np.random.default_rng(0); i = [a[g.integers(0, len(a), len(a))].sum(0) for _ in range(4000)]; o["short_95_by_boxes"] = np.percentile([x[0] / x[1] for x in i], [2.5, 97.5]).round(3).tolist()
json.dump(o, open(H / "result2.json", "w"), indent=1); [print(k, json.dumps(v)) for k, v in o.items()]
