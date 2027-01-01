"""shorten.py : per ring, while it is a ring: full beats (swing >= .3, gap >= 90 and not a half beat), travel and how the gap changes from first to last. Old boxes and scouting only."""
import sys, numpy as np
from forward import beats, H, L, Q
def rings(d,p,least=3,deep=1.5):
    B={}
    for v in beats(d,p):
        k=v["k"]
        if k<4 or k+12>=v["n"] or v["kind"]!="ring" or not v["gap"] or np.ptp(v["x"][max(0,k-5):k+12])<.3 or v["d"][k-3]<deep: continue
        B.setdefault((v["case"],v["i"]),[]).append((300+4*k,v["d"][k-3],v["d"][k-3]-v["d"][min(k+17,k+v["gap"]//4-3)],v["gap"],v["A"][k-3],v["x"][k:k+12].max()))
    return {k:np.array(q,float) for k,q in B.items() if len(q)>=least}
if __name__=="__main__":
    for d,p in [(Q,"lean_none"),(Q,"lean_pull0.07"),(Q,"lean_pull0.1"),(L,"lean_pull0.07"),(L,"lean_pull0.1"),(H/"scout","DF3_A8"),(H/"scout","none"),(H/"scout","pull")]:
        R=rings(d,p); print("##",d.parent.name[9:],p,len(R),"rings; median last/first gap %.2f, median travel %.1f"%(np.median([q[-1,3]/q[0,3] for q in R.values()]),np.median([q[0,1]-q[-1,1] for q in R.values()])) if R else "")
        for k,q in R.items(): print("  ",k,len(q),"depth %.1f>%.1f, steps %.2f, food %.2f>%.2f gaps"%(q[0,1],q[-1,1],q[:,2].mean(),q[0,4],q[-1,4]),q[:,3].astype(int).tolist()[:14])
