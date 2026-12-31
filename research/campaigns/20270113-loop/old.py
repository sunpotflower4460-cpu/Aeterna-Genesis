"""old.py : looks again at the 44 boxes of 20270112 (not evidence): what happens around one beat, and does the way back go with the next gap?"""
import json, sys, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
H=Path(__file__).resolve().parent; P=H.parent/"20270112-push-edge"; sys.path.insert(0,str(P)); from edge_own import own; from move import deep, N
def beats(d,w):
    V=[]
    for f in sorted(Path(d).glob(w+"*.json")):
        r=json.loads(f.read_text())
        for i,b in enumerate(r["bodies"]):
            z=np.array(b["cells"],float)
            if z[0]>=2000 or len(z)<100: continue
            j=np.where(z[1:]>1.5*z[:-1])[0]; n=int(j[0])+1 if len(j) else len(z); c=np.array(b["c"][:n]); q=c%N; D=np.minimum(q,N-q); ax=D.argmin(1); d=D.min(1); sg=np.where(q<N/2,-1,1); x=np.array(b["X"][:n]); s=(np.asarray(own.rises(list(x),0))/4).astype(int)
            gx=np.array(b["gX"][:n]); g=gx[np.arange(n),ax]*sg[np.arange(n),ax]; A=np.interp(np.arange(n),5*np.arange(len(b["A"])),b["A"])
            for a,k in enumerate(s):
                nx=s[a+1] if a+1<len(s) else None; V.append(dict(case=r["case"],seed=r["params"]["seed"],i=i,k=int(k),n=n,kind=b["kind"][min(k//5,len(b["kind"])-1)],d=d,g=g,x=x,A=A,z=z[:n],gap=None if nx is None else 4*int(nx-k),prev=None if a==0 else 4*int(k-s[a-1])))
    return V
if __name__=="__main__":
    V=beats(P/"evidence","lean_pull0.1")
    for kd in ("ball","ring"):
        q=[v for v in V if v["kind"]==kd and v["k"]>=20 and v["k"]+30<v["n"] and 2.5<=v["d"][v["k"]-6]<=9 and (v["prev"] or 999)>100 and (v["gap"] or 999)>124]
        print(kd,len(q),"beats; around a beat, medians: t-rise | nearer than before | slope of X to the edge | X | A | cells")
        for t in range(-20,31,2): f=lambda k:np.median([v[k][v["k"]+t] for v in q]); print("  %4d  %+.2f  %+.4f  %.2f  %.3f %4d"%(4*t,np.median([v["d"][v["k"]-6]-v["d"][v["k"]+t] for v in q]),f("g"),f("x"),f("A"),f("z")))
        w=[v for v in q if v["gap"]]
        if len(w)>5:
            back=np.array([v["d"][v["k"]+25]-v["d"][v["k"]-6] for v in w]); g=np.array([v["gap"] for v in w]); d0=np.array([v["d"][v["k"]-6] for v in w]); d1=back+d0
            print("  next gap known",len(w),"| rank corr gap with: way back %.2f, place before %.2f, place after %.2f"%(spearmanr(back,g)[0],spearmanr(d0,g)[0],spearmanr(d1,g)[0]))
            R=lambda y:np.argsort(np.argsort(y)).astype(float); M=np.c_[np.ones(len(w)),R(d0)]; e=lambda y:R(y)-M@np.linalg.lstsq(M,R(y),rcond=None)[0]; print("  way back and gap, place before taken out: %.2f"%np.corrcoef(e(back),e(g))[0,1])
            for v,a,b_ in sorted(zip(w,back,g),key=lambda t:t[1]): print("     %s.%d d %.1f back %+.1f gap %d prev %s"%(v["case"][-6:],v["i"],v["d"][v["k"]-6],a,b_,v["prev"]))
