"""rings.py DIR [PATTERN] : every ring's flashes: place before, way back at 100 (or the largest way back before the next flash), pull sums, gap; and how each ring ends"""
import sys, json, numpy as np
from pathlib import Path
from why import beats
def table(d,p="",kinds=("ring",),show=True):
    B={}
    for v in beats(d,p):
        k=v["k"]
        if k<6 or np.ptp(v["x"][max(0,k-5):k+12])<.3: continue
        B.setdefault((v["case"],v["i"]),[]).append(v)
    out=[]
    for key,q in B.items():
        r=[]
        for a,v in enumerate(q):
            k=v["k"]
            if v["kind"] not in kinds or k+12>=v["n"]: continue
            e=min(v["n"],k+31); g=v["g"][k-5:e]; nx=min(e,k+(v["gap"]//4 if v["gap"] else 31)-3); r.append(dict(case=key[0],i=key[1],t=300+4*k,d0=v["d"][k-6],back=(v["d"][k+25]-v["d"][k-6]) if k+25<v["n"] else np.nan,top=v["d"][k+4:max(nx,k+5)].max()-v["d"][k-6],peak=v["x"][k:k+12].max(),up=4*g[g>0].sum(),dn=4*g[g<0].sum(),gap=v["gap"],z=v["z"][k-6],A=v["A"][max(0,k-12):k-4].mean(),seed=v["seed"]))
        if r:
            out+=r
            if show: print("  ",key[0],key[1],"%s>%s end t %d"%(q[0]["kind"],q[-1]["kind"],300+4*q[0]["n"]),[("%d"%x["t"],"d%.1f"%x["d0"],"back%+.1f"%x["top"],"pk%.1f"%x["peak"],"%+.0f%.0f"%(x["up"],x["dn"]),x["gap"]) for x in r][:9])
    return out
if __name__=="__main__":
    d=sys.argv[1]; p=sys.argv[2] if len(sys.argv)>2 else ""
    for f in sorted(Path(d).glob(p+"*.json")):
        r=json.loads(f.read_text()); print("==",f.stem,"ok" if r["ok"] else "BROKEN",[(b["kind"][0][:2]+">"+b["kind"][-1][:2],b["end"][:2],b["cells"][0],b["cells"][-1]) for b in r["bodies"]]); table(d,f.stem)
