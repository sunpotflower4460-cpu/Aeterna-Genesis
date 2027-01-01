"""series.py DIR PATTERN : beat by beat: place before, after 100, food after 60-120, next gap"""
import sys, numpy as np
from old import beats
V=beats(sys.argv[1],sys.argv[2]); B={}
for v in V: B.setdefault((v["case"],v["i"]),[]).append(v)
for (c,i),q in B.items():
    if len(q)<2: continue
    v=q[0]; print(c,i,v["kind"],">",q[-1]["kind"],"end t",300+4*v["n"],"cells",int(v["z"][0]),int(v["z"][-1]),"d %.1f>%.1f"%(v["d"][0],v["d"][-1])); print("     ",[("%d: %.1f>%.1f A%.2f"%(300+4*w["k"],w["d"][max(0,w["k"]-6)],w["d"][min(w["n"]-1,w["k"]+25)],w["A"][w["k"]+15:w["k"]+31].mean() if w["k"]+20<w["n"] else -1),w["gap"]) for w in q][:40])
