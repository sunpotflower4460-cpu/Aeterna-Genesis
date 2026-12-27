"""picture.py -> analysis/balance.png"""
import json
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
H = Path(__file__).resolve().parent; J = lambda p: json.loads((H / p).read_text())["rings"]; at = lambda R, t0, m: max((r for r in R if r["t0"] == t0), key=lambda r: len(r["L"])); C = "../20261228-taiji-ring/"
r = at(J("on/on-b0.5c-1.0-227604.json"), 117, 0); t = np.arange(len(r["L"])) + 117; f, ax = plt.subplots(2, 2, figsize=(12.5, 7.4), gridspec_kw=dict(width_ratios=(1.55, 1))); k = np.ones(25) / 25
a = ax[0, 0]; a.plot(t, r["L"], color="#2a78d6", lw=2); a.set_title("The ring that stayed: its length", loc="left"); a.set_ylim(0, 500); a.text(430, 65, "it stops\nshrinking", fontsize=10, color="#52514e"); a.text(2150, 250, "slow, even growth", fontsize=10, color="#52514e"); a.set_ylabel("length (cells)")
a = ax[1, 0]; a.plot(t[12:-12], 100 * np.convolve(r["ok"], k, "valid"), color="#eb6834", lw=2); a.set_title("The same ring: how many of its cuts show a taiji", loc="left"); a.set_ylim(0, 105); a.set_ylabel("% of cuts"); a.set_xlabel("time")
P = (("calm white (shrinks)", at(J(C + "evidence/calm-227308.json"), 20, 0), "#8a8880"), ("wide box 227601: stops at 84, then grows", at(J(C + "stay/big-227601.json"), 26, 0), "#2a78d6"), ("box 228106: up and down, then gone", at(J("quiet/go-b0.25c-1.4-228106.json"), 161, 0), "#1baf7a"))
a = ax[0, 1]
for n, q, c in P: a.plot(np.arange(len(q["L"])), q["L"], lw=2, color=c, label=n)
a.set_ylim(0, 380); a.set_xlim(0, 600); a.legend(frameon=False, fontsize=9, loc="upper right"); a.set_title("Three other rings", loc="left"); a.set_xlabel("time since the ring closed")
a = ax[1, 1]; B = ((24, 38), (38, 60), (60, 95), (95, 200)); from_ = {"calm": [], "b .5  c -1": [], "b .25  c -1.4": [], "b 1  c -.72": []}
from down import looks
for g, F in (("calm", (H / C).glob("evidence/calm*")), ("b .5  c -1", [*(H / C).glob("edge/edge10*"), *(H / C).glob("stay/new*"), *(H / C).glob("stay/big*")]), ("b .25  c -1.4", (H / "confirm").glob("b0.25*")), ("b 1  c -.72", (H / "confirm").glob("b1.0*"))): from_[g] = [x for q in F for x in looks(json.loads(q.read_text())) if x[0] == "down"]
for (g, X), c, m in zip(from_.items(), ("#8a8880", "#2a78d6", "#1baf7a", "#eda100"), "osD^"): v = [np.mean(z) if len(z := [x[2] for x in X if p <= x[1] < q]) >= 10 else np.nan for p, q in B]; a.plot(range(4), v, marker=m, ms=8, lw=2, color=c, label=g)
a.axhline(0, color="#0b0b0b", lw=1); a.set_xticks(range(4), [f"{p}-{q}" for p, q in B]); a.set_ylim(-3, 2.6); a.set_xlabel("length now (cells)"); a.set_title("On average, rings coming down keep shrinking", loc="left"); a.text(.02, .1, "above 0 grows, below 0 shrinks", fontsize=9, color="#52514e"); a.legend(frameon=False, fontsize=9, ncol=2, loc="upper left")
for a in ax.flat: a.grid(axis="y", color="#e1e0d9"); a.set_axisbelow(True); [a.spines[s].set_visible(False) for s in ("top", "right")]
f.tight_layout(); f.savefig(H / "analysis" / "balance.png", dpi=130)
