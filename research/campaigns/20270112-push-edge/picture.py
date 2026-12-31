import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from read import rows
from move import deep
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#898781","text.color":"#0b0b0b","axes.labelcolor":"#52514e","xtick.color":"#52514e","ytick.color":"#52514e"})
Q=rows("evidence"); B,O,G="#2a78d6","#eb6834","#898781"
F=plt.figure(figsize=(13.5,11),facecolor="#fcfcfb"); gs=F.add_gridspec(2,2,hspace=.3,wspace=.36,left=.065,right=.98,top=.89,bottom=.07)
def body(case,d0):
    r=json.loads(Path(f"evidence/{case}.json").read_text()); return min(r["bodies"],key=lambda b:abs(deep(np.array(b["c"]))[:25].mean()-d0))
for j,(case,d0,t) in enumerate((("lean_pull0.1_229803",10.3,"A  Low food: a ball goes to the food, its beat STARTS"),("rich_pull0.03_229806",11.1,"B  High food: a ball goes to the food, its beat STOPS"))):
    b=body(case,d0); g=gs[0,j].subgridspec(2,1,hspace=.12); a=F.add_subplot(g[0]); c=F.add_subplot(g[1],sharex=a); x=np.array(b["X"]); T=300+4*np.arange(len(x)); d=deep(np.array(b["c"]))
    a.plot(T,d,color=G,lw=2); a.set_ylim(12.5,-.5); a.set_ylabel("cells from the\nfood edge"); a.set_title(t,loc="left",fontsize=12); a.tick_params(labelbottom=False); c.plot(T,x,color=B,lw=1.8); c.set_ylabel("X in the ball"); c.set_xlabel("time"); [z.set_facecolor("#fcfcfb") for z in (a,c)]
a=F.add_subplot(gs[1,0]); a.set_facecolor("#fcfcfb"); L=[q for q in Q if q["world"]=="lean_pull0.1" and q["quiet"]]
for be,n in ((True,"beats at the end"),(False,"no steady beat at the end")):
    for k,m in (("ball","o"),("ring","D")):
        v=[q for q in L if q["beat"]==be and (q["kind0"]=="ring")==(k=="ring")]; a.scatter([q["d0"] for q in v],[q["d1"] for q in v],s=52,marker=m,facecolors=O if be else "none",edgecolors="#fcfcfb" if be else G,linewidths=1 if be else 1.7,label=f"{k}, {n}",zorder=3)
a.plot([0,24],[0,24],color="#c9c7c0",lw=1); a.text(20.6,19.2,"did not move",rotation=0,fontsize=9.5,color="#52514e",ha="left",va="top"); a.set_xlim(5,25); a.set_ylim(24,-1); a.set_xlabel("start: cells from the food edge"); a.set_ylabel("end: cells from the food edge"); a.set_title("C  Low food, bodies silent at first: who beats at the end",loc="left",fontsize=12); a.legend(frameon=False,fontsize=9.5,loc="lower left"); a.grid(color="#e1e0d9",lw=.7)
a=F.add_subplot(gs[1,1]); a.set_facecolor("#fcfcfb"); W=(("lean_none0.002","food from the edge,\nhardly pulled"),("all_pull0.1","food everywhere,\npulled"),("lean_push0.05","low food at the edge,\npushed away"),("lean_pull0.1","low food at the edge,\npulled"),("rich_pull0.03","high food at the edge,\npulled weakly"))
for i,(s,t) in enumerate(W):
    v=[q for q in Q if q["world"]==s and q["kind0"]=="ring" and q["d0"]>=5 and q["end"]=="kept"]; k=sum(q["kind1"]=="ring" for q in v); a.barh(i,len(v),height=.55,color="#e1e0d9"); a.barh(i,k,height=.55,color=B); a.text(len(v)+.4,i,f"{k} of {len(v)}",va="center")
a.set_yticks(range(len(W))); a.set_yticklabels([t for _,t in W],fontsize=10); a.invert_yaxis(); a.set_xlim(0,28); a.set_xlabel("rings that began 5+ cells from the edge and joined nothing"); a.set_title("D  Rings that are still rings at the end (blue)",loc="left",fontsize=12)
F.suptitle("Soap drawn to X, food from the box edge: 44 boxes from 10 random starts, nothing touched after the start",x=.02,y=.965,ha="left",fontsize=14); F.savefig("push-edge.png",dpi=130)
