"""test.py [PULL_DIR PULL_PATTERN STILL_DIR STILL_PATTERN] : the registered lines P1-P5 (PLAN.json)"""
import sys, json, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
from lines import flashes, still_map, partial, P, deep
a=sys.argv[1:] or ["evidence","lean_pull","evidence","still_pull"]; D,w,E,s=a
S=[q for d in (P/"evidence","pilots") for q in flashes(d,"lean_none0.002") if q["gap"]]; f=still_map(S)   # fixed before the run
F=[v for v in flashes(D,w) if v["d0"]>=2.5]; q=[v for v in F if v["gap"]]; x=lambda k,z=None:np.array([v[k] for v in (z or q)],float); W=lambda z:len({v["seed"] for v in z})
R=[json.loads(p.read_text())["ok"] for p in Path(D).glob("*.json")]; print(len(R),"boxes, all ok:",all(R))
u=[v for v in q if v["order"]==0]; c=partial(x("back"),x("gap"),x("d0")); c1=partial(x("back",u),x("gap",u),x("d0",u)); print("P1 MAIN way back against next gap, place before taken out: %d flashes of %d balls, %d whites: %.2f (plain %.2f); first flash of each ball only, %d: %.2f | no next flash before the end: %d ->"%(len(q),len({(v["case"],v["i"]) for v in q}),W(q),c,spearmanr(x("back"),x("gap"))[0],len(u),c1,len(F)-len(q)),"THE FURTHER BACK, THE LATER THE NEXT BEAT" if len(q)>=25 and W(q)>=6 and c>=.7 and c1>=.5 else "NOT SHOWN")
r=[(v["back"],v["gap"]/f(v["A0"])) for v in q if np.isfinite(f(v["A0"]))]; b=np.array([y for z,y in r if z>=1.5]); g=np.array([y for z,y in r if z<=-1]); print("P2 next gap / gap of a ball that stays where this one was: thrown back >= 1.5: n %d, >= 1.5 in %d, median %.2f | gone forward >= 1: n %d, <= 1 in %d, median %.2f ->"%(len(b),(b>=1.5).sum(),np.median(b) if len(b) else np.nan,len(g),(g<=1).sum(),np.median(g) if len(g) else np.nan),"THE PLACE AFTER THE BEAT SETS THE NEXT" if len(b)>=10 and len(g)>=8 and (b>=1.5).mean()>=.8 and (g<=1).mean()>=.8 else "not shown")
m=[]
for p in sorted(Path(E).glob(s+"*.json")):
    for o in json.loads(p.read_text())["bodies"]:
        z=np.array(o["cells"],float)
        if len(z)<100 or z[0]>=2000: continue
        j=np.where(z[1:]>1.5*z[:-1])[0]; n=int(j[0])+1 if len(j) else len(z); d=deep(np.array(o["c"][:n])); k=[d[t+31]-d[t] for t in range(n-31) if 2.5<=d[t]<=9 and z[t]<700]
        if len(k)>=40: m.append((p.stem[-6:],round(float(max(k)),2)))
h=sum(v["back"]>=.5 for v in F); print("P3 no-beat world, balls on their way:",len(m),"largest way back of each",m,"| with the beat: flashes that end >= .5 further back: %d of %d ->"%(h,len(F)),"ONLY THE BEAT THROWS BACK" if len(m)>=4 and max(v for _,v in m)<.5 and h>=.4*len(F) else "not shown")
G=[v for v in flashes(D,w,"ring") if v["d0"]>=2.5]; gg=[v["gap"] for v in G if v["gap"]]; t=lambda z:np.quantile(z,.9)/np.quantile(z,.1); print("P4 rings: %d flashes, %d rings, median way back %.2f, >= .5 back %d; spread of gaps (90%%/10%%) rings %.2f balls %.2f ->"%(len(G),len({(v["case"],v["i"]) for v in G}),np.median([v["back"] for v in G]),sum(v["back"]>=.5 for v in G),t(gg),t(x("gap"))),"RINGS ARE NOT THROWN BACK" if len(G)>=10 and np.median([v["back"] for v in G])<=0 and t(gg)<t(x("gap")) else "not shown")
B={}
for v in F: B.setdefault((v["case"],v["i"]),[]).append(v)
n2=[(z[0]["back"],z[1]["back"]) for z in B.values() if len(z)>1]; print("P5 second throw smaller than the first: %d of %d | flashes at depth >= 2.5 per ball"%(sum(y<k for k,y in n2),len(n2)),sorted((len(z) for z in B.values()),reverse=True))
for k,z in B.items(): print("    ",*k,[(v["t"],round(v["d0"],1),round(v["back"],1),v["gap"]) for v in z])
