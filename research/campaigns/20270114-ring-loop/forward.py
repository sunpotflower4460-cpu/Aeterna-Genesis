"""forward.py : do rings travel towards the food mostly while they flash (-12..+68) or between flashes? Rings of no-beat worlds at the same depth too. Old boxes and scouting only, not evidence."""
import json, sys, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"20270113-loop")); from old import beats, N
L=H.parent/"20270113-loop"/"evidence"; Q=H.parent/"20270112-push-edge"/"evidence"
def steps(d,p):
    out=[]
    for v in beats(d,p):
        k=v["k"]; g=v["gap"]
        if not g or k<4 or v["kind"]!="ring" or np.ptp(v["x"][max(0,k-5):k+12])<.3 or g<100: continue
        e=k+g//4-3
        if k+g//4>=v["n"] or v["d"][k-3]<2: continue
        m=k+17; out.append((v["d"][k-3],v["d"][k-3]-v["d"][min(m,e)],80,v["d"][min(m,e)]-v["d"][e],max(0,(e-m)*4),g,v["case"],v["i"],v["x"][k:k+12].max()))
    return out
def quiet(d,p):
    out=[]
    for f in sorted(Path(d).glob(p+"*.json")):
        r=json.loads(f.read_text())
        for i,b in enumerate(r["bodies"]):
            n=0
            while n<len(b["kind"]) and b["kind"][n]=="ring": n+=1
            n*=5; c=np.array(b["c"][:n]); 
            if n<100: continue
            q=c%N; D=np.minimum(q,N-q).min(1); x=np.array(b["X"][:n])
            for a in range(0,n-50,50):
                if x[a:a+50].max()<.3 and D[a]>=2 and D[a]<=9: out.append((D[a],(D[a]-D[a+50])/2,r["case"],i,np.interp(a,5*np.arange(len(b["A"])),b["A"])))
    return out
if __name__=="__main__":
    for d,p in ((Q,"lean_none"),(L,"lean_pull0.07"),(L,"lean_pull0.1"),(H/"scout","DF3_A8"),(H/"scout","DF3_A7")):
        s=steps(d,p)
        if s:
            a=np.array([x[:6] for x in s],float); sh=a[:,4]>=20
            print(d.parent.name[9:],p,len(s),"beats of",len({x[6:8] for x in s}),"rings: median depth %.1f | step in the flash window %+.2f (speed per 100 %.2f) | between %+.2f (speed %.2f)"%(np.median(a[:,0]),np.median(a[:,1]),np.median(a[:,1])/.8,np.median(a[:,3][sh]) if sh.any() else 0,np.median(a[sh,3]/a[sh,4])*100 if sh.any() else 0))
        q=quiet(d,p)
        if q: print("    quiet rings, same place range: %d pieces of 200 of %d rings, median depth %.1f, speed per 100 %.2f (10-90 %% %.2f %.2f), food %.2f"%(len(q),len({x[2:4] for x in q}),np.median([x[0] for x in q]),np.median([x[1] for x in q]),*np.quantile([x[1] for x in q],[.1,.9]),np.median([x[4] for x in q])))
    for d,p in ((L,"still"),(Q,"still"),(Q,"none")):
        q=quiet(d,p)
        if q: print("NO BEAT",d.parent.name[9:],p,len(q),"pieces",len({x[2:4] for x in q}),"rings speed per 100 %.2f (%.2f %.2f) depth %.1f"%(np.median([x[1] for x in q]),*np.quantile([x[1] for x in q],[.1,.9]),np.median([x[0] for x in q])))
