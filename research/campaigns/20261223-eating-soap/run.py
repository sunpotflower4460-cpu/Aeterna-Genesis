"""run.py DIR jobs : runs PLAN.json (3D, then 2D). One json per run in evidence/. Finished runs are skipped. Nothing is touched during a run."""
import hashlib, importlib.util, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage
import eat
HERE = Path(__file__).resolve().parent; donut, tori = eat.donut, eat.donut.tori
_s = importlib.util.spec_from_file_location("fed_run", HERE.parent / "20261222-fed-whites" / "run.py"); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); breathes = _m.breathes


def read(F, T, ev, first=200, look=100):
    """donuts at t=first (one hole, no branch) and what became of each; every followed ring's size, and whether it breathes"""
    q = tori.follow(F, ev); L = {int(t): [{k: int(v) for k, v in d.items()} for d in donut.donuts(F[round(t / ev)])] for t in np.arange(first, T + 1, look)}
    size = lambda t, x: t["cells"][min(round((x - t["t0"]) / ev), len(t["cells"]) - 1)]; plain = lambda t, x: any(d["ends"] == 1 and abs(d["cells"] - size(t, x)) <= .03 * d["cells"] for d in L[int(x)]); out = []
    for t in q["tracks"]:
        if t["t0"] <= first <= t["t1"] and plain(t, first):
            kept = bool(t["t1"] >= T - ev - 1e-6 and plain(t, T)); c = t["cells"]; m = size(t, T / 2) if kept else None
            out.append(dict(kept=kept, until=t["t1"], c_first=size(t, first), c_mid=m, c_end=c[-1], drift=round(abs(float(np.log(c[-1] / m))), 4) if kept else None, breath=breathes(c[round((first - t["t0"]) / ev):]), cells=c[::max(1, round(20 / ev))]))
    return dict(pieces=q["pieces"][::max(1, round(50 / ev))], looks=L, donuts=out, n_first=len(out), n_kept=sum(d["kept"] for d in out), plain_end=sum(d["ends"] == 1 for d in L[max(L)]), sizes_end=sorted([int(r["cells"]), int(r["handles"])] for r in tori.shape.report(F[-1] > 100, 20)))


def fates(F, ev, first=200):
    """every piece at t=first, by kind (ball/rod: no hole; donut: one hole; net: more or box-wide): what is it at the end? Followed by largest overlap. merged = two of them end in one piece."""
    S = tori.shape; kind = lambda r: "net" if r["handles"] > 1 or tori.wraps(r["mask"]) else "donut" if r["handles"] == 1 else "solid"
    P = S.report(F[round(first / ev)] > 100, 20); A = [dict(start=kind(r), cells0=int(r["cells"]), m=r["mask"]) for r in P]
    for f in F[round(first / ev) + 1:]:
        lab = S.pieces(f > 100)
        for a in A:
            if a["m"] is None: continue
            c = np.bincount(lab[a["m"]]); c[0] = 0; a["m"] = lab == c.argmax() if c.max() > 0 else None
    end = [(kind(r), r["mask"], int(r["cells"])) for r in S.report(F[-1] > 100, 20)]; out = []
    for a in A:
        k = next((i for i, e in enumerate(end) if a["m"] is not None and (e[1] & a["m"]).any()), None); out.append(dict(start=a["start"], cells0=a["cells0"], to=k, end=end[k][0] if k is not None else "gone", cells1=end[k][2] if k is not None else 0))
    for o in out: o["merged"] = o["to"] is not None and sum(p["to"] == o["to"] for p in out) > 1
    return out


def one(a):
    name, c, D = a; t0 = time.time(); F, E = eat.grow(f"{D}/{name}", c["white"], c["mean"], c["kd"], c["kp"], c["T"], c["every"], c["seed"], c["eps"], n=c["n"], dim=c["dim"])
    r = dict(case=name, params=c, frames=len(F), fill=[round(float((f > 100).mean()), 4) for f in F[::4]], curve=[[float("%.6g" % v) for v in e] for e in E[::4]], core_sha256=hashlib.sha256(F.tobytes()).hexdigest())
    if c["dim"] == 3: r.update(read(F, c["T"], c["every"]), fates=fates(F, c["every"]))
    else: r["pieces_rings"] = [[k := ndimage.label(f > 100)[1], sum(ndimage.label(np.pad(ndimage.label(f > 100)[0][s] != i + 1, 1, constant_values=True))[1] > 1 for i, s in enumerate(ndimage.find_objects(ndimage.label(f > 100)[0])))] for f in F[::20]]
    r["seconds"] = round(time.time() - t0); (HERE / "evidence" / f"{name}.json").write_text(json.dumps(r)); return r


if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); (HERE / "evidence").mkdir(exist_ok=True); C = json.loads((HERE / "PLAN.json").read_text())["cases"]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(one, [(k, c, D) for k, c in C.items() if not (HERE / "evidence" / f"{k}.json").exists()]): print(r["case"], f'{r["seconds"]}s', f'donuts at 200: {r["n_first"]}, kept {r["n_kept"]}, at end {r["plain_end"]}, breathing {sum(bool(d["breath"] and d["breath"]["yes"]) for d in r["donuts"])}' if "donuts" in r else r["pieces_rings"][-1], flush=True)
