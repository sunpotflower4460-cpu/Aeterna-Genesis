"""follow_doubt.py : after reading, NOT registered. (1) how the gap ring - small ball ends in boxes without a very big ball; (2) the big ball of nopush-225719; (3) B with other chance clocks and with one mean small ball instead of all; (4) one pull curve found in 225716 only predicts the spacings of 225721 / 225722"""
import json
import numpy as np
from ways import H, box
from follow import sets, test, mean_clock, dev, ph
S = {k: sets(H / "evidence" / f"{k}.json") for k in [f"plain-{s}" for s in range(225716, 225724)] + [f"nopush-{s}" for s in (225716, 225718, 225719, 225720, 225721)]}
for k in S: print(k, "gap by beat", box(json.loads((H / "evidence" / f"{k}.json").read_text()))["gap_by_beat"])
print("nopush big ball spacings", {k: np.diff(S[k]["big"]).round(2).tolist() for k in S if k[0] == "n" and S[k]["big"] is not None})
def curve(S, g): q = np.concatenate([ph(s, g) for s in S]); y = np.concatenate([dev(s) for s in S]); return np.linalg.lstsq(np.c_[np.cos(2 * np.pi * q), np.sin(2 * np.pi * q), np.ones(len(q))], y, rcond=None)[0]
c0 = curve(S["plain-225716"]["small"], S["plain-225716"]["big"])
for k in ("plain-225716", "plain-225721", "plain-225722"):
    s, g = S[k]["small"], S[k]["big"]; print(k, "one mean ball:", test([mean_clock(s)], g, .488), "| each ball best phase", [test([x], g, .488, 10)["best_phase_and_size"] for x in s])
    y = dev(mean_clock(s)); p = ph(mean_clock(s), g); f = np.c_[np.cos(2 * np.pi * p), np.sin(2 * np.pi * p)] @ c0[:2]; r = np.random.default_rng(1); o = np.corrcoef(f, y)[0, 1]; print("   predicted by the curve of 225716: corr %.2f, left over %.2f of the variance" % (o, np.var(y - f) / np.var(y)), "phase turns %.2f" % (np.abs(np.diff(np.unwrap(2 * np.pi * p))).sum() / 2 / np.pi))
    S1 = [s, ]; from follow import corr; C = [corr(s, g[0] - r.uniform(0, 1) * T + T * np.arange(60), .488) for T in r.uniform(75.8 - 3, 75.8 + 3, 4000)]; print("   clocks with nearly the same spacing (72.8-78.8), random start: p %.4f" % ((sum(x >= corr(s, g, .488) for x in C) + 1) / 4001))
