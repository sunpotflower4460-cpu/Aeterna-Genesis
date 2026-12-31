import json
c=lambda s,b,**k:dict(B=1.9,T=2200,eta="inf",DF=.1,r=1.,chi=-.3,b=b,seed=s,**k)
C={f"b{round(-b*1000):03d}-{s}":c(s,b) for s in range(229701,229713) for b in (-.002,-.2)}; C.update({f"big64-{s}":{**c(s,-.002),"n":64,"T":1200} for s in range(229713,229717)})
json.dump({"approved":"user's own words, relayed 2026-12-31T01:58:49Z: 'look into the bag, with the proposals', answering this chat's question whether food and beat inside and outside the bag may be looked into with new whites, pilots first. Scope: pilots, registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (in 2D a closed line is not a bag in this sense, and 2D keeps no ring to compare with)",
"question":"the hollow bag that closes by itself: is its shut-in water different from the water outside, and what sets the beat of its wall?",
"known before":"24 boxes of 01-09 looked at after their own reading (all 9 unpushed bags beat about 74.2 whatever their size; ring line would say about 80.8), pilots on old whites (pilots.txt, wall_pilots.txt). So G1, G2, G3 ask whether it happens AGAIN in new whites; they are not blind",
"sorted first (proposal 1)":{"follows from the law we put in":"food in the shut-in water: food comes back at every place in the water (r = 1) and spreads only sqrt(DF/r) = .32, half a cell, so shut-in water must have almost the food of open water. X, Y are neither made nor used in water, so X, Y there must in the end settle to what the wall's mean asks for (soap repels X by chi), inside as outside","has to be computed":"whether bags form at all, how the mouth shuts, how long X, Y inside differ, the wall's beat, whether the wall beats together, whether a roomier box has bags too"},
"cases are":"12 new whites 229701-712 x push -.002 and -.2 in the usual box; 4 more new whites 229713-716, hardly pushed, in a box 64 cells wide (2.4 times the room, same law, same mean, to 1200)",
"words":"BAG = the big body shuts off > 50 cells of water in every record of the last 400. Beat = mean of the last 5 spacings",
"lines":{
"G1 MAIN":"hardly pushed bags of both box sizes (>= 5 whites, largest >= 1.3 x smallest): beat within 74.2 +- .5 in all but at most one -> one clock, whatever the size. Two or more outside -> not",
"G2 (proposal 3)":"ring line, slope -123.9 unchanged, started from the rings of the same box: guess = rings' beat - 123.9 x (A bag - A rings). Median |miss| <= 1: the ring line holds for bags; >= 3: it misses; else between",
"G3":"wall.py: the recorded wall alone (its soap from inside to outside, held still, the law's four equations along one radius, nothing fitted): beat within 1 of the recorded one in all hardly pushed bags but one -> the wall's own make-up is enough to give the beat. The same wall put twice as far out: |change| <= .5 -> size does not matter to it",
"G4":"water at least 3 cells from soap. Food in-out: |A| <= .005 (law, a check). X in-out in the last 300 against 600-900 (usual box, >= 5 bags): <= .05 and smaller than before in >= 80 % -> only a head start that fades, not an inside of its own; > .05 and >= .8 of before in >= 80 % -> a lasting difference; else between",
"G5 (proposal 2)":"mouths that shut after 270: beats before and after. >= 3 closings needed: first beat while open at least 1 slower than the mean of the last three listed after closing, in all -> cups quicken while they shut. Fewer: only described",
"G6":"spread of phase over the wall <= .05 beat in >= 80 % of hardly pushed bags (usual box, >= 5) -> the whole wall beats together. Pushed ones listed",
"G7":"roomier box: bags in at least 2 of 4 -> bags are not a product of the small box"},
"expected":"G1 yes 74.2; G2 misses by about 6-7; G3 yes, about .4 low; G4 fades; G5 quicken; G6 yes for hardly pushed, looser for pushed; G7 yes",
"proposals":"all three used: 1 = sorted first, 2 = G5 (records every 4, from 100; many mouths shut before 100 and are missed; open cups that never shut are listed beside), 3 = G2",
"weak points":"whether a white makes a bag cannot be chosen. G3 holds the soap still and round; it shows the wall is ENOUGH, not that nothing else could do it. The value 74.2 belongs to these foods and this law. In the roomier box the end is earlier (1200)",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1); print(len(C))
