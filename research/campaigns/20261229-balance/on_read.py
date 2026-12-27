"""on_read.py : the lines of PLAN_on.json"""
import json
import numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; a, b = (json.loads((H / f).read_text()) for f in ("quiet/go-b0.5c-1.0-227604.json", "on/on-b0.5c-1.0-227604.json")); print("the first 1200 as in the record:", a["total"] == b["total"][:len(a["total"])], "| last time", b["total"][-1])
r = next(r for r in b["rings"] if r["t0"] == 117 and len(r["L"]) >= 1084); L = np.array(r["L"]); i = 1200 - 117; X = L[i:]; print("Z1", "goes on" if r["t0"] + len(L) - 1 >= 3000 else f"ended at {r['t0'] + len(L) - 1}: {r['end']}", "| Z2 length t 1200-end: least, most, ratio", X.min(), X.max(), round(X.max() / X.min(), 2), "settled" if X.max() / X.min() <= 1.25 else "not settled")
print("time: length, taiji, roundness, extent/box, thread"); [print("  ", 117 + j, L[j], round(float(np.mean(r["ok"][j:j + 100])), 2), round(float(np.median(r["round"][j:j + 100])), 2), r["ext"][j], r["thread"][j]) for j in range(0, len(L), 100)]
print("lines in the box, every 200:", [t[1:] for t in b["total"][::200]]); print("later long rings:", [(q["t0"], len(q["L"]), q["how"], q["L"][0], q["L"][-1], q["end"]) for q in b["rings"] if q["t0"] > 1200 and len(q["L"]) >= 60])
