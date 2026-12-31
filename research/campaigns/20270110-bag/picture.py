import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
import bag
R=[json.loads(f.read_text()) for f in sorted(Path("evidence").glob("*.json"))]
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#898781","text.color":"#0b0b0b","axes.labelcolor":"#52514e","xtick.color":"#52514e","ytick.color":"#52514e"})
F,ax=plt.subplots(2,2,figsize=(13,10.5),facecolor="#fcfcfb"); [a.set_facecolor("#fcfcfb") for a in ax.flat]
z=np.load("evidence/b002-229708.npz"); s=z["soap"][-1]>100; l=bag.split(s); m=l==np.bincount(l[l>0]).argmax(); n=48; c=np.angle(np.exp(2j*np.pi*np.argwhere(bag.shut(m))/n).mean(0))*n/2/np.pi%n; sh=[int(round(n/2-q)) for q in c]
for a,k,t,cm,v in ((ax[0,0],"u","A  Soap, cut through the middle of one bag","Blues",(-1,.8)),(ax[0,1],"A","B  Food in the same cut: inside water = outside water","YlOrBr",(.5,1))):
    q=np.roll(z[k].astype(float),sh,(0,1,2))[24]; i=a.imshow(q,cmap=cm,vmin=v[0],vmax=v[1],interpolation="nearest"); a.set_title(t,loc="left",fontsize=12); a.set_xticks([]); a.set_yticks([]); plt.colorbar(i,ax=a,shrink=.8,label="soap" if k=="u" else "food A (last beat, mean)")
    if k=="A": a.text(24,24,"shut-in\nwater",ha="center",va="center",fontsize=11,color="white")
a=ax[1,0]; P={"ring":[], "ball":[], "bag":[]}
for r in R:
    if not r["case"].startswith("b002"): continue
    for b in r["bodies"]:
        if b["end"]!="kept" or len(b["beats"])<6: continue
        y=np.mean([q["spacing"] for q in b["beats"][-5:]]); k=b["cells"][-1]
        if b["kind"]=="ring" and k<1200: P["ring"].append((k,y))
        elif b["kind"]=="ball" and k<400: P["ball"].append((k,y))
for r in R:
    g=r["big"]["track"]
    if g[-1]["shut"]>50: P["bag"].append((g[-1]["cells"],np.mean(np.diff(r["big"]["rises"])[-5:]),r["case"].startswith("big")))
for k,co,mk in (("ball","#1baf7a","o"),("ring","#eda100","D")): q=np.array(P[k]); a.scatter(q[:,0],q[:,1],s=42,c=co,marker=mk,edgecolors="#fcfcfb",linewidths=1,label=f"small {k}s" if k=="ball" else "rings",zorder=3)
q=np.array(P["bag"],float); u=q[:,2]==0; a.scatter(q[u,0],q[u,1],s=80,c="#2a78d6",marker="s",edgecolors="#fcfcfb",label="bags, usual box",zorder=3); a.scatter(q[~u,0],q[~u,1],s=80,facecolors="none",edgecolors="#2a78d6",linewidths=2,marker="s",label="bags, roomier box",zorder=3)
a.set_xscale("log"); a.set_xticks([200,500,1000,2000,5000,9000]); a.set_xticklabels(["200","500","1000","2000","5000","9000"]); a.minorticks_off(); a.set_ylim(73,86); a.grid(axis="y",color="#e1e0d9",lw=.8); a.set_xlabel("size of the body (cells)"); a.set_ylabel("time between beats"); a.set_title("C  Every bag keeps the same beat, whatever its size",loc="left",fontsize=12); a.legend(frameon=False,loc="center right",fontsize=10)
a=ax[1,1]; G=[[ (z["t"],z["Xin"],z["Xout"]) for z in r["big"]["track"] if "Xin" in z and "Xout" in z] for r in R if r["case"].startswith("b002") and r["big"]["track"][-1]["shut"]>50]
T=np.arange(150,2200,75)
def mean(q,j): q=np.array(q); return [np.nan if not ((q[:,0]>=t-42)&(q[:,0]<t+42)).any() else q[(q[:,0]>=t-42)&(q[:,0]<t+42),j].mean() for t in T]
for i,q in enumerate(G): a.plot(T,mean(q,1),color="#2a78d6",lw=2,alpha=.8,label="inside the bag" if i==0 else None); a.plot(T,mean(q,2),color="#eb6834",lw=2,alpha=.8,label="outside" if i==0 else None)
a.grid(axis="y",color="#e1e0d9",lw=.8); a.set_xlabel("time"); a.set_ylabel("X in the water, 3 or more cells from soap"); a.set_title("D  X inside settles first, outside follows slowly (6 bags)",loc="left",fontsize=12); a.legend(frameon=False,loc="lower right")
F.suptitle("Hollow bags that closed by themselves: 10 of 16 new random starts (hardly pushed soap), nothing touched afterwards",x=.02,ha="left",fontsize=14); F.tight_layout(rect=(0,0,1,.97)); F.savefig("bag.png",dpi=130)
print([len(P[k]) for k in P], [(k,round(min(q[1] for q in P[k]),1),round(max(q[1] for q in P[k]),1)) for k in P]); print([np.round(mean(q,1),3)[[0,3,8,15,-1]].tolist()+np.round(mean(q,2),3)[[0,3,8,15,-1]].tolist() for q in G])
