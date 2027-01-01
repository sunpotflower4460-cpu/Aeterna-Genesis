"""why2.py : post hoc. For the eight read rings and their twins: food in the body, cells, and gap at the first and last full beat; and over all full beats of both worlds, what goes with the gap."""
import numpy as np
from scipy.stats import spearmanr
from forward import beats, H
T=[((229801,0),(229801,0)),((229801,3),(229801,4)),((229801,4),(229801,3)),((229801,8),(229801,8)),((229803,1),(229803,2)),((229803,5),(229803,5)),((229804,4),(229804,5)),((229807,0),(229807,2))]
def full(p):
    R={}
    for v in beats(H/"twins",p):
        k=v["k"]
        if k<4 or k+18>=v["n"] or v["kind"]!="ring" or np.ptp(v["x"][max(0,k-5):k+12])<.5 or not v["gap"] or v["gap"]<120: continue
        R.setdefault((v["seed"],v["i"]),[]).append([300+4*k,v["d"][k-3],v["A"][k-3],v["z"][k-3],v["x"][k:k+12].max(),v["gap"]])
    return {k:np.array(q,float) for k,q in R.items()}
P,Z=full("pull_"),full("none_")
for a,b in T:
    q=P[a][P[a][:,1]>=1.5]; w=Z[b]; i=[np.abs(w[:,0]-t).argmin() for t in (q[0,0],q[-1,0])]
    print(a,"gap %d>%d food %.2f>%.2f cells %d>%d peak %.1f>%.1f | twin gap %d>%d food %.2f>%.2f cells %d>%d peak %.1f>%.1f"%(q[0,5],q[-1,5],q[0,2],q[-1,2],q[0,3],q[-1,3],q[0,4],q[-1,4],w[i[0],5],w[i[1],5],w[i[0],2],w[i[1],2],w[i[0],3],w[i[1],3],w[i[0],4],w[i[1],4]))
for n,R in (("pull",P),("none",Z)):
    M=np.vstack([q for q in R.values()]); print(n,len(M),"beats, rank corr of gap with",{k:round(spearmanr(M[:,j],M[:,5])[0],2) for j,k in enumerate(("time","depth","food","cells","peak"))})
