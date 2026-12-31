import json
O="20270110-bag/evidence/b002-229708.npz"
json.dump({"note":"pilots, old white, not evidence","cases":{f"{f}-{m}-229708":dict(B=1.9,T=2200,eta="inf",DF=.1,r=1.,chi=-.3,b=-.002,seed=229708,old=O,middle=m,re=10.,Ae=a,Be=b) for f,a,b in (("lean",1.,3.8),("rich",3.,5.7)) for m in ("bag","ring")}},open("PILOT.json","w"),indent=1)
