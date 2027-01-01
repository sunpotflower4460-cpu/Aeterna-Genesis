"""lines.py : reading for the registered lines. FLASH = a rise where mean X of the body swings >= .5 within -20..+40. Balls: kind ball, < 700 cells."""
import json, numpy as np
from pathlib import Path
from old import beats, P, deep, own
from scipy.stats import spearmanr
def flashes(d,w,kind="ball"):
    B={}
    for v in beats(d,w):
        k=v["k"]
        if k<6 or np.ptp(v["x"][max(0,k-5):k+10])<.5: continue
        B.setdefault((v["case"],v["i"]),[]).append(v)
    o=[]
    for key,q in B.items():
        for a,v in enumerate(q):
            k=v["k"]; kd=v["kind"]
            if kd!=kind or (kind=="ball" and v["z"][k]>=700) or k+30>=v["n"]: continue
            g=4*(q[a+1]["k"]-k) if a+1<len(q) else None
            o.append(dict(case=v["case"],seed=v["seed"],i=v["i"],t=300+4*k,left=4*(v["n"]-k),d0=float(v["d"][k-6]),back=float(v["d"][k+25]-v["d"][k-6]),A0=float(v["A"][max(0,k-12):k-4].mean()),A1=float(v["A"][k+15:k+31].mean()),gap=g,order=a,total=len(q)))
    return o
def still_map(S,lo=.19):
    """gap of balls that hardly move, against food: median of the 9 nearest in log food. Below lo they hardly ever flash -> nan"""
    a=np.log([s["A1"] for s in S]); g=np.array([s["gap"] for s in S],float); return lambda x: np.nan if x<lo else float(np.median(g[np.argsort(abs(a-np.log(x)))[:9]]))
def partial(x,y,z):
    R=lambda q:np.argsort(np.argsort(q)).astype(float); M=np.c_[np.ones(len(x)),R(z)]; e=lambda q:R(q)-M@np.linalg.lstsq(M,R(q),rcond=None)[0]; return float(np.corrcoef(e(x),e(y))[0,1])
if __name__=="__main__":
    S=[s for d in (P/"evidence","pilots") for s in flashes(d,"lean_none0.002") if s["gap"]]
    b=sorted((round(s["A1"],2),s["gap"]) for s in S if s["A1"]<.45); print("still balls, food and gap below .45:",b)
    f=still_map(S)
    for nm,d,w in (("20270112",P/"evidence","lean_pull0.1"),("pilots","pilots","lean_pull")):
        q=[v for v in flashes(d,w) if v["gap"] and v["d0"]>=2.5]; x=lambda k:np.array([v[k] for v in q]); print(nm,len(q),"back-gap rank %.2f, place taken out %.2f"%(spearmanr(x("back"),x("gap"))[0],partial(x("back"),x("gap"),x("d0"))),"first flash of each only:",len(u:=[v for v in q if v["order"]==0]),"%.2f"%partial(np.array([v["back"] for v in u]),np.array([v["gap"] for v in u]),np.array([v["d0"] for v in u])))
        m=np.array([(v["gap"],f(v["A0"]),f(v["A1"])) for v in q]); k=np.isfinite(m).all(1); print("   map: n",k.sum(),"median |log error| before %.2f after %.2f"%tuple(np.median(abs(np.log(m[k][:,:1]/m[k][:,1:])),0)),"| food after < .19:",(~k).sum(),"gaps",sorted(m[~k][:,0]))
        r=[v for v in flashes(d,w,"ring") if v["gap"] and v["d0"]>=2.5]; print("   rings",len(r),"back median %.2f"%np.median([v["back"] for v in r]),"gaps 10-90%%: %s; balls %s"%(np.quantile([v["gap"] for v in r],(.1,.9)),np.quantile(x("gap"),(.1,.9))))
        al=flashes(d,w); B={}
        for v in al: B.setdefault((v["case"],v["i"]),[]).append(v)
        for key,z in B.items():
            z=[v for v in z if v["d0"]>=2.5]
            if z: print("   ",*key,[(v["t"],round(v["d0"],1),round(v["back"],1),v["gap"]) for v in z])
