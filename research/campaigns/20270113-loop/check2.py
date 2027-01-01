import json, numpy as np
from pathlib import Path
from old import beats, P, deep
print("no-beat world: largest way back within 124 on the way (balls, depth 2.5-9), cells")
def back(f):
    o=[]
    r=json.loads(f.read_text())
    for b in r["bodies"]:
        z=np.array(b["cells"],float)
        if len(z)<100 or z[0]>=2000: continue
        j=np.where(z[1:]>1.5*z[:-1])[0]; n=int(j[0])+1 if len(j) else len(z); d=deep(np.array(b["c"][:n])); kd=b["kind"][min(n//5,len(b["kind"])-1)]
        w=[(d[k+31]-d[k]) for k in range(0,n-31) if 2.5<=d[k]<=9 and z[k]<700]
        if len(w)>=40: o.append((round(max(w),2),round(float(np.median(w)),2),kd,len(w)))
    return o
for w in ("still_pull0.1*",): 
    for f in list(sorted((P/"evidence").glob(w+".json")))+sorted((P/"pilots").glob(w+".json")):
        if back(f): print("  ",f.stem,back(f))
# map from still balls
E11=P.parent/"20270111-edge-food"/"evidence"; M=[]
from old import own
for f in sorted(E11.glob("lean*.json")):
    r=json.loads(f.read_text())
    for b in r["bodies"]:
        if b["kind"]!="ball" or b["end"]!="kept" or b["cells"][-1]>700: continue
        s=np.asarray(own.rises(b["X"],0)); A=np.array(b["A"]); ta=20*np.arange(len(A)) if len(A)*5>=len(b["X"])-5 else None
        if len(s)<2: continue
        tt=4*len(b["X"]); off=tt-20*len(A)
        for a,c in zip(s,s[1:]):
            if a<300: continue
            k=int((a+90-off)/20); 
            if 0<=k<len(A)-1: M.append((A[max(0,k-1):k+2].mean(),c-a,(r["params"]["seed"],r["case"],b["at"][0])))
def st(d,w):
    o=[]
    for v in beats(d,w):
        if v["kind"]=="ball" and v["gap"] and v["z"][v["k"]]<700: o.append((v["A"][v["k"]+15:v["k"]+31].mean(),v["gap"],(v["case"],v["i"])))
    return o
M+=st(P/"evidence","lean_none0.002")+st(Path("pilots"),"lean_none0.002"); M=np.array([(a,g) for a,g,_ in M]); print("still balls' gaps:",len(M))
e=[.14,.17,.19,.21,.23,.25,.27,.29,.31,.34,.38,.43,.48,.55]
for a,b in zip(e,e[1:]):
    q=M[(M[:,0]>=a)&(M[:,0]<b)]; print("  A %.2f-%.2f n %3d gap median %s  (%s-%s)"%(a,b,len(q),*(np.round(np.quantile(q[:,1],(.5,.1,.9))) if len(q) else ("-","-","-"))))
def f(a): d=abs(np.log(M[:,0])-np.log(a)); i=np.argsort(d)[:9]; return float(np.median(M[i,1]))
for nm,V in (("20270112",beats(P/"evidence","lean_pull0.1")),("pilots",beats("pilots","lean_pull"))):
    q=[v for v in V if v["kind"]=="ball" and v["gap"] and v["gap"]>=100 and v["k"]>=20 and v["d"][v["k"]-6]>=2.5 and v["z"][v["k"]]<700]
    o=[]
    for v in q:
        k=v["k"]; A1=v["A"][k+15:k+31].mean(); A0=v["A"][max(0,k-12):k-4].mean(); dd=v["d"][min(v["n"]-1,k+25)]-v["d"][k-6]; o.append((dd,A0,A1,v["gap"],f(A0),f(A1)))
    o=np.array(o); er=lambda c:np.median(abs(np.log(o[:,3]/o[:,c]))); print(nm,len(o),"median error (log) from food before %.2f, food after %.2f"%(er(4),er(5)))
    for z in o[np.argsort(o[:,3])]: print("   back %+.1f A before %.2f after %.2f gap %4d map before %4d after %4d"%tuple(z))
