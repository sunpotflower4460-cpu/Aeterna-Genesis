"""after2.py : post-hoc. what one beat does to the place: depth 24 before a rise, at its nearest within 60, 100 after; and the 100 before. Only depth 2.5-9 before the beat, track goes on, no other rise within -60..+110"""
import json, numpy as np
from pathlib import Path
from edge_own import own
from move import deep
for w in ("lean_pull0.1","rich_pull0.03"):
    V=[]
    for f in sorted(Path("evidence").glob(w+"*.json")):
        r=json.loads(f.read_text())
        for i,b in enumerate(r["bodies"]):
            z=np.array(b["cells"],float); 
            if z[0]>=2000 or len(z)<200: continue
            j=np.where(z[1:]>1.5*z[:-1])[0]; n=int(j[0])+1 if len(j) else len(z); d=deep(np.array(b["c"][:n])); x=b["X"][:n]; s=(np.asarray(own.rises(list(x),0))/4).astype(int)
            for k in s:
                if k<31 or k+30>=n or not 2.5<=d[k-6]<=9 or any(-15<=q-k<=27 and q!=k for q in s) or np.ptp(x[k-5:k+15])<.3: continue
                V.append((r["params"]["seed"],i,b["kind"][min(k//5,len(b["kind"])-1)],d[k-31]-d[k-6],d[k-6]-d[k-6:k+15].min(),d[k-6]-d[k+25],z[k-6],z[k+25]))
    print(w,"beats",len(V),"bodies",len({v[:2] for v in V}),"whites",len({v[0] for v in V}))
    for k in ("ball","ring"):
        q=[v for v in V if v[2]==k]
        if q: a=np.array([v[3:] for v in q]); print("  ",k,len(q),"median: 100 before the beat +%.2f towards food, jump +%.2f, after 124 in all %+.2f | ended further back than before the beat: %d of %d"%(*np.median(a[:,:3],0),(a[:,2]<0).sum(),len(a)))
