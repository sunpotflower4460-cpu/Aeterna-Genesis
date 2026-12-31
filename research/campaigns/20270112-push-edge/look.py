"""look.py DIR : speed of each body against the slope of X across it (law on paper: v = c b slope, along the slope)"""
import json,sys,numpy as np
from pathlib import Path
for f in sorted(Path(sys.argv[1]).glob("*.json")):
    r=json.loads(f.read_text())
    if not r["bodies"] or "gX" not in r["bodies"][0] : continue
    b_=r["params"]["b"]; V=[];G=[];GA=[]
    for b in r["bodies"]:
        c=np.array(b["c"]);g=np.array(b["gX"]);ga=np.array(b["gA"]);n=len(c)
        for s in range(0,n-75,75):   # 300 time
            V.append((c[s+75]-c[s])/300);G.append(g[s:s+75].mean(0));GA.append(ga[s//5:s//5+15].mean(0))
    if not V: continue
    V,G,GA=map(np.array,(V,G,GA)); sl=float((V*G).sum()/(G*G).sum()/b_); cc=float((V*G).sum()/np.sqrt((V*V).sum()*(G*G).sum()))
    print(r["case"],"pieces",len(V),"| v/(b slope X) %.2f, cos-weighted corr %.2f | with slope A %.2f corr %.2f"%(sl,cc,(V*GA).sum()/(GA*GA).sum()/b_,(V*GA).sum()/np.sqrt((V*V).sum()*(GA*GA).sum())),"| median path per 300: %.2f cells"%np.median(np.linalg.norm(V,axis=1)*300))
