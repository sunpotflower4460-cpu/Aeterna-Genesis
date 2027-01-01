"""after.py : post-hoc (not registered). Is it the throw, or only how strong the flash was? What does the next gap follow?"""
import numpy as np
from scipy.stats import spearmanr
from old import beats
from lines import partial
V=[]
for v in beats("evidence","lean_pull"):
    k=v["k"]
    if v["kind"]!="ball" or k<12 or k+30>=v["n"] or v["z"][k]>=700 or np.ptp(v["x"][max(0,k-5):k+10])<.5 or v["d"][k-6]<2.5: continue
    V.append(dict(gap=v["gap"],back=v["d"][k+25]-v["d"][k-6],d0=v["d"][k-6],d1=v["d"][k+25],peak=v["x"][k:k+10].max(),A0=v["A"][k-12:k-4].mean(),A1=v["A"][k+15:k+31].mean(),z0=v["z"][k-6],prev=v["prev"],slope=v["g"][k-6],v=v))
q=[u for u in V if u["gap"]]; x=lambda n:np.array([u[n] for u in q],float); g=x("gap")
print(len(q),"rank correlation with the next gap:",{n:round(spearmanr(x(n),g)[0],2) for n in("back","d0","d1","peak","A0","A1","z0","slope")})
print("way back | gap, peak X taken out: %.2f ; peak | gap, way back taken out: %.2f ; way back with peak %.2f"%(partial(x("back"),g,x("peak")),partial(x("peak"),g,x("back")),spearmanr(x("back"),x("peak"))[0]))
print("way back | gap, food before taken out %.2f, size before taken out %.2f"%(partial(x("back"),g,x("A0")),partial(x("back"),g,x("z0"))))
# travel: where is the ball when the next flash comes, compared with this one
w=[u for u in q if u["back"]>=1]; d=[u["v"]["d"][u["v"]["k"]+u["gap"]//4-6]-u["d0"] for u in w]; print("thrown back >= 1:",len(w),"place at the next flash minus place at this one: median %.2f, 10-90%% %.2f to %.2f"%(np.median(d),*np.quantile(d,(.1,.9))))
a=[u["v"]["A"][u["v"]["k"]+u["gap"]//4-12:u["v"]["k"]+u["gap"]//4-4].mean() for u in w]; print("  food at this flash",np.round([u["A0"] for u in w],2).tolist(),"\n  food after      ",np.round([u["A1"] for u in w],2).tolist(),"\n  food at next    ",np.round(a,2).tolist())
