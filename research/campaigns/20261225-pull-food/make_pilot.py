import json
b=dict(cb=.06,a0=1.,kd=.003,seed=225701,T0=200,r=.2)
P={"dir":"pilots","what":"to find how strong a pull g still gives rings; one box (225701); nothing is concluded from pilots","question":"food A and product X attract (one energy g A X, before t=0, same everywhere). Does a BEAT then bring more food than a steady X, and does it keep a hungry ring alive?","a, why":"kp .008 = edge of hunger; g small and middle, beating and quiet",
"a":{f"a-g{g}-B{B}":{**b,"kp":.008,"B":B,"g":-g,"T":1000} for g in (.3,.6) for B in (2.1,1.6)}}
json.dump(P,open("PLAN_pilot.json","w"),indent=1)
