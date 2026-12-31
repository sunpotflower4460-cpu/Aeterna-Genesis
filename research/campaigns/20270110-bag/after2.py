"""after2.py : POST-HOC. every small body at the end: cells, euler, half-lengths, inside or outside the bag, beat; and X deep inside/outside over time"""
import json, numpy as np
from pathlib import Path
import bag
from after_chi import chi
for f in sorted(Path("evidence").glob("*.json")):
    r=json.loads(f.read_text()); g=r["big"]["track"]
    if not g[-1]["shut"]: continue
    s=np.load(f.with_suffix(".npz"))["soap"][-1]>100; n=s.shape[0]; l=bag.split(s); c=np.bincount(l[l>0]); m=l==c.argmax(); sh=bag.shut(m); o=[]
    for i in np.where(c>0)[0]:
        if i==c.argmax(): continue
        p=np.argwhere(l==i); p=(p-p[0]+n//2)%n; e=np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(p.T)),0)); o.append((int(c[i]),chi(l==i),np.round(e,1).tolist(),"IN" if sh[l==i].mean()>.5 else "out"))
    print(r["case"],"others:",o)
    b=[(b_["kind"],b_["cells"][-1],np.round(b_["at"],0).astype(int).tolist(),round(np.mean([q["spacing"] for q in b_["beats"][-3:]]),2) if b_["beats"] else None) for b_ in r["bodies"] if b_["end"]=="kept"]
    print("   beats:",b); T={z["t"]:z for z in g if "Xin" in z}; print("   X in/out/wall:",[(t,round(T[t]["Xin"],3),round(T[t]["Xout"],3)) for t in T if t%300==100])
