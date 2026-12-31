"""after2.py : post-hoc (not registered). Do beats slow down with time, does food fall with them, pairs by white, old world on the same whites"""
import json, numpy as np
from pathlib import Path
from collections import defaultdict
from edge import own
R=[json.loads(f.read_text()) for f in sorted(Path("evidence").glob("*.json"))]
L=[];N=defaultdict(int)
for r in R:
    f,m,_=r["case"].split("-")
    for b in r["bodies"]:
        if b["end"]!="kept" or b["kind"] not in("ring","ball") or b["cells"][-1]>=1300: continue
        x=np.array(b["X"]);n=len(x);s=np.array(own.rises(x,0))+2200-4*(n-1) if len(own.rises(x,0)) else np.array([]);s=s[s>500] if len(s) else s
        A=np.array(b["A"]);ta=2200-20*(len(A)-1-np.arange(len(A)));w=float(np.ptp(x[-375:]))
        late=[float(np.ptp(x[-300:])),len(s[s>700])]
        cls="flashes" if w>=.1 and len(s[s>700])>=3 else "very slow" if w>=.1 and len(s[s>700])>=1 else "still"
        N[f,b["kind"],cls]+=1
        if len(s)>=5: g=np.diff(s); L.append((f,b["kind"],r["params"]["seed"],m,g[:2].mean(),g[-2:].mean(),A[(ta>600)&(ta<900)].mean(),A[ta>1900].mean(),w))
print(dict(N))
for f in("lean","rich"):
    for k in("ring","ball"):
        q=[z for z in L if z[0]==f and z[1]==k]
        if q: a=np.array([z[5]/z[4] for z in q]);e=np.array([z[7]/z[6] for z in q]);sp=np.array([z[5] for z in q]);print(f,k,len(q),"last/first spacing median %.2f range %.2f-%.2f, slower by >5%%: %d | food late/early median %.3f (%.3f-%.3f) | spacing now %.0f-%.0f median %.0f"%(np.median(a),a.min(),a.max(),(a>1.05).sum(),np.median(e),e.min(),e.max(),sp.min(),sp.max(),np.median(sp)))
print("old world, same six whites: spacing of rings and small balls")
for c in("20270109-one-ring","20270110-bag"):
    for f in sorted(Path("../"+c+"/evidence").glob("b002-*.json")):
        r=json.loads(f.read_text());sd=r["params"]["seed"]
        if sd not in {q["params"]["seed"] for q in R}: continue
        try: v=[float(np.mean([q["spacing"] for q in b["beats"][-5:]])) for b in r["bodies"] if b["end"]=="kept" and b["kind"] in("ring","ball") and b["cells"][-1]<1300 and len(b["beats"])>5]
        except Exception as e: print(sd,"different record",repr(e),list(r["bodies"][0]) if "bodies" in r else list(r));continue
        print(sd,len(v),"fastest %.1f slowest %.1f ratio %.3f"%(min(v),max(v),max(v)/min(v)) if v else "none")
