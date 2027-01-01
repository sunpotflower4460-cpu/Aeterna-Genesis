"""why.py : old boxes (20270112, 20270113): what one beat does to a ring, against a small ball. Not evidence."""
import sys, numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"20270113-loop")); from old import beats, P
from scipy.stats import spearmanr
def main():
    V=[v for d,w in ((P/"evidence","lean_pull"),(H.parent/"20270113-loop"/"evidence","lean_pull")) for v in beats(d,w) if v["k"]>=12 and v["k"]+30<v["n"] and v["d"][v["k"]-6]>=2.5]
    for kd in ("ball","ring"):
        q=[v for v in V if v["kind"]==kd and (kd=="ring" or v["z"][v["k"]]<700) and np.ptp(v["x"][v["k"]-5:v["k"]+10])>=.3]
        g=np.array([v["g"][v["k"]-5:v["k"]+26] for v in q]); up=4*np.where(g>0,g,0).sum(1); dn=4*np.where(g<0,g,0).sum(1); bk=np.array([v["d"][v["k"]+25]-v["d"][v["k"]-6] for v in q]); pk=np.array([v["x"][v["k"]:v["k"]+12].max() for v in q]); wd=np.array([4*(v["x"][v["k"]-3:v["k"]+26]>.5*v["x"][v["k"]:v["k"]+12].max()).sum() for v in q]); fa=np.array([v["A"][v["k"]-12:v["k"]-4].mean() for v in q])
        print(kd,len(q),"| peak of mean X %.2f, lasts %.0f, food before %.2f, cells %.0f | pull to the food (slope x time) +%.1f, pull back %.1f | moved back %.2f | rank corr (sum of slope, way back) %.2f"%(np.median(pk),np.median(wd),np.median(fa),np.median([v["z"][v["k"]-6] for v in q]),np.median(up),np.median(dn),np.median(bk),spearmanr(up+dn,bk)[0]))
        i=np.argsort(-bk)[:6]; print("   most thrown back:",[(q[j]["case"][-12:],q[j]["i"],300+4*q[j]["k"],"back %.1f peak %.2f up %.1f down %.1f A %.2f gap %s"%(bk[j],pk[j],up[j],dn[j],fa[j],q[j]["gap"])) for j in i])
if __name__=="__main__": main()
