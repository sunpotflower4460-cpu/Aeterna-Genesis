import json
b0={"B":1.9,"T":6200,"eta":"inf","DF":.1,"r":1.0,"chi":-.3,"M":.02}
C={f"{n}-{s}":{**b0,"b":b,"seed":s} for s in range(229401,229409) for n,b in (("push",-.2),("nopush",-.002))}
json.dump({"approved":"user's own words, relayed 2026-12-30T03:37:00Z, answering this chat's question: 'on to the comparison of how easily the soap moves, with the proposals'. Scope: pilots, registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring with a hole)",
"question":"a pushed ring beats slower than an equally large unpushed one (20270106-no-beat, N5). Is it because it BREATHES, or only because it is pushed?",
"idea":"M = how easily the soap moves, one uniform number fixed before t=0. The energy is unchanged, so resting shapes and the push are the same; slow soap cannot follow the beat, so it breathes less. M .02 here against the finished M 1 boxes of the same 8 whites. Nothing is touched after t=0",
"known before":"M 1, these 8 whites: delay R = .90 1.33 1.22 .95 1.35 .80 1.62 1.57 (median 1.28). Pilots on 2 other whites (pilots.txt, pilots2.txt): M .25 takes 15-23 % off the breath, .04 51-67 %, .02 73 % (one box). Spacing with the size taken out: pushed 92.3 91.8 (M 1), 92.4 92.1 (.25), 92.3 92.3 (.04), 92.4 (.02); unpushed 90.7 90.9 (M 1), 90.6 90.9 (.25), 90.9 (.04). So hardly any change",
"count":"look.py: rings followed over the last 1200 (5000 to 6200; soap age M x time = 100 to 124). One white = one vote. R = spacing(push) - spacing(nopush) + 7.298 (1000/size_push - 1000/size_nopush), same curve as before. >= 7 counted whites needed",
"lines":{
"Q0 tool":"a white counts if both boxes keep >= 1 ring and breath(push, M .02) <= .4 x breath(push, M 1)",
"Q1 MAIN":"ratio = median R(M .02) / median R(M 1) over the counted whites. NOT the breath (the push itself is enough): R(M .02) >= .6 in all but at most one, and ratio >= .75. The breath: ratio <= .5. Between: both / not decided. If the delay came from the breath in proportion, the ratio would be about .3",
"Q2 equal sizes":"the same with single rings of 850-1350 cells only (no stretching of the curve; box mean of R from such rings; both boxes must have one). If its ratio falls on another side of the Q1 lines, the answer is called fragile. >= 5 whites needed",
"Q3 slow soap alone":"nopush M .02 minus nopush M 1, size taken out: median within +-.3 = the slowness alone does not change the beat"},
"expected":"Q0 holds in most. Q1 NOT the breath (from the pilots; before them I leaned to 'partly the breath'). Q2 same. Q3 holds",
"left out":"proposal 3 (push averaged over time): the push would no longer come from the one energy, so it is no lawful white; M does the same job without that",
"weak points":"the M 1 half was known when the lines were set. Soap age is 100-124 here and 400-1600 there: rings may differ in size and shape beyond the size correction. Breath is reduced, not removed. One resolution. 'Not the breath' would leave open WHY the push slows the beat (shape, or where X sits)",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1)
