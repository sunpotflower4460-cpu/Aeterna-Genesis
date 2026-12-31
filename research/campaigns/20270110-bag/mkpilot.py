import json
c=lambda s,b,**k:dict(B=1.9,T=2200,eta="inf",DF=.1,r=1.,chi=-.3,b=b,seed=s,**k)
json.dump({"note":"old whites; not evidence. 229612 closes about 600, 229603 pushed about 500, 229611 pushed about 700, 229608 pushed stays an open cup; big64 = the same law in a box 2.4 times as roomy","cases":{"b002-229612":c(229612,-.002),"b200-229611":c(229611,-.2),"b200-229608":c(229608,-.2),"b002-229602":c(229602,-.002),"big64-229301":{**c(229301,-.002),"n":64,"T":1200},"big64-229302":{**c(229302,-.002),"n":64,"T":1200}}},open("PILOT.json","w"),indent=1)
