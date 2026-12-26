"""turn.py run PLAN GROUP JOBS : does a taiji (ruler.py) KEEP its form while it goes round? Whites of go.py, untouched after t=0; 3D boxes are looked at in flat cuts that stay where they are, 2D boxes as they are.
A track = a taiji of one hand and one radius found again within 4 cells in the next frames (at most 2 frames missing in a row).
GOING ROUND = its outer direction turns by a full 360 degrees or more in all, one way (at least 9 of 10 steps, steps under 3 degrees not counted), and it is a taiji in >= 80 % of the frames of the track.
Chance: the same cut as a film (time, x, y) with the same spectrum in time and space and random phases: same fineness, same rhythm, no order.
Eyes: inside the disc each half holds a separate spot of the other sign (>= 3 cells, not touching the rim)."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.fft import fftn, ifftn
import go
from ruler import scan
H = Path(__file__).resolve().parent; RR = (6, 8, 10, 13)
def flat(c):
    """2D: the beat law on a square"""
    n, h, dt = c["n"], c["h"], c["dt"]; g = np.random.default_rng(c["seed"]); q = 2 * np.pi * np.fft.fftfreq(n, h); k2 = q[:, None] ** 2 + q[None] ** 2; A = .01 * (g.normal(size=(n, n)) + 1j * g.normal(size=(n, n))); E = np.exp(dt / 2 * (1 - k2)); e = round(c["every"] / dt)
    for i in range(round(c["T"] / dt) + 1):
        if i % e == 0: yield i * dt, A.real.copy(), None
        A = ifftn(E * fftn(A)); a2 = abs(A) ** 2; A = A * np.exp(-1j * c["c"] * .5 * np.log1p(2 * dt * a2)) / np.sqrt(1 + 2 * dt * a2); A = ifftn(E * fftn(A))
def eyes(f, x, y, R):
    n = f.shape[0]; s = np.roll(f, (n // 2 - x, n // 2 - y), (0, 1)) > 0; X, Y = np.ogrid[:n, :n]; d = np.hypot(X - n // 2, Y - n // 2); ok = []
    for v in (s, ~s): L, k = nd.label(v & (d <= R)); ok.append(any((q := L == i).sum() >= 3 and d[q].max() < R - 1.5 for i in range(1, k + 1)))
    return all(ok)
def tracks(film):
    n = film.shape[1]; done = []
    for R in RR:
        live = []
        for i, f in enumerate(film):
            D = [q for q in scan(f, (R,)) if q[0] == "taiji"]
            for q in D:
                best = min((L for L in live if L["hand"] == (q[4] > 0) and L["i"][-1] < i), key=lambda L: np.hypot(*(((q[1 + a] - L["at"][-1][a] + n / 2) % n - n / 2) for a in (0, 1))), default=None)
                if best is None or np.hypot(*(((q[1 + a] - best["at"][-1][a] + n / 2) % n - n / 2) for a in (0, 1))) > 4: best = dict(hand=q[4] > 0, R=R, i=[], at=[], dir=[], eye=[]); live.append(best)
                best["i"].append(i); best["at"].append((q[1], q[2])); best["dir"].append(q[5]); best["eye"].append(eyes(f, q[1], q[2], R))
            done += [L for L in live if i - L["i"][-1] > 2]; live = [L for L in live if i - L["i"][-1] <= 2]
        done += live
    out = []
    for L in done:
        if len(L["i"]) < 4: continue
        d = (np.diff(L["dir"]) + 180) % 360 - 180; tot = float(d.sum()); big = d[abs(d) >= 3]; out.append(dict(hand=bool(L["hand"]), R=L["R"], first=L["i"][0], last=L["i"][-1], turned=round(tot), one_way=round(float((np.sign(big) == np.sign(tot)).mean()), 2) if len(big) else 0., share=round(len(L["i"]) / (L["i"][-1] - L["i"][0] + 1), 2), at=L["at"][len(L["at"]) // 2], eyes=round(float(np.mean(L["eye"])), 2)))
    return out
def round_(L, n):
    """tracks that go round, one per place (the same centre seen with several radii counts once: the one that turned most)"""
    G = sorted((x for x in L if abs(x["turned"]) >= 360 and x["one_way"] >= .9 and x["share"] >= .8), key=lambda x: -abs(x["turned"])); o = []
    for x in G:
        if all(min(x["last"], y["last"]) < max(x["first"], y["first"]) or np.hypot(*(((x["at"][a] - y["at"][a] + n / 2) % n - n / 2) for a in (0, 1))) > 8 for y in o): o.append(x)
    return o
def film_chance(F, g): Z = fftn(F - F.mean()); return ifftn(abs(Z) * np.exp(1j * np.angle(fftn(g.normal(size=F.shape))))).real
def one(a):
    k, c, d = a; t0 = time.time(); g = np.random.default_rng([c["seed"], 7]); n = c["n"]; two = c.get("dim") == 2; films = {}; ts = []; ok = True
    with np.errstate(all="ignore"):
        for t, f, _ in (flat(c) if two else go.grow(c)):
            if t < c["from"] - 1e-6: continue
            ts.append(round(t, 3)); ok = ok and bool(np.isfinite(f).all())
            for ax, j in ((0, 0),) if two else [(ax, j) for ax in range(3) for j in range(0, n, n // c.get("cuts", 4))]: films.setdefault((ax, j), []).append((f if two else np.take(f, j, ax)).astype("f4"))
        R = {w: [dict(cut=q, tracks=len(L := tracks(F if w == "real" else film_chance(F, g))), going=round_(L, n), most=max((abs(x["turned"]) for x in L), default=0)) for q, F in ((q, np.array(F)) for q, F in films.items())] for w in ("real", "chance")}
    if os.environ.get("SAVE"): np.savez_compressed(Path(os.environ["SAVE"]) / f"{k}.npz", t=ts, **{f"c{q[0]}_{q[1]}": np.array(F, "f2") for q, F in list(films.items())[::4]})
    o = dict(case=k, params=c, ok=ok, frames=len(ts), **R, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(o, default=lambda v: v.item())); return o
def say(o):
    s = lambda w: (sum(len(q["going"]) for q in o[w]), "tracks", sum(q["tracks"] for q in o[w]), "most turned", max(q["most"] for q in o[w])); print(o["case"], o["seconds"], "s", "ok" if o["ok"] else "BROKEN", o["frames"], "frames | going round, real:", *s("real"), "| chance:", *s("chance"), "|", [(x["turned"], x["R"], x["hand"], x["eyes"]) for q in o["real"] for x in q["going"]][:8], flush=True)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[2]).read_text()); (H / P["dir"]).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[4])) as ex:
        for o in ex.map(one, [(k, c, P["dir"]) for k, c in P[sys.argv[3]].items() if not (H / P["dir"] / f"{k}.json").exists()]): say(o)
