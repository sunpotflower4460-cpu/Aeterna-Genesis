"""ways.py [JOBS] : eight whites, no flow, B0 1.9, t=1600; the two ways from piece to piece are closed in the LAW, before t=0 (PLAN_ways.json) -> evidence/.  ways.py read -> result_ways.json"""
import json, sys
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "20261225-flow-food")]
from step import rises
PL = json.loads((H / "PLAN_ways.json").read_text()); SLOPE = .0037
def box(r):
    """gap = how much earlier the small balls beat than the rings; its growth per beat early (t 400-800) and late (1200-1600)"""
    T = [x for x in r["tracks"] if x["end"] == "kept"]; R = [x for x in T if x["kind"] == "ring"]; mr = np.mean([np.mean(x["soap"]) for x in R]) if R else np.nan; B = [x for x in T if x["kind"] == "ball" and np.mean(x["soap"]) < mr / 2 and np.ptp(x["soap"]) < .3 * np.mean(x["soap"])]; o = dict(rings=len(R), small_balls=len(B), other=[(x["kind"], x["end"], x["t"], round(float(np.mean(x["soap"]))) if x["soap"] else 0) for x in r["tracks"] if not any(x is y for y in R + B)], beating=[sum(x["beat"]["beats"] for x in q) for q in (R, B)])
    if not R or not B: return dict(o, answer="cannot be decided", why="no rings or no small balls")
    t = 400 + 4 * np.arange(len(T[0]["X"])); S = {id(x): rises(x["X"], 400) for x in R + B}; L = lambda q, a, b: float(np.mean([np.array(x["soap"])[(t >= a) & (t < b)].mean() for x in q])); W = ((400, 800), (1200, 1600.1)); o["size"] = {n: [round(L(q, *w), 1) for w in W] for n, q in (("ring", R), ("ball", B))}; o["swing"] = {n: [round(float(np.mean([np.ptp(np.array(x["X"])[(t >= w[0]) & (t < w[1])]) for x in q])), 3) for w in W] for n, q in (("ring", R), ("ball", B))}
    sp = lambda x, w: (lambda s: np.polyfit(np.arange(len(s)), s, 1)[0] if len(s) >= 3 else np.nan)(S[id(x)][(S[id(x)] >= w[0]) & (S[id(x)] < w[1])]); p = {n: np.array([[sp(x, w) for w in W] for x in q]) for n, q in (("ring", R), ("ball", B))}; o["spacing"] = {n: q.mean(0).round(3).tolist() for n, q in p.items()}; o["spacing_each"] = {n: q.round(2).tolist() for n, q in p.items()}; d = p["ring"].mean(0) - p["ball"].mean(0)
    se = np.sqrt(sum(q.var(0, ddof=1) / len(q) if len(q) > 1 else np.full(2, .1 ** 2) for q in p.values())); o["difference"], o["error"] = d.round(3).tolist(), se.round(3).tolist(); q = d[1] / d[0]; o["late_over_early"] = float(q); slope = 3 * max(SLOPE, abs(d[0]) / (mr - L(B, *W[0]))); z = o["size"]; by = slope * abs((z["ball"][1] - z["ball"][0]) - (z["ring"][1] - z["ring"][0])); o["size_could_explain"] = [round(float(by), 3), round(float(abs(d[1] - d[0])), 3)]; o["size_enough"] = bool(by >= abs(d[1] - d[0]) / 2)
    o["gap_by_beat"] = (lambda n: (np.mean([S[id(x)][:n] for x in R], 0) - np.mean([S[id(x)][:n] for x in B], 0)).round(2).tolist())(min(len(s) for s in S.values()))
    if not np.isfinite(d).all() or o["beating"][0] < len(R) / 2 or o["beating"][1] < len(B) / 2: return dict(o, answer="cannot be decided", why="beat gone")
    if d[0] < 3 * se[0]: return dict(o, answer="cannot be decided", why="early difference not clear")
    return dict(o, answer="stopped" if abs(q) <= .25 else "went on" if q >= .5 else "cannot be decided", why="")
def verdict(o):
    a = {w: [o[f"{w}-{s}"]["answer"] for s in (225716, 225717)] for w in ("plain", "nopush", "thinD", "both")}; e = any(o[f"plain-{s}"].get("size_enough") for s in (225716, 225717)); st, go = ["stopped"] * 2, ["went on"] * 2
    return dict(whites=a, sizes_enough_in_plain=e, answer="cannot be decided" if a["plain"] != st else "2 not said: sizes could explain it" if a["both"] == go and e else "2: they adjust to each other" if a["both"] == go else "1: shared conditions" if a["both"] == st else "cannot be decided")
if __name__ == "__main__":
    if sys.argv[1] == "read":
        o = {k: box(json.loads((H / "evidence" / f"{k}.json").read_text())) for k in PL["cases"]}; o["verdict"] = verdict(o); (H / "result_ways.json").write_text(json.dumps(o, indent=1)); [print(k, json.dumps(v)) for k, v in o.items()]
    else:
        import go; go.go(PL["cases"], str(H / "evidence"), int(sys.argv[1]))
