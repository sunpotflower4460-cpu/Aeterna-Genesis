"""after.py : NOT registered. How much of 'M grows at times' hangs on single rings; what became of the rings that grew"""
import warnings, numpy as np; warnings.filterwarnings("ignore")
import held
if __name__ == "__main__":
    K = held.load(["evidence"]); rng = np.random.default_rng(1)
    for k, v in sorted(K.items()):
        R = [r for _, x, _ in v for r in x if r["grow"]]; S = sum(sum(r["grow"]) for r in R); N = sum(len(r["grow"]) for r in R); print("b %.2f c %.2f: growing %d/%d from %d rings" % (*k, S, N, len(R)))
        for r in sorted(R, key=lambda r: -sum(r["grow"]))[:7]: print("   %s t %.0f life %.0f length %.0f -> %.0f growing %d/%d sends %.2f | without it %.2f" % (r["box"], r["t0"], r["life"], r["L0"], r["L1"], sum(r["grow"]), len(r["grow"]), r["sends"], (S - sum(r["grow"])) / (N - len(r["grow"]))))
        b = [(sum(sum(r["grow"]) for r in x), sum(len(r["grow"]) for r in x)) for _, x, _ in v]; b = np.array(b); q = [b[rng.integers(0, len(b), len(b))].sum(0) for _ in range(4000)]; print("   boxes drawn again: share growing 90 %% range %.2f-%.2f; >= .25 in %.0f %% of draws" % (*np.percentile([x / max(n, 1) for x, n in q], [5, 95]), 100 * np.mean([x >= .25 * n for x, n in q])))
