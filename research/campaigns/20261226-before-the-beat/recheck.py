"""recheck.py run WHICH JOBS | read : old boxes of 2026-12-24 calculated again with the same code and numbers, only followed on through momentary shuts (holes.py). -> recheck/WHICH/"""
import importlib.util, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent; sys.path.insert(0, str(H))
from holes import follow, life
# campaign, plans, groups to run again (groups whose rings never shut need none), one beat
W = dict(protect=("20261224-does-breath-protect", "fate", ["PLAN.json"], ("beat", "steady"), 48), fuel=("20261224-limited-fuel", "go", ["PLAN.json", "PLAN2.json"], ("firm-0.1", "frag-20.0", "frag-0.1", "frag-0.03"), 120), flow=("20261224-flowing-white", "go", ["PLAN.json", "PLAN_long.json"], ("none", "mid", "long"), 120))
def old(which, k, plan): return C / W[which][0] / {"PLAN.json": "evidence", "PLAN2.json": "evidence2", "PLAN_long.json": "evidence_long"}[plan] / f"{k}.json"
def cases(which): return [(which, k, c, p) for p in W[which][2] for k, c in json.loads((C / W[which][0] / p).read_text())["cases"].items() if k.rsplit("-", 1)[0] in W[which][3]]
def one(a):
    which, k, c, p = a; f = H / "recheck" / which / f"{k}.json"
    if f.exists(): return k, 0
    t0 = time.time(); d = C / W[which][0]; os.chdir(d); sys.path.insert(0, str(d)); s = importlib.util.spec_from_file_location("the_old", d / f"{W[which][1]}.py"); g = importlib.util.module_from_spec(s); s.loader.exec_module(g); P = {**g.LAW, **c}; T = P.get("T", 400)
    with np.errstate(all="ignore"):
        if which == "protect": fate = g; O = g.run.rhythm.grow(P, P["seed"], T, n=48, react=P.get("react", True), **{q: P[q] for q in ("e1", "e2", "ti") if q in P})
        else:
            fate = g.fate
            if which == "flow": P["eta"] = float(P["eta"])
            O = g.grow(P, P["seed"], T, react=P.get("react", True), ti=P["ti"])
    o = json.loads(old(which, k, p).read_text())["rings"]; R = fate.fates(O); same = [(x["fate"], x["t"], x["n0"]) for x in R] == [(x["fate"], x["t"], x["n0"]) for x in o]
    F = follow(O, fate, t0=100); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(case=k, T=T, same_as_record=same, old=[(x["fate"], x["t"]) for x in o], follow=F, seconds=round(time.time() - t0)), default=lambda v: v.item())); return k, round(time.time() - t0)
def comp(A, B, N=20000):
    """share(A) - share(B); rows = boxes (kept, all); for p the two whites are swapped box by box (as in the old readers)"""
    A, B, g, n = np.array(A), np.array(B), np.random.default_rng(0), 0; f = lambda A, B: A[:, 0].sum() / max(A[:, 1].sum(), 1) - B[:, 0].sum() / max(B[:, 1].sum(), 1); d = f(A, B)
    for _ in range(N): w = g.random(len(A)) < .5; n += f(np.where(w[:, None], B, A), np.where(w[:, None], A, B)) >= d - 1e-12
    return [A.sum(0).tolist(), B.sum(0).tolist(), round(float(d), 3), round((1 + n) / (N + 1), 4)]
def table(which, g, rule, at=None, joined=True):
    """boxes of a group: (kept, all). rule beat: lost = shut >= one beat, joined, gone, second hole. rule open: ring there with its hole open at the end"""
    o = {}
    for w, k, _, p in cases(which):
        if k.rsplit("-", 1)[0] != g: continue
        r = json.loads((H / "recheck" / which / f"{k}.json").read_text()); T = at or r["T"]; n = (T - 100) // 4 + 1; q = 0
        for x in r["follow"]:
            y = dict(x); 
            if x["t"] > T: y["end"], y["t"] = "end of run", T
            y["hole"] = x["hole"][:n]; t = life(y, T, t0=100, stay=W[which][4])[0]; q += (t >= T) if rule == "beat" else (y["end"] == "end of run" and len(y["hole"]) == n and y["hole"][-1] == 1)
        o[(p, k.rsplit("-", 1)[1])] = (q, sum(joined or not (x["end"] == "joined" and x["t"] <= T) for x in r["follow"]))
    return o
def kept(which, g, plan, joined=True):
    o = {}
    for k in json.loads((C / W[which][0] / plan).read_text())["cases"]:
        if k.rsplit("-", 1)[0] == g: R = json.loads(old(which, k, plan).read_text())["rings"]; o[(plan, k.rsplit("-", 1)[1])] = (sum(x["fate"] == "kept" for x in R), sum(joined or x["fate"] != "joined" for x in R))
    return o
def read():
    out = {}; v = lambda d, p=None: [d[q] for q in sorted(d) if p is None or q[0] == p]; tot = lambda d, p=None: np.array(v(d, p)).sum(0).tolist()
    for rule in ("beat", "open"):
        L = {}; b, s, z = table("protect", "beat", rule), table("protect", "steady", rule), kept("protect", "still", "PLAN.json"); L["protect P1 still - beat (>= .5, p < .05)"] = comp(v(z), v(b)); L["protect P2 steady - beat (>= .25, p < .05)"] = comp(v(s), v(b)); L["protect P3 still - steady (> 0)"] = comp(v(z), v(s))
        for g in ("frag-20.0", "frag-0.1", "frag-0.03"): L[f"fuel F1 {g} (<= .2 kept)"] = tot(table("fuel", g, rule))
        L["fuel G3, joined left out, firm 20 - firm .1 (>= .2, p < .05)"] = comp(v(kept("fuel", "firm-20.0", "PLAN2.json", False)), v(table("fuel", "firm-0.1", rule, joined=False), "PLAN2.json"))
        n, m, t = table("flow", "none", rule), table("flow", "mid", rule), table("flow", "long", rule, 400); L["flow L2 mid - none (>= .25, p < .05)"] = comp(v(m), v(n)); L["flow L2 thin - none (told)"] = comp(v(t), v(n)); L["flow long, kept at 800"] = tot(table("flow", "long", rule)); out[rule] = L
        print("rule", rule); [print("  ", k, x) for k, x in L.items()]
    (H / "recheck.json").write_text(json.dumps(out, indent=1))
if __name__ == "__main__":
    if sys.argv[1] == "run":
        with ProcessPoolExecutor(int(sys.argv[3]), max_tasks_per_child=1) as ex:
            for r in ex.map(one, cases(sys.argv[2])): print(*r, flush=True)
    else: read()
