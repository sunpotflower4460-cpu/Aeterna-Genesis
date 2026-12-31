"""one row per body: quiet at first? how far to the edge? beats at the end?"""
import json, sys, numpy as np
from pathlib import Path
from edge_own import own
from move import deep
def rows(d, pat="*"):
    Q=[]
    for f in sorted(Path(d).glob(pat+".json")):
        r=json.loads(f.read_text())
        for b in r["bodies"]:
            z=np.array(b["cells"],float); j=np.where(z[1:]>1.5*z[:-1])[0]; n=int(j[0])+1 if len(j) else len(z); end="taken in" if len(j) else b["end"]   # stop reading where a bigger body takes it in
            x=np.array(b["X"][:n]); m=max(1,(n+4)//5); AA=np.array(b["A"][:m])
            if n<200 or b["cells"][0]>=2000: continue          # followed for >= 800
            c=np.array(b["c"][:n]); q=deep(c); e=slice(-150,None); s=own.rises(list(x),0); s=np.asarray(s)/4 if len(s) else np.array([])
            quiet=np.ptp(x[:75])<.1; last=(s>=n-200); beat=np.ptp(x[e])>=.1 and last.sum()>=2
            Q.append(dict(case=r["case"],world=r["case"].split("_")[0]+"_"+r["case"].split("_")[1],seed=r["params"]["seed"],kind0=b["kind"][0],kind1=b["kind"][m-1],end=end,n=4*n,d0=float(q[:25].mean()),d1=float(q[-25:].mean()),out=float(q[:25].mean()-q[-25:].mean()),quiet=bool(quiet),beat=bool(beat),swing=float(np.ptp(x[e])),A0=float(np.mean(b["A"][:5])),A1=float(AA[-5:].mean()),c0=b["cells"][0],c1=b["cells"][n-1],on=float(300+4*s[0]) if len(s) else None,rises=[float(300+4*v) for v in s],Aon=float(np.interp(4*s[0],20*np.arange(len(AA)),AA)) if len(s) else None,don=float(np.interp(4*s[0],4*np.arange(n),q)) if len(s) else None,spacing=float(4*np.median(np.diff(s[last]))) if last.sum()>=2 else None))
    return Q
if __name__=="__main__":
    for q in sorted(rows(sys.argv[1]),key=lambda q:(q["world"],-q["out"])): print("%-15s %d %-4s>%-4s %-6s %4d depth %4.1f>%4.1f out %5.1f quiet %d beat %d swing %.2f A %.2f>%.2f cells %d>%d"%(q["world"],q["seed"],q["kind0"],q["kind1"],q["end"],q["n"],q["d0"],q["d1"],q["out"],q["quiet"],q["beat"],q["swing"],q["A0"],q["A1"],q["c0"],q["c1"]),q["on"],q["spacing"])
