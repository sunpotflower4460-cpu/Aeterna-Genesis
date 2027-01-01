"""test.py DIR : the registered lines. A pulled ring is always set against its own twin: the ring that stood at the same place at t=300 in the world from the same white without the pull."""
import sys, json, numpy as np
from pathlib import Path
from forward import beats, N, H
def far(a,b): d=np.abs(np.array(a)-np.array(b)); return float(np.linalg.norm(np.minimum(d,N-d)))
def edge(c): q=np.array(c)%N; return float(np.minimum(q,N-q).min())
def load(d,p):
    R={}
    for v in beats(d,p):
        k=v["k"]; q=R.setdefault((v["seed"],v["i"]),[])
        if k<4 or k+18>=v["n"] or v["kind"]!="ring" or np.ptp(v["x"][max(0,k-5):k+12])<.5: continue
        g=v["gap"]; e=min(v["n"]-1,k+(g//4-3 if g else 25)); m=min(k+17,e); q.append(dict(t=300+4*k,d=v["d"][k-3],step=v["d"][k-3]-v["d"][m],rest=(v["d"][m]-v["d"][e]) if g and e>m else None,back=v["d"][min(k+25,v["n"]-1)]-v["d"][k-6],gap=g if g and g>=120 else None,A=v["A"][k-3]))
    return R
def start(d,p):
    S={}
    for f in sorted(Path(d).glob(p+"*.json")):
        r=json.loads(f.read_text())
        if not r["ok"]: print("BROKEN",f.stem); continue
        for i,b in enumerate(r["bodies"]): S[(r["params"]["seed"],i)]=(b["c"][0],b["kind"][0],b["end"])
    return S
def run(d,pull,none):
    A,Z=load(d,pull),load(d,none); sA,sZ=start(d,pull),start(d,none); out=[]; out_all=[]
    for k,q in A.items():
        full=[x for x in q if x["gap"] and x["d"]>=1.5]; out_all+=[x for x in q if x["d"]>=1.5]
        if len(full)<2: continue
        c=sorted((far(sA[k][0],sZ[j][0]),j) for j in sZ if j[0]==k[0]); c=[x for x in c if x[0]<=6 and abs(edge(sZ[x[1]][0])-edge(sA[k][0]))<=2]
        if not c: print("  no twin",k); continue
        tw=[x for x in Z.get(c[0][1],[]) if x["gap"]]; L=full[-1]; F=full[0]
        near=lambda x:[y for y in tw if abs(y["t"]-x["t"])<=300]
        if not near(L) or not near(F): print("  twin does not beat then",k); continue
        g=lambda x:np.median([y["gap"] for y in near(x)]); dz=lambda x:np.median([y["d"] for y in near(x)])
        out.append((k,F["gap"]/g(F),L["gap"]/g(L),dz(L)-L["d"],(dz(L)-L["d"])-(dz(F)-F["d"]))); print("  %s beats %d t %d>%d depth %.1f>%.1f gaps %s | twin %s gaps then %.0f>%.0f | ratio first %.2f last %.2f, nearer than twin by %.1f"%(k,len(full),F["t"],L["t"],F["d"],L["d"],[x["gap"] for x in full],c[0][1],g(F),g(L),out[-1][1],out[-1][2],out[-1][3]))
    from scipy.stats import spearmanr
    r=np.array([x[2]/x[1] for x in out]); W=len({x[0][0] for x in out}); ga=np.array([x[4] for x in out])
    print("R1 MAIN (gap / twin's gap), last beat over first beat: %d rings, %d whites, median %.2f, under 1: %d | %s"%(len(r),W,np.median(r) if len(r) else np.nan,(r<1).sum(),"UNREADABLE" if len(r)<10 or W<6 else "YES" if np.median(r)<=.95 and (r<1).mean()>=.7 else "NOT SHOWN"))
    print("   each:",[(k[0][0],k[0][1],round(float(a),2),"came nearer %.1f"%b) for k,a,b in zip(out,r,ga)])
    w=[np.median([a for a,k in zip(r,out) if k[0][0]==s]) for s in sorted({x[0][0] for x in out})]; print("   by white:",np.round(w,2).tolist())
    if len(r)>4: rho=spearmanr(ga,r)[0]; print("R4 the more a ring came nearer than its twin, the more its gap shortened: rank corr %.2f | %s"%(rho,"YES" if rho<=-.4 else "NOT SHOWN"))
    print("   last gap / twin's gap by itself: median %.2f"%np.median([x[2] for x in out]))
    st=np.array([x["step"] for x in out_all]); rs=np.array([x["rest"] for x in out_all if x["rest"] is not None]); sz=np.array([x["step"] for q in Z.values() for x in q if x["d"]>=1.5])
    print("R2 step in the flash: pulled %d beats median %+.2f, between %+.2f; no pull %d beats %+.2f | %s"%(len(st),np.median(st),np.median(rs),len(sz),np.median(sz),"YES" if np.median(st)>=.3 and np.median(rs)<=np.median(st)/3 and np.median(sz)<=.1 else "NOT SHOWN"))
    bk=np.array([x["back"] for x in out_all]); print("R3 thrown back .5 or more: %d of %d | %s"%((bk>=.5).sum(),len(bk),"YES" if (bk>=.5).mean()<=.1 else "NOT SHOWN"))
    b=[(sA[k][2]) for k in sA if sA[k][1]=="ring"]; print("counted: pulled bodies that began as rings",len(b),{x:b.count(x) for x in set(b)},"| no pull",(lambda b:{x:b.count(x) for x in set(b)})([v[2] for v in sZ.values() if v[1]=="ring"]))
if __name__=="__main__": run(H/sys.argv[1],"pull_","none_")
