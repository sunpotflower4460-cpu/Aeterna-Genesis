"""after3.py : post-hoc. L3 again without bodies whose flashes have double peaks: the main period from the autocorrelation of X, and L3 on balls only"""
import json, numpy as np
from pathlib import Path
from edge import own
def ac(x):
    x=x-x.mean(); n=len(x); c=np.correlate(x,x,"full")[n-1:]/(np.arange(n,0,-1)); c/=c[0]; k=[i for i in range(12,n//2) if c[i]>=c[i-1] and c[i]>=c[i+1] and c[i]>.2]
    return 4*max(k,key=lambda i:c[i]) if k else np.nan
for f in sorted(Path("evidence").glob("lean*.json")):
    r=json.loads(f.read_text()); q=[]
    for b in r["bodies"]:
        if b["end"]!="kept" or b["kind"] not in("ring","ball") or b["cells"][-1]>=1300: continue
        x=np.array(b["X"])[-375:]; s=own.rises(x,0)
        if len(s)>=3 and np.ptp(x[-200:])>=.1:
            g=np.diff(s); q.append((round(float(g[-3:].mean())),round(float(np.median(g))),ac(x),b["kind"],round(float(g.std()/g.mean()),2)))
    q.sort(); w=[z for z in q if z[0]>=100]; ba=[z[0] for z in q if z[3]=="ball"]; md=[z[1] for z in q if z[0]>=100]
    print(r["case"],"registered %.2f"%(q[-1][0]/q[0][0]),"| without <100: %.2f"%(w[-1][0]/w[0][0]),"| medians without: %.2f"%(max(md)/min(md)),"| balls",len(ba),"%.2f"%(max(ba)/min(ba)) if len(ba)>1 else "", "|",[z for z in q if z[0]<125])
