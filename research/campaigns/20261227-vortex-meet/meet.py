"""meet.py : vortices born from white (law and line finder of 20261222-vortex-lineage/solver.c). What is left after two vortex lines meet: nothing, or a ring?
    python3 meet.py run PLAN GROUP JOBS
A meeting = a step (1 time unit) in which >= 2 curves of the frame before are linked to common curves (or, both together, to none).
  before: how much of the SHORTER curve lies side by side with another curve of the meeting (within NEAR, 4 steps before) and runs against it (mean of -t1.t2)
  after : what the products have become LATER = 10 time units on: nothing / rings only / a line round the box (through) is among them
Curves shorter than 18 (radius about 3 cells, lineage.LMIN) are left out: too small to tell from the lattice.
A ring's life: from the first frame it is a ring to its end: shrank away alone / met another curve / pinched itself in two / still there."""
import json, os, subprocess, sys, tempfile, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; V = H.parent / "20261222-vortex-lineage"; sys.path.insert(0, str(V))
import common, lineage
NEAR, BACK, LATER, EV, SPARSE = 8., 4, 10, 1, 12.  # read only once the mean distance between lines, (volume / length)^(1/2), is >= SPARSE for good: before that nobody can say who met whom
def tangent(p):
    n = len(p); k = min(3, max(1, n // 4)); d = np.roll(p, -k, 0) - np.roll(p, k, 0); return d
def beside(a, b, box):
    """share of the points of a that have b within NEAR, and how much b runs against a there (1 = exactly against, -1 = along)"""
    A, B = np.mod(a["p"], box) % box, np.mod(b["p"], box) % box; d, j = cKDTree(B, boxsize=box).query(A, distance_upper_bound=NEAR); ok = np.isfinite(d)
    if not ok.any(): return 0., 0.
    def unit(p): t = tangent(p); t = (t + box / 2) % box - box / 2; return t / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    return float(ok.mean()), float(-(unit(a["p"])[ok] * unit(b["p"])[j[ok]]).sum(1).mean())
def read(fr, shape):
    box = np.array(shape, float); A = [lineage.frame(l) for _, _, l in fr]; F = [[c for c in f if c["L"] >= lineage.LMIN] for f in A]; new = lambda a, b: len({j for j in range(len(b))} - {j for _, j in lineage.link(a, b, shape)}); alone = [new(A[n - 1], A[n]) for n in range(1, len(A))]; t = [f[0] for f in fr]; K = [lineage.link(F[n - 1], F[n], shape) for n in range(1, len(F))]
    par = [{}] + [{} for _ in K]; chi = [{} for _ in K] + [{}]
    for n, lk in enumerate(K):
        for i, j in lk: par[n + 1].setdefault(j, []).append(i); chi[n].setdefault(i, []).append(j)
    def on(n, S, k):
        for m in range(n, min(n + k, len(F) - 1)): S = {j for i in S for j in chi[m].get(i, [])}
        return S
    def back(n, i, k):
        m = n
        while m > max(n - k, 0) and len(par[m].get(i, [])) == 1 and len(chi[m - 1][par[m][i][0]]) == 1: i = par[m][i][0]; m -= 1
        return m, i
    E = []
    for n in range(len(K)):
        seen = set()
        for i in range(len(F[n])):
            if i in seen: continue
            P, C, q = {i}, set(), [i]
            while q:
                for j in chi[n].get(q.pop(), []):
                    if j not in C: C.add(j); new = set(par[n + 1][j]) - P; P |= new; q += new
            seen |= P
            if len(P) < 2: continue
            P = sorted(P, key=lambda k: F[n][k]["L"]); a = P[0]; best = None
            for b in P[1:]:
                ma, ia = back(n, a, BACK); mb, ib = back(n, b, BACK); m = max(ma, mb); ma, ia = back(n, a, n - m); mb, ib = back(n, b, n - m)
                if ma != mb: continue
                s = beside(F[m][ia], F[m][ib], box); best = max(best or (0, 0, 0), (s[0], s[1], n - m))
            Z = on(n + 1, C, LATER) if n + 1 + LATER < len(F) else None
            E.append(dict(t=t[n], L=[round(F[n][k]["L"], 1) for k in P], kinds=[F[n][k]["kind"] for k in P], beside=best, after=[(F[n + 1][j]["kind"], round(F[n + 1][j]["L"], 1)) for j in C], later=None if Z is None else [(F[n + 1 + LATER][j]["kind"], round(F[n + 1 + LATER][j]["L"], 1)) for j in Z]))
    R = []; born = {}
    for n in range(len(F)):
        for i, c in enumerate(F[n]):
            if not c["ring"]: continue
            p = par[n].get(i, [])
            if n and len(p) == 1 and len(chi[n - 1][p[0]]) == 1 and F[n - 1][p[0]]["kind"] == "ring" and born.get((n - 1, p[0])): born[(n, i)] = 1; continue
            how = "start" if n == 0 else "none before" if not p else "cut from a line" if any(F[n - 1][k]["kind"] != "ring" for k in p) else "cut from a ring" if len(p) == 1 and len(chi[n - 1][p[0]]) > 1 else "rings met" if len(p) > 1 else "grew over the limit"
            born[(n, i)] = 1; m, k, Ls = n, i, [c["L"]]
            while True:
                if m == len(F) - 1: end = "still there"; break
                ch = chi[m].get(k, [])
                if not ch: end = "shrank away"; break
                if len(ch) > 1: end = "met" if any(len(par[m + 1][j]) > 1 for j in ch) else "pinched in two"; break
                if len(par[m + 1][ch[0]]) > 1: end = "met"; break
                m, k = m + 1, ch[0]; Ls.append(F[m][k]["L"]); born[(m, k)] = 1
                if F[m][k]["kind"] != "ring": end = "became a line"; break
            R.append(dict(t0=t[n], t1=t[m], how=how, end=end, L0=round(Ls[0], 1), Lmax=round(max(Ls), 1), L=[round(x, 1) for x in Ls[::10]]))
    app = [(t[n], round(c["L"], 1)) for n in range(1, len(F)) for i, c in enumerate(F[n]) if not par[n].get(i)]
    lost_line = sum(c["kind"] == "through" and not chi[n].get(i) for n in range(len(K)) for i, c in enumerate(F[n])); return dict(meetings=E, lines_gone_alone=lost_line, rings=R, from_nothing=app, any_size_from_nothing=int(sum(alone)), length=[round(sum(c["L"] for c in f)) for f in F], n_rings=[sum(c["ring"] for c in f) for f in F], n_lines=[sum(c["kind"] == "through" for c in f) for f in F], t0=t[0])
def one(a):
    k, c, d, exe = a; s = time.time(); sh = (c["n"],) * 3
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMP_BIG")) as w:
        common.white(sh, .01, c["seed"]).astype(complex).tofile(w + "/i"); r = subprocess.run([exe, w + "/i", w + "/o", *map(str, (*sh, c.get("dt", .1), c["gamma"], c["W"], 1e9, 20, c["T"], EV, 1, 0, 1))], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"}); o = dict(case=k, params=c, ok=r.returncode == 0)
        if o["ok"]: E_ = np.genfromtxt(w + "/o.csv", delimiter=",", names=True); o["energy"] = [float(f"{x:.5g}") for x in E_["E"][::10]]; fr = common.read_lines(w + "/o.lines"); Ls = [sum(common.smooth_length(p, cl) for p, cl, _ in f[2]) if len(f[2]) < 4000 else 1e9 for f in fr]; k0 = next((i for i in range(20, len(fr)) if max(Ls[i:]) <= c["n"] ** 3 / SPARSE ** 2), None); o["length_all"] = [round(x) for x in Ls[::10]]; o["sparse_from"] = None if k0 is None else fr[k0][0]
        if os.environ.get("KEEP"): import shutil; shutil.copy(w + "/o.lines", Path(os.environ["KEEP"]) / f"{k}.lines")
        if o["ok"] and k0 is not None: o.update(ambiguous=max(f[1] for f in fr[k0:]), **read(fr[k0:], sh))
    o["seconds"] = round(time.time() - s); (H / d / f"{k}.json").write_text(json.dumps(o, default=lambda v: v.item())); return o
def say(o):
    if "meetings" not in o: print(o["case"], "never sparse", o.get("length_all"), flush=True); return
    print(o["case"], o["seconds"], "s | sparse from", o["sparse_from"], "| length", o["length"][::100], "lines", o["n_lines"][::100], "rings", o["n_rings"][::100]); kind = lambda z: "?" if z is None else "nothing" if not z else "line" if any(q != "ring" for q, _ in z) else "ring"
    c = Counter((" + ".join(sorted("ring" if q == "ring" else "line" for q in e["kinds"][:2])) + (" + more" if len(e["kinds"]) > 2 else ""), kind(e["later"])) for e in o["meetings"]); print("   meetings", dict(c)); print("   rings: born", dict(Counter(x["how"] for x in o["rings"])), "| end", dict(Counter(x["end"] for x in o["rings"])), "| from nothing", len(o["from_nothing"]), "any size", o["any_size_from_nothing"], flush=True)
if __name__ == "__main__":
    P = json.loads((H / sys.argv[2]).read_text()); (H / P["dir"]).mkdir(exist_ok=True); exe = str(Path(tempfile.mkdtemp()) / "solver"); subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(V / "solver.c"), "-o", exe, "-lm"], check=True)
    with ProcessPoolExecutor(int(sys.argv[4])) as ex:
        for o in ex.map(one, [(k, c, P["dir"], exe) for k, c in P[sys.argv[3]].items() if not (H / P["dir"] / f"{k}.json").exists()]): say(o)
