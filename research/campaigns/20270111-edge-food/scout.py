"""scout.py : scouting only. recorded end soap of old whites (20270110-bag) held still, food from the edge at several strengths. every body: distance to edge, A, B, beat (swing of its mean X, spacing)"""
import ctypes, json, sys, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"20270110-bag"))
import bag; from bag import split, shut, th, own
from after_chi import chi as euler
L=ctypes.CDLL("/tmp/claude-0/s/151913330947/scratchpad/still.so"); P=lambda q:q.ctypes.data_as(ctypes.c_void_p)
def edge(n): e=np.zeros((n,)*3); e[[0,-1]]=1; e[:,[0,-1]]=1; e[:,:,[0,-1]]=1; return e
def still(u,wh,r,a,b,T=1600,h=.6,dt=.1,A0=1.,B0=1.9):
    u=u.astype(float).copy(); t=th(u).copy(); n=len(u); X=np.full(u.shape,1.02); Y=np.full(u.shape,1.9); A=np.full(u.shape,A0); B=np.full(u.shape,B0); k=round(4/dt); s=round(T/dt); rec=np.zeros((s//k+1,)+u.shape,"f4"); f=ctypes.c_double
    L.run(n,f(h),f(dt),ctypes.c_long(s),k,P(u),P(t),P(wh),f(r),f(a),f(b),f(.2),f(.01),f(.01),f(.1),f(-.3),P(X),P(Y),P(A),P(B),P(rec)); return rec,X,Y,A,B
def bodies(u):
    s=u>0; l=split(s); c=np.bincount(l[l>0]); n=len(u); d=np.minimum.reduce([np.minimum(g,n-1-g) for g in np.indices(u.shape)]); o=[]
    for i in np.where(c>100)[0]: m=l==i; e=euler(m); z=shut(m); o.append(dict(m=m,kind={1:"ball",0:"ring",2:"bag"}.get(e,"more"),cells=int(c[i]),z=z if z.sum()>50 else None,dist=float(d[m].mean()),near=int(d[m].min())))
    return o
def centre(m): n=len(m); return np.angle(np.exp(2j*np.pi*np.argwhere(m)/n).mean(0))*n/2/np.pi%n
def put(u,kind):
    """the same soap, the box cut elsewhere: the first body of this kind (largest) comes to the middle"""
    n=len(u); b=max((b for b in bodies(u) if b["kind"]==kind),key=lambda b:b["cells"]); return tuple(int(round(n/2-q)) for q in centre(b["m"]))
def one(a):
    case,s,kind=a; u=np.load(H.parent/"20270110-bag/evidence"/(case+".npz"))["u"]; n=len(u); u=np.roll(u,put(u,kind),(0,1,2)); w=np.ones(u.shape) if s=="all" else edge(n); rec,X,Y,A,B=still(u,w,1. if s=="all" else 10.,1. if s=="all" else s[0],1.9 if s=="all" else 1.9*s[1],T=2600,dt=.05); t=th(u.astype(float)); o=[]
    for b in bodies(u):
        q=t*b["m"]; q/=q.sum(); x=rec[:,b["m"]].mean(1); v=x[-300:]; r=own.rises(list(x[75:]),0) if np.isfinite(v).all() and v.max()-v.min()>.05 else []; e=dict(case=case,s=s,middle=kind,kind=b["kind"],cells=b["cells"],dist=round(b["dist"],1),near=b["near"],A=float((A*q).sum()),B=float((B*q).sum()),lo=float(v.min()),hi=float(v.max()),beat=float(np.mean(np.diff(r)[-4:])) if len(r)>5 else None)
        if b["z"] is not None: e.update(Ain=float(A[b["z"]].mean()),Xin=float(X[b["z"]].mean()),Xout=float(X[(u<-.8)&~b["z"]].mean()),Yin=float(Y[b["z"]].mean()),Yout=float(Y[(u<-.8)&~b["z"]].mean()))
        o.append(e)
    return o
if __name__=="__main__":
    J=[(c,s,k) for s in ((1.,2.),(2.,2.),(2.,4.),(3.,3.),(4.,4.),(4.,8.),(6.,6.),(6.,12.)) for c in ("b002-229708",) for k in ("bag","ring")]; R=[]
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(one,J):
            R+=o; print(o[0]["case"],"edge",o[0]["s"],"middle:",o[0]["middle"])
            for e in o: print("   %-5s %5d dist %4.1f near %2d A %.3f B %.3f X %.2f-%.2f beat %s %s"%(e["kind"],e["cells"],e["dist"],e["near"],e["A"],e["B"],e["lo"],e["hi"],e["beat"] and round(e["beat"],1),"in: A %.3f X %.2f/%.2f Y %.2f/%.2f"%(e["Ain"],e["Xin"],e["Xout"],e["Yin"],e["Yout"]) if "Ain" in e else ""),flush=True)
    json.dump(R,open(H/"pilots/scout.json","w"))
