import json
b0=dict(B=1.9,T=6200,eta="inf",DF=.1,r=1.,chi=-.3,M=.02)
C={f"b{round(-b*1000):03d}-{s}":{**b0,"b":b,"seed":s} for s in range(229501,229509) for b in (-.2,-.1,-.002)}
json.dump({"approved":"user's own words, relayed 2026-12-30T13:48:32Z, answering this chat's question: 'on to the reason of the delay, with the proposals'. Scope: pilots, registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring with a hole)",
"question":"why does a pushed soap ring beat later than an equally large unpushed one (01-06, 01-07)?",
"idea":"matter and food feel the push only through the soap field, so the reason sits in the ring's shape or density. Food A obeys -tau th A + DF lap A + r (1-th)+ (a-A) = 0: no beating matter in it, so A inside is fixed by the soap alone (reach.py) and comes BEFORE the beat. Slow soap (M .02) as in 01-07",
"known before":"pilots on 2 old whites x 4 pushes (pilots.txt): delay at equal size 1.48 1.42; at equal A inside .26 .27 (18-19 % left); all other single things leave 34-120 %; A falls step by step with the push; pairs with equal A beat within .02-.35 of each other. So these lines are set knowing the pilots. Small balls do not follow this line",
"cases are":"8 new whites 229501-508 x push -.2, -.1, -.002. The middle push is there to give overlap in A, so that slopes are stretched less",
"count":"rings kept over the last 1200. A = mean of A weighted by th over the ring and its rim (parts.py). Common slope from rings inside their own box only, all whites together (test.py). D = delay of push -.2 at equal 1000/size, L = what is left at equal A. A white counts if D >= .6; >= 7 needed. One white = one vote",
"lines":{
"E1 MAIN":"food reach is most of it: L/D <= .5 in all counted whites but at most one AND median <= .35. Food is not it: median >= .65. Between: partly / not decided",
"E2":"of the single things A, size, thickness, hole, pace, peak, edge, X, Y, B, work, A leaves the least (median |L|/D). Second line; many things are looked at, so it is not proof by itself",
"E3":"mean A of the rings falls -.002 > -.1 > -.2 in >= 7 of 8 whites",
"E4 no slope":"rings of one white, different push, A equal within .001: mean beat difference <= .4 (stronger minus weaker), from >= 5 pairs in >= 3 whites. Otherwise not read"},
"expected":"E1 food is most of it (about .2 left). E2 yes. E3 yes. E4 about .15",
"left out":"nothing of the three proposals. Balls first: done on old records (balls.txt). Food and density recorded: done. One thing at a time, one main thing chosen: E1",
"weak points":"slow soap only; one resolution; A stands for every feature of the soap that sets it, so another soap feature going hand in hand with A cannot be ruled out; what in shape or density lowers A is not separated; no hand is laid on the food to prove it (that would be touching)",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1)
print(len(C))
