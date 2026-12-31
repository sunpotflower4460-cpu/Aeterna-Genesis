import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from edge import own
R=[json.loads(f.read_text()) for f in sorted(Path("evidence").glob("*.json"))]
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#898781","text.color":"#0b0b0b","axes.labelcolor":"#52514e","xtick.color":"#52514e","ytick.color":"#52514e"})
F,ax=plt.subplots(2,2,figsize=(13.5,10.8),facecolor="#fcfcfb");[a.set_facecolor("#fcfcfb") for a in ax.flat]
C={"ring":"#eb6834","ball":"#2a78d6"}
r=next(r for r in R if r["case"].startswith("lean-bag") and r["params"]["seed"]==229606); z=np.load("evidence/%s.npz"%r["case"]); at=r["params"]["at"]
f=lambda q:np.roll(q.astype(float),[-v for v in at],(0,1,2))[24]
a=ax[0,0]; i=a.imshow(f(z["A"]),cmap="YlOrBr",vmin=0,vmax=1,interpolation="nearest"); a.contour(f(z["u"]),[0],colors="#0b0b0b",linewidths=1.3); a.set_xticks([]);a.set_yticks([]); plt.colorbar(i,ax=a,shrink=.8,label="food A (mean of the last 200)"); a.set_title("A  Food enters only at the box edge (low food; black = soap)",loc="left",fontsize=12)
a=ax[0,1]; q=[]
for b in r["bodies"]:
    if b["end"]=="kept" and b["kind"] in C and b["cells"][-1]<1300:
        x=np.array(b["X"]); s=own.rises(x[-375:],0); q.append((np.mean(np.diff(s)[-3:]) if len(s)>=3 else 9999 ,b,x))
q.sort(key=lambda v:v[0]); g=[v for v in q if v[0]<9999]; pick=[g[0],g[len(g)//2],g[-1]]; st=[v for v in q if v[0]==9999]; 
if st: pick.append(st[-1])
for j,(p,b,x) in enumerate(pick):
    x=x[-300:]; t=2200-4*(len(x)-1-np.arange(len(x))); y=(x-x.min())/max(np.ptp(x),.1); a.plot(t,y*.8-j*1.35,color=C[b["kind"]],lw=2); a.text(1000,-j*1.35+.95,"%s, food %.2f: %s"%(b["kind"],np.mean(b["A"][-20:]),"a flash every %.0f"%p if p<9999 else "no steady beat"),fontsize=10.5,color="#0b0b0b",va="bottom")
a.set_yticks([]); a.spines["left"].set_visible(False); a.set_ylim(-(len(pick)-1)*1.35-.1,1.3); a.set_xlabel("time"); a.set_title("B  Several clocks in one box (number: mean of the last 3 gaps)",loc="left",fontsize=12)
a=ax[1,0]; top=1150; rng=np.random.default_rng(0)
for r_ in R:
    fd=r_["case"].split("-")[0]
    for b in r_["bodies"]:
        if b["end"]!="kept" or b["kind"] not in C or b["cells"][-1]>=1300: continue
        x=np.array(b["X"])[-375:]; s=own.rises(x,0); A=np.mean(b["A"][-20:]); sw=np.ptp(x[-200:]); ok=len(s)>=3 and sw>=.1; y=np.mean(np.diff(s)[-3:]) if ok else top*np.exp(rng.uniform(-.09,.09)); y=y if ok else y*(1 if fd=="lean" else 1.45)
        a.scatter(A,y,s=40,marker="o" if fd=="lean" else "D",facecolors=C[b["kind"]] if fd=="lean" else "none",edgecolors="#fcfcfb" if fd=="lean" else C[b["kind"]],linewidths=.8 if fd=="lean" else 1.6,zorder=3)
a.axhline(81,color="#898781",lw=1.2,ls=(0,(4,3))); a.text(.052,82.5,"old world, same six starts: all 80-82",ha="left",va="bottom",fontsize=10,color="#52514e"); a.axhspan(950,2050,color="#e1e0d9",alpha=.5,zorder=0); a.text(.052,820,"grey: no steady beat (fewer than 3 flashes after 700, or too weak)",ha="left",va="center",fontsize=10,color="#52514e")
a.annotate("double peaks,\ncounted twice",(.5,69.6),(.62,68),fontsize=9.5,va="center",color="#52514e"); a.set_yscale("log"); a.set_ylim(60,2050); a.set_yticks([70,100,150,200,300,400]); a.set_yticklabels(["70","100","150","200","300","400"]); a.minorticks_off(); a.set_xscale("log"); a.set_xticks([.1,.2,.4,.7,1,2]); a.set_xticklabels(["0.1","0.2","0.4","0.7","1","2"]); a.minorticks_off(); a.set_xlabel("food A reaching the body"); a.set_ylabel("time between flashes"); a.set_title("C  The beat depends on the food that arrives",loc="left",fontsize=12)
H=[plt.Line2D([],[],marker=m,ls="",color=C[k],markerfacecolor=C[k] if m=="o" else "none",label=f"{k}, {n} food") for k in C for m,n in(("o","low"),("D","high"))]; a.legend(handles=H,frameon=False,fontsize=9.5,loc="center right",bbox_to_anchor=(1,.55))
a=ax[1,1]; T=np.arange(300,2200,50)
def line(G,k):
    o=[]
    for g in G:
        v=np.array([(q["t"],q["Xout"]-q["Xin"]) for q in g if "Xin" in q and "Xout" in q]); o.append([np.mean(v[(v[:,0]>=t-50)&(v[:,0]<t+50),1]) if((v[:,0]>=t-50)&(v[:,0]<t+50)).any() else np.nan for t in T])
    return np.array(o)
old=[json.loads(f_.read_text()) for f_ in sorted(Path("../20270110-bag/evidence").glob("b002-*.json"))]; old=[q["big"]["track"] for q in old if q["big"]["track"][-1]["shut"]>50]
for k,c,G,tx in(("rich","#eda100",[r_["big"]["track"] for r_ in R if r_["case"].startswith("rich-bag")],"high food at the edge (6)"),("lean","#1baf7a",[r_["big"]["track"] for r_ in R if r_["case"].startswith("lean-bag")],"low food at the edge (6)"),("old","#898781",old,"old world, food everywhere (%d)"%len(old))):
    m=line(G,k); [a.plot(T,v,color=c,lw=1.6,alpha=.75) for v in m]; a.text(2230,np.nanmean(m[:,-4:]),tx.replace(" (","\n("),va="center",fontsize=10)
a.set_xlim(300,2900); a.set_xticks([500,1000,1500,2000]); a.axhline(0,color="#898781",lw=.8); a.grid(axis="y",color="#e1e0d9",lw=.8); a.set_ylim(-.1,1.6); a.set_xlabel("time"); a.set_ylabel("X outside the bag minus X inside"); a.set_title("D  The bag's inside stays different from its outside",loc="left",fontsize=12)
F.suptitle("Food only from the box edge: 24 boxes from 6 random starts, nothing touched after the start",x=.02,ha="left",fontsize=14); F.tight_layout(rect=(0,0,1,.97)); F.savefig("edge-food.png",dpi=130); print([p[0] for p in pick], len(old))
