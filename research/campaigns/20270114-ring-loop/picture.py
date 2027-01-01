import json, glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from why2 import P as PP, Z, T as TW; from forward import N
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#898781","text.color":"#0b0b0b","axes.labelcolor":"#52514e","xtick.color":"#52514e","ytick.color":"#52514e","axes.facecolor":"#fcfcfb"})
B,O,G="#2a78d6","#eb6834","#898781"
F=plt.figure(figsize=(13.5,11),facecolor="#fcfcfb"); gs=F.add_gridspec(2,2,hspace=.32,wspace=.22,left=.07,right=.98,top=.89,bottom=.07)
def track(w,s,i):
    b=json.load(open(f"twins/{w}_{s}.json"))["bodies"][i]; c=np.array(b["c"]); q=c%N; n=5*(max(k for k,x in enumerate(b["kind"]) if x=="ring")+1); d=np.minimum(q,N-q).min(1)[:n]; return 300+4*np.arange(len(d)),d
a=F.add_subplot(gs[0,0])
for w,c,l in (("pull",O,"pulled towards the food"),("none",G,"its twin, not pulled")):
    t,d=track(w,229803,5); a.plot(t,d,color=c,lw=2,label=l); R=(PP if w=="pull" else Z)[(229803,5)]; a.plot(R[:,0],np.interp(R[:,0],t,d),"o",color=c,ms=8,mec="#fcfcfb")
a.invert_yaxis(); a.set_xlim(280,1900); a.set_xlabel("time"); a.set_ylabel("cells from the food edge"); a.legend(frameon=False,loc="upper left"); a.set_title("A  One ring steps nearer at each beat (dots)",loc="left",fontsize=12)
a=F.add_subplot(gs[0,1])
for R,c in ((PP,O),(Z,G)): q=R[(229803,5)]; q=q[(q[:,0]<1900)&(q[:,1]>=1.5)]; a.plot(q[:,0],q[:,5],"o-",color=c,lw=2,ms=8,mec="#fcfcfb")
a.text(820,275,"twin: shortens too, without moving\n(and late beats can skip)",fontsize=10.5); a.text(700,183,"pulled",fontsize=10.5); a.set_ylim(150,430); a.grid(axis="y",color="#e1e0d9",lw=.8); a.set_xlabel("time of the beat"); a.set_ylabel("time to the next beat"); a.set_title("B  The same two rings: most of the change is settling",loc="left",fontsize=12)
E=[(229801,0,.85,.8),(229801,3,.68,2.6),(229801,4,1.04,4.0),(229801,8,1.02,2.3),(229803,1,.96,.7),(229803,5,.86,2.8),(229804,4,1.01,.8),(229807,0,1.12,2.5)]
a=F.add_subplot(gs[1,0]); a.axhline(1,color=G,lw=1); a.scatter([e[3] for e in E],[e[2] for e in E],s=90,c=O,edgecolors="#fcfcfb",zorder=3); a.set_xlim(0,4.5); a.set_ylim(.6,1.2); a.text(4.45,1.008,"same as the twin",ha="right",fontsize=10.5); a.text(.08,.62,"below the line: quickened more than the twin",fontsize=10.5); a.set_xlabel("cells it came nearer, beyond its twin"); a.set_ylabel("change of its gap ÷ change of the twin's gap"); a.set_title("C  Eight rings: coming nearer did not reliably quicken them",loc="left",fontsize=12)
a=F.add_subplot(gs[1,1])
for R,c,l in ((Z,G,"not pulled"),(PP,O,"pulled")): M=np.vstack(list(R.values())); a.scatter(M[:,2],M[:,5],s=34,c=c,edgecolors="#fcfcfb",linewidths=.7,label=f"{l} ({len(M)} beats)",zorder=3)
a.grid(axis="y",color="#e1e0d9",lw=.8); a.set_xlabel("food inside the ring, just before the beat"); a.set_ylabel("time to the next beat"); a.legend(frameon=False); a.set_title("D  More food, shorter gaps; pulled rings scatter more",loc="left",fontsize=12)
F.suptitle("Rings step forward with the beat, but that did not reliably change their rhythm (trial runs, old random starts)",x=.02,y=.965,ha="left",fontsize=14); F.savefig("ring-loop.png",dpi=130)
