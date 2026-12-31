"""after.py : post-hoc (not registered). Why L1 and L4 missed, and what the time course says."""
import json, numpy as np
from pathlib import Path
from edge import own
R=[json.loads(f.read_text()) for f in sorted(Path("evidence").glob("*.json"))]
print("bodies on the wrong side of L1 (t of every rise of X over the whole run, swing in 600-1100 / 1100-1650 / 1650-2200)")
rows=[]
for r in R:
    f,m,_=r["case"].split("-")
    for b in r["bodies"]:
        if b["end"]!="kept" or b["kind"] not in("ring","ball") or b["cells"][-1]>=1300: continue
        x=np.array(b["X"]); n=len(x); T=r["params"]["T"]; t=T-4*(n-1-np.arange(n))
        w=[float(np.ptp(x[(t>=a)&(t<c)])) for a,c in((600,1100),(1100,1650),(1650,2201))]
        s=[float(t[0]+q) for q in own.rises(x,0)]; A=float(np.mean(b["A"][-20:])); xx=x[-375:]; ss=own.rises(xx,0); beat=len(ss)>=3 and np.ptp(xx[-200:])>=.1
        late=sum(q>T-1000 for q in s)
        rows.append((f,m,r["params"]["seed"],b["kind"],b["cells"][-1],b["depth"],A,beat,w,s,late,float(np.mean(x[-100:]))))
for q in sorted(rows,key=lambda q:(q[0],q[6])):
    f,A,beat=q[0],q[6],q[7]
    bad=(f=="lean" and((A>=.3 and not beat)or(A<=.22 and beat)))or(f=="rich" and((.4<=A<=.62 and not beat)or(A>=.95 and beat)))
    if bad: print(f,q[1],q[2],q[3],q[4],"depth",q[5],"A %.3f"%A,"beat" if beat else "none","swing",np.round(q[8],2).tolist(),"rises",[round(z) for z in q[9]],"Xmean %.2f"%q[11])
print("\nshare with a beat by food A, both feeds"); E=[0,.1,.16,.22,.26,.3,.35,.4,.5,.62,.75,.95,1.2,1.6,3]
for f in("lean","rich"):
    for k in("ring","ball"):
        print(f,k,[("%.2f-%.2f"%(a,c),len(v),round(float(np.mean(v)),2)) for a,c in zip(E,E[1:]) if(v:=[q[7] for q in rows if q[0]==f and q[3]==k and a<=q[6]<c])])
print("\nX in-out of the middle bag, means of 200 steps; same for A in and wall X")
for r in R:
    f,m,_=r["case"].split("-")
    if m!="bag":continue
    g=r["big"]["track"]; k0=[k for k in g[-1] if k.endswith("in")]
    u=lambda k,a:round(float(np.mean([z[k] for z in g if a<=z["t"]<a+200 and k in z] or [np.nan])),3)
    print(f,r["params"]["seed"],"X out-in",[round(u("Xout",a)-u("Xin",a),2) for a in range(400,2200,200)],"Xin",[u("Xin",a) for a in range(400,2200,400)],"Ain",[u("Ain",a) for a in range(400,2200,400)])
