"""where.py : short pilots (T=100). Which white gives the same rings again when only the chemistry's noise is drawn anew, and do the turns still differ? un = noise of the soap at t=0"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import run
T = 100
def one(a):
    un, b, no, s, h = a; P = {**run.LAW, "un": un, "b": b, "noise": no, "hseed": h, "chi": 1.5 * b}; O = run.rhythm.grow(P, s, T, n=48); R = []
    for x in run.pilotr.follow(O, P, 4):
        if x["kind"] == 1 and x["t0"] + x["life"] >= T and x["plain"] > .5 * len(x["y"]): v = np.argwhere(x["mask"]); R.append((np.angle(np.exp(2j * np.pi * v / 48).mean(0)) * 48 / 2 / np.pi % 48, x["K_late"]))
    return a, R
if __name__ == "__main__":
    J = [tuple(map(float, c.split(","))) for c in sys.argv[1].split("/")]; C = [(*c, 225001 + s, h) for c in J for s in range(int(sys.argv[2])) for h in (1, 2, 3)]; o = {}
    with ProcessPoolExecutor(4) as ex:
        for a, R in ex.map(one, C): o.setdefault(a[:4], []).append(R)
    for k, v in o.items():
        d = lambda a, b: np.linalg.norm((a - b + 24) % 48 - 24); again = [min([d(p, q) for q, _ in v[j]], default=99) < 4 for i in range(3) for j in range(3) if i != j for p, _ in v[i]]; print(k, "rings", [len(x) for x in v], "found again", sum(again), "of", len(again), "K", [round(c, 2) for x in v for _, c in x], flush=True)
