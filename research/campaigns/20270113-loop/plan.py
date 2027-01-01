import json
S=range(229901,229909); f=lambda b,s,T,Be:dict(B=1.9,T=T,eta="inf",DF=.1,r=1.,chi=.3,b=b,seed=s,edge=True,re=10.,Ae=1.,Be=Be); C={}
for b in (.1,.07):
    for s in S: C[f"lean_pull{b:g}_{s}"]=f(b,s,4400,3.8)
for s in S: C[f"still_pull0.1_{s}"]=f(.1,s,2200,1.)
json.dump({"approved":"user's own words in this chat (after the report of 20270112): 'thank you, please do', answering: may I look into whether the beat moves the body and that changes how fast the next beat comes, pilots first",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring)",
"question":"beat -> place -> food -> next beat: does a ball's own beat change its own next beat by moving the ball?",
"what is changed, all before t = 0":"nothing in the law of 20270112 (soap and X attract, low food from the edge). b .1 and .07, twice as long (4400), 8 new whites. Comparison: edge food B 1.0, no beat (2200). No ball is ever held, moved or stopped; what a still ball does is read from the world with b = .002",
"sorted first":{"follows from the law":"food A is eaten at a rate that does not know X or Y, so a beat can change the food A a body gets ONLY by changing where the soap is (place, size). Soap goes to high X. That less food means a later beat was seen in 20270111","has to be computed":"whether a beat throws the body towards or away from the food, how far, whether the next beat follows that, whether rings do the same, whether a ball can go round and round"},
"what we think happens":"the side near the food fires first and burns out first; then the far side has more X and pulls the soap back (old.txt: slope of X turns from + to - 16 after the rise)",
"known before":"old.txt (20270112 looked at again), pilots on whites used there. The lines are drawn after them: .92/.90 and .91/.84. This asks whether it happens again in new whites",
"words":"FLASH = rise with a swing of mean X >= .5. Ball < 700 cells. Place before = depth 24 before the flash, way back = depth 100 after minus place before (+ = away from food). Only flashes at depth >= 2.5. f(A) = gap of hardly moving balls at food A, from 20270112 and pilots, FIXED NOW (lines.py still_map, nan below A .19)",
"lines":{"P1 MAIN":"pull .1 and .07 together: rank correlation of way back with the next gap, place before taken out, >= .7 (>= 25 flashes, >= 6 whites), and >= .5 with only the first flash of each ball",
"P2":"next gap / f(food just before the flash): thrown back >= 1.5 cells: >= 1.5 in >= 80 % (>= 10); gone forward >= 1: <= 1 in >= 80 % (>= 8) -> later than a ball that stayed",
"P3":"no-beat world: no ball ever goes back .5 within 124 (>= 4 balls on their way), while >= 40 % of flashes end >= .5 further back",
"P4":"rings: median way back <= 0 (forward) and gaps less spread than balls' (>= 10 flashes)",
"P5":"counted: second throw smaller than the first (expected >= 75 %); how many flashes a ball makes before it reaches the edge or the end; balls still going round at 4400 (expected: a few)"},
"expected":"P1-P4 yes",
"weak points":"way back and gap share the same stretch of time; the throw and the next gap could both come from how strong a flash was (listed after, not in the lines). A ball gives several flashes: not independent, hence the first-flash line. Flashes with no next one before the end are left out, which drops long gaps. The no-beat world differs in food B and is faster",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1); print(len(C))
