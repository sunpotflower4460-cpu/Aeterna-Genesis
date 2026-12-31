"""after.py : post-hoc (not registered)"""
import json, numpy as np
from pathlib import Path
from collections import defaultdict, Counter
from read import rows
from move import deep
Q=rows("evidence"); w=lambda s:[q for q in Q if q["world"]==s]
R={json.loads(f.read_text())["case"]:json.loads(f.read_text()) for f in Path("evidence").glob("*.json")}
L=w("lean_pull0.1"); mv=[q for q in L if q["quiet"] and q["out"]>=5]
print("1. N1's movers by where they are at the end: ",{k:"%d of %d beat"%(sum(q["beat"] for q in v),len(v)) for k,v in (("depth<3",[q for q in mv if q["d1"]<3]),("3-5",[q for q in mv if 3<=q["d1"]<5]),(">=5",[q for q in mv if q["d1"]>=5]))})
print("   movers without 'beat':",[(q["kind0"],q["kind1"],round(q["d1"],1),round(q["A1"],2),"swing %.2f"%q["swing"]) for q in mv if not q["beat"]])
print("   per white, movers that beat / movers, stayers (<2) that beat / stayers:",{s:("%d/%d"%(sum(q["beat"] for q in mv if q["seed"]==s),sum(q["seed"]==s for q in mv)),"%d/%d"%(sum(q["beat"] for q in L if q["seed"]==s and q["quiet"] and q["out"]<2),sum(q["seed"]==s and q["quiet"] and q["out"]<2 for q in L))) for s in sorted({q["seed"] for q in L})})
def gaps(q): return np.diff(q["rises"])
print("2. low food pull: first two gaps against last two, bodies with >= 5 beats and way >= 3")
v=[(q,gaps(q)) for q in L if q["out"]>=3 and len(q["rises"])>=5]
for q,g in v: print("   %-4s>%-4s %d depth %.1f>%.1f first at %.1f A %.2f gaps"%(q["kind0"],q["kind1"],q["seed"],q["d0"],q["d1"],q["don"],q["Aon"]),np.round(g).astype(int).tolist())
print("3. rings that are still rings at the end of their track (start ring, single world):")
for s in sorted({q["world"] for q in Q}):
    for nm,v in (("start depth>=5",[q for q in w(s) if q["kind0"]=="ring" and q["d0"]>=5]),("<5",[q for q in w(s) if q["kind0"]=="ring" and q["d0"]<5])):
        print("  ",s,nm,"ring",sum(q["kind1"]=="ring" for q in v),"of",len(v),"| not joined:",sum(q["kind1"]=="ring" for q in v if q["end"]=="kept"),"of",sum(q["end"]=="kept" for q in v))
print("4. ends of the tracks by world",{s:dict(Counter(q["end"] for q in w(s))) for s in sorted({q["world"] for q in Q})})
print("5. low food pull, bodies that end within depth 1: cells start>end, spacing"); print("  ",sorted((q["kind1"],round(q["spacing"])) for q in L if q["d1"]<=1 and q["spacing"]))
print("6. high food: N4 bodies, swing of X by 200, depth, A")
for q in w("rich_pull0.03"):
    if q["out"]>=5 and q["d1"]<=1.5:
        for b in R[q["case"]]["bodies"]:
            z=deep(np.array(b["c"]))
            if abs(z[:25].mean()-q["d0"])<1e-6: x=np.array(b["X"]); print("  ",q["case"],q["kind0"],q["kind1"],[(300+4*a,round(float(z[a:a+50].mean()),1),round(float(np.ptp(x[a:a+50])),2)) for a in range(0,len(x)-25,50)],"rises",[int(t) for t in q["rises"]])
print("7. speed towards the edge (cells per 100), start depth>=5, first 600 of the track: ",{s:(len(v),round(float(np.median(v)),2)) for s in ("lean_pull0.1","still_pull0.1") if (v:=[ -np.polyfit(np.arange(150)*.04,deep(np.array(b["c"]))[:150],1)[0] for k,r in R.items() if k.startswith(s) for b in r["bodies"] if len(b["c"])>=200 and b["cells"][0]<2000 and deep(np.array(b["c"]))[:25].mean()>=5])})
