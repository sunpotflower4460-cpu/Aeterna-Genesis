import json,sys,numpy as np
from pathlib import Path
from edge_own import own
from move import deep
for nm in sys.argv[1:]:
    r=json.loads(Path(nm).read_text())
    for i,b in enumerate(r["bodies"]):
        q=deep(np.array(b["c"]));n=len(q);x=np.array(b["X"])
        if n<200 or b["cells"][0]>=2000 or abs(q[0]-q[-1])<3: continue
        print(r["case"],i,b["kind"][0],b["kind"][-1],b["end"])
        for a in range(0,n-20,50):
            w=slice(a,a+50); print("   t %4d depth %4.1f A %.2f B %.2f X %.2f-%.2f cells %d"%(300+4*a,q[w].mean(),np.mean(b["A"][a//5:a//5+10]),np.mean(b["B"][a//5:a//5+10]),x[w].min(),x[w].max(),b["cells"][a]))
        s=own.rises(list(x),0); print("   rises",(300+np.asarray(s)).astype(int).tolist())
