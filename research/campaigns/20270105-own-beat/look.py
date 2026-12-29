import sys, numpy as np, json, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
C="/home/user/Aeterna-Genesis/research/campaigns/"; sys.path.insert(0,C+"20270103-laws")
from lives import pieces, round_
from after import span
def one(f):
    z=np.load(f);V=z["rows"].astype(float);p=json.loads(str(z["params"]));V=V[V[:,1]>=100];q=V[V[:,10]>=15,7];free=np.median(q);live=[];out=[]
    for t in np.unique(V[:,1]):
        P=pieces(V[V[:,1]==t]);own={i:j for j,x in enumerate(P) for i in x[:,0]};new=[];tk=set();u=V[V[:,1]==t]
        def st(x):
            s=x[:,7]>=.64*free; o=u[(u[:,3]!=x[0,3])&(u[:,7]>=.64*free)]
            return (t,x[0,3],np.median(x[s,9]) if s.sum()>=3 else np.nan,s.mean(),round_(x[:,4:7],x[0,3],128),span(x[:,4:7],128) if x[0,3]<1000 else 9,np.median(o[:,9]) if len(o)>=5 else np.nan,np.median(x[s,7]) if s.sum()>=3 else np.nan)
        for c in live:
            j=[own[i] for i in c["ids"] if i in own];k=max(set(j),key=j.count) if j else None
            if j and j.count(k)>=.6*len(j) and k not in tk and P[k][0,2]==1 and .75<=P[k][0,3]/c["S"][-1][1]<=1.33: tk.add(k);c["ids"]=P[k][:,0];c["S"].append(st(P[k]));new.append(c)
            else: out.append(c)
        live=new+[dict(ids=P[k][:,0],S=[st(P[k])]) for k in range(len(P)) if k not in tk and P[k][0,2]==1]
    return [(Path(f).stem,np.array(c["S"])) for c in out+live if len(c["S"])>=30]
if __name__=="__main__":
    B="/tmp/claude-0/s/151913330947/scratchpad/base/";E=C+"20270103-laws/evidence/"
    for nm,F in (("base",sorted(Path(B).glob("*.npz"))[:32]),("B",sorted(Path(E).glob("B-*"))),("A",sorted(Path(E).glob("A-*"))[2:])):
        with ProcessPoolExecutor(2) as ex: R=[r for x in ex.map(one,F) for r in x]
        R=[(b,S[(S[:,3]>=.7)&(S[:,4]>=.6)&(S[:,5]<=.75)]) for b,S in R];R=[(b,S) for b,S in R if len(S)>=20]
        A=np.concatenate([S for _,S in R]);print("==",nm,"rings",len(R),"beat of rings %.4f, of other lines %.4f"%(np.nanmedian(A[:,2]),np.nanmedian(A[:,6])))
        for a,b in ((25,50),(50,80),(80,120),(120,180),(180,260),(260,450)):
            m=(A[:,1]>=a)&(A[:,1]<b)
            if m.sum()>=10: print("  length %3d-%3d looks %4d beat %.4f (quartiles %.4f %.4f) minus other lines %+.4f out %.3f"%(a,b,m.sum(),*np.nanpercentile(A[m,2],[50,25,75]),np.nanmedian(A[m,2]-A[m,6]),np.nanmedian(A[m,7])))
        r=[np.corrcoef(*S[np.isfinite(S[:,2])][:,[1,2]].T)[0,1] for _,S in R if np.isfinite(S[:,2]).sum()>=20];print("  within one ring, correlation of length and beat: median %.2f, negative in %d of %d"%(np.nanmedian(r),sum(x<0 for x in r),len(r)))
