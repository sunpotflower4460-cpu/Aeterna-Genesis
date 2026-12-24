"""read.py : NOT REGISTERED -> result.json. work = energy the chemistry gives the soap of a ring per beat and per amount of soap, x 1000 (stored dW has the opposite sign: turned here)"""
import json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; out = {}
def amp(y, per): y = np.array(y)[-51:]; t = np.arange(len(y)) * 4.; h = np.hanning(len(y)); y0 = y.mean(); y = y - np.polyval(np.polyfit(t, y, 2), t); c = (np.exp(-2j * np.pi * t / per) * h * 2 / h.sum()) @ y; return abs(c) / abs(y0) * 100, np.angle(c, deg=True)
for p in sorted((H / "pilots").glob("*.json")):
    r = json.loads(p.read_text()); k = p.stem.rsplit("-", 1)[0]
    for x in r["rings"]:
        per = x["beat"]["period"] if r["react"] else 43.3; a = {q: amp(x[q], per) for q in ("M", "R", "Hh", "X")}; n = 44; dW = np.array(x["dW"][-n:]); out.setdefault(k, []).append(dict(seed=r["seed"], at=x["at"], C=x["beat"]["C"], M=a["M"][0], R=a["R"][0], H=a["Hh"][0], X=a["X"][0], lag_M_X=(a["M"][1] - a["X"][1] + 180) % 360 - 180, lag_H_R=(a["Hh"][1] - a["R"][1] + 180) % 360 - 180, work=-1e3 * dW.sum() / n * per / 4 / np.mean(x["M"][-n:]), through=100 * np.abs(np.diff(x["M"][-n:])).sum() / n * per / 4 / np.mean(x["M"][-n:]), size=np.mean(x["M"][-n:]), last=100 * abs(x["M"][-1] / x["M"][-n] - 1)))
for k, v in sorted(out.items()): print(k, "rings", len(v), {q: round(float(np.median([x[q] for x in v])), 3) for q in list(v[0])[2:]}, "work range", np.round([min(x["work"] for x in v), max(x["work"] for x in v)], 3), "M range", np.round([min(x["M"] for x in v), max(x["M"] for x in v)], 3))
(H / "result.json").write_text(json.dumps(out, indent=1))
