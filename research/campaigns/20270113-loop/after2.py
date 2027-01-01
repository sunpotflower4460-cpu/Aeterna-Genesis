"""after2.py : post-hoc. Equal strength: balls that hardly move (b .002) against balls thrown back, same peak X, same food before"""
import numpy as np
from collections import defaultdict
from old import beats, P
def get(d,w):
    o=[]
    for v in beats(d,w):
        k=v["k"]
        if v["kind"]!="ball" or k<12 or k+30>=v["n"] or v["z"][k]>=700 or np.ptp(v["x"][max(0,k-5):k+10])<.5 or not v["gap"]: continue
        o.append((v["A"][k-12:k-4].mean(),v["x"][k:k+10].max(),v["gap"],v["d"][k+25]-v["d"][k-6],v["d"][k-6],v["case"][-6:]+"."+str(v["i"]),v["z"][k-6],v["z"][k-6:k+25].max()))
    return o
S=[s for d in (P/"evidence","pilots") for s in get(d,"lean_none")]; M=[m for m in get("evidence","lean_pull") if m[4]>=2.5 and m[3]>=.5]
print("still balls with food .18-.34 before the flash: food, peak X, gap, way back, ball"); L=[s for s in S if .18<=s[0]<=.34]
for s in sorted(L): print("   %.2f  %.2f  %4d  %+.2f  %s"%(s[0],s[1],s[2],s[3],s[5]))
print("thrown back:",len(M),"peak X %.2f-%.2f"%(min(m[1] for m in M),max(m[1] for m in M)))
r=[]
for s in L:
    q=[m[2] for m in M if abs(m[1]-s[1])<.2 and abs(m[0]-s[0])<.03]
    if q: r.append((s[1],s[0],s[2],len(q),np.median(q)))
print("still ball: peak, food, gap | thrown-back flashes alike: n, median gap"); [print("   %.2f %.2f %4d | %d %4d"%t) for t in r]
B=defaultdict(list)
for v in beats("evidence","lean_pull"):
    k=v["k"]
    if v["kind"]=="ball" and k>=6 and k+30<v["n"] and np.ptp(v["x"][k-5:k+10])>=.5: B[v["case"],v["i"]].append((v["d"][k-6],v["d"][k+25]-v["d"][k-6],v["d"][-25:].mean(),v["n"]*4+300))
f=[z for z in B.values() if z[0][0]>=2.5]; print("balls with a first flash at depth >= 2.5:",len(f),"| at the end of their track within 1.5 of the edge:",sum(z[-1][2]<=1.5 for z in f),"| still further in, track to the end of the run:",sum(z[-1][2]>1.5 and z[-1][3]>=4390 for z in f),"of these thrown back >= 2 times:",sum(z[-1][2]>1.5 and z[-1][3]>=4390 and sum(y[1]>=.5 for y in z)>=2 for z in f),"| joined or taken in before:",sum(z[-1][2]>1.5 and z[-1][3]<4390 for z in f))
