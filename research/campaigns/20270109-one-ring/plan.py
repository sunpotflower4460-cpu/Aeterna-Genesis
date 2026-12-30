import json
C={f"b{round(-b*1000):03d}-{s}":dict(B=1.9,T=2200,eta="inf",DF=.1,r=1.,chi=-.3,b=b,seed=s) for s in range(229601,229613) for b in (-.002,-.2)}
json.dump({"approved":"user's own words, relayed 2026-12-30T22:59:13Z: 'follow one ring, with the proposals', answering this chat's question whether one ring may be followed in time to see if shape, food and beat change together. Scope: pilots, registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring with a hole)",
"question":"does ONE ring, in one untouched box, change its own beat over time when its shape changes, by way of the food inside it?",
"idea":"easily moving soap (M 1). Every ring there at 400 is followed to 2200, beat by beat: size, food A inside, spacing. Nothing is touched after t=0",
"known before":"pilots on 2 old whites (pilots.txt): 4 shrinking rings in one box: beat change / expected 1.11; 8 steady rings: |beat change| median .08, largest .30. The lines are set knowing this (the F2 limit was widened from .2 to .3 after the pilots)",
"cases are":"12 new whites 229601-612 x push -.002 and -.2. Which rings change cannot be chosen; it comes out of the box",
"words":"start / end = mean of the first / last 5 beats of a ring. CHANGING = |change of A| >= .003 ; steady = < .001 ; the rest is listed, not counted. Expected beat change = -123.9 x change of A: the slope found between DIFFERENT rings in ANOTHER soap (M .02, 01-08), fixed before",
"lines":{
"F1 MAIN":"white by white, beat change / expected over its changing rings (>= 5 whites needed). One ring's beat follows its food: .5 to 1.5 in all whites but at most one AND median .7 to 1.3. It does not: median < .3 or > 2. Between: partly / not decided",
"F2":"steady rings (>= 8 from >= 3 whites): |beat change| <= .3 in >= 90 % and median <= .15 -> time alone does not move the beat",
"F3":"change of A computed with this ring's soap alone / with everybody's: .9 to 1.1 in every changing ring -> the food changed through the ring's own soap. NOTE this is nearly built into the law: food comes back at every place in the water (r = 1) and spreads slowly, so neighbours can hardly reach it. It is a check, not a discovery",
"F4 order":"beat number at which half of the change is done, for size, A, beat. Beat minus A: median within +-1 = together, order not readable; >= +1 food first; <= -1 beat first, which would speak against the idea. A follows the soap at once by its equation, and a beat is read once in about 85, so nothing finer than one beat can be said"},
"expected":"F1 yes, about 1. F2 holds. F3 own soap. F4 together, not readable",
"left out":"nothing of the three proposals; F3 and F4 carry their limits with them",
"weak points":"WHY a ring changes its shape is not shown to be its own doing: in the pilots the rings shrank in a box where one very big ball swallowed soap. Size and food change together inside one ring, so F1 cannot tell them apart (01-08 did, between rings). Rings of one box also pull each other's beat while they fall into step",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1); print(len(C))
