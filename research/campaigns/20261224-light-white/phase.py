"""phase.py SET JOBS : is the timing (phase) of the light alike? Even pump of constant strength g0 (no store), tiny noise. Threshold of the law: g0 = 1 + a0 = 3.
Every 4: K = |mean E| / rms |E| (1 = one timing in the whole box), reach = distance where |<E*(x) E(x+r)>| / <|E|^2> falls to .5 (box half = 24), line = phase-turn points per 1000 cells.
Rings, two kinds kept apart: "line" = closed line round which the phase turns once, found from the phase alone; "light" = lone lump of light (I > half of the box's largest typical value) with one hole."""
from go import *
def reach(E, h):
    F = np.abs(fftn(E)) ** 2; c = ifftn(F); c = np.abs(c) / np.abs(c[0, 0, 0]); n = len(E); a = (c[:n // 2 + 1, 0, 0] + c[0, :n // 2 + 1, 0] + c[0, 0, :n // 2 + 1]) / 3; j = np.where(a < .5)[0]
    return float(n // 2 * h) if not len(j) else float((j[0] - (.5 - a[j[0]]) / max(a[j[0] - 1] - a[j[0]], 1e-9)) * h)
def follow(M, kind, live, out, t, n):
    P = [(q["mask"], int(q["handles"]), bool(tori.wraps(q["mask"]))) for q in tori.shape.report(M, 12)] if 0 < M.mean() < .5 else []; new = []; used = set()
    for L in live:
        e = near(near(L["m"])); ov = [(int((e & m).sum()), j) for j, (m, _, _) in enumerate(P)]; b, j = max(ov, default=(0, -1)); m, k, w = P[j] if b else (None, 0, False)
        if not b: L["end"] = "gone"
        elif j in used or w or m.sum() > 1.8 * L["m"].sum(): L["end"] = "joined"
        elif k == 0: L["end"] = "closed up"
        elif k > 1: L["end"] = "branched"
        else: L["m"] = m; used.add(j); L["size"].append(int(m.sum())); new.append(L)
    for j, (m, k, w) in enumerate(P):
        if k == 1 and not w and j not in used and donut.ends(m) == 1: L = dict(kind=kind, t0=t, m=m, size=[int(m.sum())]); new.append(L); out.append(L)
    return new
def job(a):
    k, c, d = a; t0 = time.time(); P = {**LAW, "S0": 0., **c}; n = int(P.get("n", 64)); T = P.get("T", 400); h = 48. / n; S = dict(line=[], light=[]); out = []; rec = []; clock = [0]
    def keep(E, G, Q):
        t = clock[0]; clock[0] += EV; I = np.abs(E) ** 2; m = float(I.mean()); ph = np.angle(E); tp = turns(ph); bright = I > max(m, 1e-9); rec.append([t, m, float(abs(E.mean()) / np.sqrt(m + 1e-300)), reach(E, h), 1000 * float(tp.mean())])
        if m > 1e-3 and t >= 20: S["line"] = follow(near(tp), "line", S["line"], out, t, n); S["light"] = follow(I > .5 * np.percentile(I, 99.9), "light", S["light"], out, t, n)
        return 0
    grow(P, int(P["seed"]), T, n=n, L=48., every=EV, keep=keep)
    for q in S.values():
        for L in q: L["end"] = "alive"
    for L in out: L.pop("m"); L["life"] = (len(L["size"]) - 1) * EV
    r = dict(case=k, params=P, rec=[[float(f"{x:.4g}") for x in q] for q in rec], rings=out, seconds=round(time.time() - t0)); (H / d / f"{k}.json").write_text(json.dumps(r)); return r
def go2(C, d, jobs):
    (H / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        for r in ex.map(job, [(k, c, d) for k, c in C.items() if not (H / d / f"{k}.json").exists()]): z = r["rec"]; print(r["case"], r["seconds"], "t, light, K, reach, line:", [z[i] for i in sorted({len(z) // 8, len(z) // 4, len(z) // 2, len(z) - 1})], {q: (len(l), max(l, default=0)) for q in ("line", "light") for l in [[x["life"] for x in r["rings"] if x["kind"] == q]]}, flush=True)
if __name__ == "__main__":
    s, jobs = sys.argv[1], int(sys.argv[2])
    if s == "a": go2({f"ph-g{g}-d{d}": dict(g0=g, d=d, seed=226201, T=300) for d in (.06, .3) for g in (2.8, 3.1, 3.5, 5.)}, "pilots", jobs)
    if s == "main": go2(json.loads((H / "PLAN_phase.json").read_text())["cases"], "evidence_phase", jobs)

    if s == "long": go2(json.loads((H / "PLAN_phase_long.json").read_text())["cases"], "evidence_phase_long", jobs)
