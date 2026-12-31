"""check.py : (1) no edge -> same as 20270110-bag/film.py bit for bit; (2) edge: soap the same as in the old world when hardly pushed? largest difference; seconds"""
import sys, time, importlib.util, numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent; C=H.parent
def get(nm,p): q=importlib.util.spec_from_file_location(nm,p); m=importlib.util.module_from_spec(q); sys.modules[nm]=m; q.loader.exec_module(m); return m
sys.path.insert(0,str(H)); new=get("nw",H/"film.py"); old=get("od",C/"20270110-bag/film.py")
sys.path.insert(0,str(C/"20270110-bag")); import bag
P={**bag.LAW,"B":1.9,"eta":float("inf"),"DF":.1,"r":1.,"chi":-.3,"b":-.002,"seed":229701}; k=dict(n=48,h=.6,ti=.3,n0=48)
o=old.grow(P,229701,60,**k); a=new.grow(P,229701,60,**k); print("no edge, all records identical:",all((x[0]==y[0]).all() and (x[1]==y[1]).all() for x,y in zip(o,a)),len(o))
t=time.time(); K={"from":0}; e=new.grow({**P,"edge":True,"re":10.,"Ae":1.,"Be":3.},229701,60,film=K,**k); print("edge: finite",np.isfinite(e[-1][1]).all(),"soap film differs by at most",max(int(abs(x[0].astype(int)-y[0]).max()) for x,y in zip(o,e)),"of 255; food A at end min %.3f max %.3f, on the rim %.3f"%(K["F"][-1][1].min(),K["F"][-1][1].max(),np.median(K["F"][-1][1][0])),round(time.time()-t),"s")
