import json
base=dict(cb=.06,a0=1.,kd=.003); G={}
def add(g,S,**c): G.update({f"{g}-{s}":{**base,**c,"seed":s,"T0":200} for s in S})
S=range(225901,225907)
add("quiet",S,kp=.009,r=.2,B=1.6,T=1600); add("selfborn",S,kp=.0065,r=1.,B=1.9,T=1600)
add("nomakeq",S[:3],kp=0.,r=.2,B=1.6,T=600); add("nomakes",S[:3],kp=0.,r=1.,B=1.9,T=600)
add("nofoodb",S[:3],kp=.009,r=0.,B=2.1,T=1000); add("nofoods",S[:3],kp=.0065,r=0.,B=1.9,T=1000)
add("edgebeat",S,kp=.008,r=.2,B=2.1,T=1400); add("edgequiet",S,kp=.008,r=.2,B=1.6,T=1400)
P={"dir":"evidence2","why":"PLAN.json was read (result.json, unchanged): (a) and (u) came out 'cannot be decided' by its lines, (i) 'no, in this law'. This second plan has new boxes only (225901-) and is fixed before any of them is run. Its lines were chosen AFTER seeing the first 33, so it is a check on new boxes of what was seen there, not a rescue of the first lines: those stay failed",
"rung":"before R2, class B laws, 3D only. The rung is not raised. Nothing is touched after t=0",
"what was seen first":"quiet white 23/23 rings kept; beating white 16/22, lost in the two boxes with a big ball (2763, 2874 soap cells at t=200); beating rings closed at about 820-870 soap cells, quiet ones at about 760-790; edge rings lost earlier with the beat by 268, 86, 116; L5 failed by one small ball with ONE bump of 15 % at t=972; selfborn rings 10/10 kept to 1000",
"lines":{
"M1 form stays, quiet":"quiet: >= 80 % of rings of t=200 kept at 1600, rings kept in >= 5 of 6 boxes, median |soap(1420-1600)/soap(700-880) - 1| <= .10; nomakeq: at most 10 % of rings of t=100 kept at 600",
"M2 form stays, beating":"selfborn: the same three lines, nomakes the same; and >= 80 % of kept rings pass the beat rule from t=200",
"M3 no food, no lasting beat":"nofoodb and nofoods: at most 10 % of rings of t=100 kept at 1000, and no ring or ball passes the beat rule on t >= 600 (three beats, last at least .7 of first); selfborn: >= 80 % of kept rings pass the same rule on t >= 600",
"M4 the beat shortens life in hunger":"edgebeat against edgequiet, median loss time of rings of t=200 (kept = 1400) per box: shortens = earlier in 6 of 6 and the median difference >= 100; lengthens = the reverse; else undecided",
"M5 why":"soap of a ring at its last record before closing, median per box: beating 800-880 and quiet 740-800, beating larger in every box where both close"},
"answers":{"(a)":"yes, food passing through becomes a beat = M3 and L6 (first plan) and M2's beat part","(i)":"stays 'no, in this law' (first plan). M4 shortens = the beat is a burden at the edge of hunger; lengthens = the first answer is withdrawn","(u)":"yes, in this law, for the quiet ring = M1; for a beating ring too = M2 (at most exp(-.003 x 1400) = 1.5 % of the first molecules left, by law). If only M2's size line fails: hole stays while the ring still grows"},
"expected":"M1, M3 pass; M4 shortens; M5 passes. M2 least sure: soap of selfborn boxes was still growing at 1000 (.19 -> .21), so the size line may fail or rings may join","counting":"as in PLAN.json", "cases":G}
json.dump(P,open("PLAN2.json","w"),indent=1); print(len(G))
