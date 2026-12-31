"""still_map.py : gap of balls that hardly move (b = .002, low food) against place and food: can it tell the next gap of a moving ball?"""
import sys, numpy as np
from scipy.stats import spearmanr
from old import beats, P
S=[v for v in beats(P/"evidence","lean_none0.002") if v["kind"]=="ball" and v["gap"] and v["k"]>=20]
M=[v for v in beats(P/"evidence","lean_pull0.1") if v["kind"]=="ball" and v["gap"] and v["gap"]>124 and v["k"]>=20 and 2.5<=v["d"][v["k"]-6]<=9 and (v["prev"] or 999)>100]
def m(v,k,a,b): return float(np.mean(v[k][max(0,v["k"]+a):v["k"]+b]))
print("still balls:",len(S),"gaps of",len({(v["case"],v["i"]) for v in S}))
for v in sorted({(v["case"][-6:],v["i"]):v for v in S}.values(),key=lambda v:m(v,"d",0,25)): print("  ",v["case"][-6:],v["i"],"d %.1f A %.3f Amid %.3f gap %d cells %d"%(m(v,"d",0,25),m(v,"A",0,v["gap"]//4),m(v,"A",20,31),v["gap"],v["z"][v["k"]]))
for nm,k,a,b in (("place just before","d",-8,-5),("place after 100","d",24,27),("food just before","A",-8,-5),("food after 100","A",24,27),("food 60-120 after","A",15,31)):
    print("%-20s moving: corr with next gap %.2f | still: %.2f"%(nm,spearmanr([m(v,k,a,b) for v in M],[v["gap"] for v in M])[0],spearmanr([m(v,k,a,b) for v in S],[v["gap"] for v in S])[0]))
