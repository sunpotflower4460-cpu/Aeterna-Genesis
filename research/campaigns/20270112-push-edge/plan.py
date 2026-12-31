import json
W=dict(lean=dict(edge=True,re=10.,Ae=1.,Be=3.8),still=dict(edge=True,re=10.,Ae=1.,Be=1.),rich=dict(edge=True,re=10.,Ae=3.,Be=5.7),all=dict(edge=False))
S=[229801+i for i in range(10)]
def f(w,b,s): return dict(B=1.9,T=2200,eta="inf",DF=.1,r=1.,chi=.3*(1 if b>0 else -1),b=b,seed=s,**W[w])
nm=lambda w,b,s:f"{w}_{'push' if b<0 else 'none' if b<.01 else 'pull'}{abs(b):g}_{s}"
C={}
for i,s in enumerate(S):
    for w,b in (("lean",.1),("rich",.03),("still",.1),("lean",.002),("all",.1),("lean",-.05)):
        if i<6 or (w,b) in (("lean",.1),("rich",.03)): C[nm(w,b,s)]=f(w,b,s)
json.dump({"approved":"user's own words, relayed 2026-12-31T12:06:48Z: 'to the strong-push setting, with the proposals', answering this chat's question whether, with the beat pushing the soap strongly, rings move towards the food and change their own beat, pilots first. Scope: pilots, registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring)",
"question":"soap and X attract (or avoid) each other, food comes only from the box edge. Do rings and balls go towards the food, and does their beat start, stop or change because of the way they went?",
"what is changed, all before t = 0":"b and chi (how soap and X act on each other; same sign, so one energy), where food comes back and how much. The box edge is at index 0, not chosen. New whites 229801-810, never run",
"sorted first (proposal 2)":{"follows from the law we put in":"soap goes where b X is high. X averaged over time is close to food A in place. So b > 0 goes to the food, b < 0 away from it: on paper a ball goes at a speed of about 1.5 b times the slope of X. The DIRECTION IS PUT IN, not a finding. From 2027-01-11: at low food bodies near the edge beat and deep ones do not; at high food the other way. So N1 and N4 ask whether both hold together while a body is on its way, they are half expected","has to be computed":"whether a ring stays a ring on the way, how far it goes in 1900, whether the beat really starts or stops on the way and where, whether the beat is needed for the move (N2), how they end"},
"known before":"pilots.txt, pilots2.txt (whites 229708, 229701). All lines drawn after them. b = .2 made lumps, few rings: not used. High food needs a weaker pull (.03), else one lump",
"words":"body = soap body of t = 300 under 2000 cells, followed for >= 800, read until it joins or is taken in (size x 1.5 in one record). depth = distance of its centre from the nearest edge plane, cells, mean of 25 records. way = start depth - end depth. QUIET = swing of mean X < .1 in the first 300. BEAT at the end = swing >= .1 in the last 600 and >= 2 rises in the last 800",
"lines":{"N1 MAIN":"low food, pull .1 (10 whites): quiet bodies with way >= 5: >= 80 % beat at the end; quiet with way < 2: <= 20 %. >= 8 movers from >= 5 whites, >= 5 that stayed -> moving to the food turns the beat on",
"N2":"same, edge B too low for a beat (6 whites): >= 4 bodies from depth >= 5 go >= 5, none of them beats -> the move does not need the beat",
"N3 (law check, proposal 2)":"median way, start depth >= 5: low food pull .1 >= 3; food everywhere pull .1 within 1; hardly pulled (.002) low food within 1; push .05 <= -1",
"N4 (proposal 3)":"high food, pull .03 (10 whites): bodies that beat (>= 2 rises) on the way and come to depth <= 1.5 after >= 5: >= 80 % have no beat (swing < .1) at the end, >= 5 bodies -> the same move turns the beat off when food is high",
"N5":"food A at the first beat of N1's movers, rings and balls: listed. Expected rings .18-.25, balls .33-.42 (pilots: .21; .37-.40)","N6":"rings that went >= 3 at low food: how many are still rings, how they end: counted","N7":"push .05: bodies not quiet at first, pushed >= 3 away: how many still beat: counted. Expected: less than half"},
"expected":"N1 yes; N2 yes; N3 yes; N4 direction yes, number of bodies may be too few; N6 most still rings, but most join another body at the edge",
"proposals":"1 used (strengths scouted; .1 low, .03 high food); 2 used (food everywhere, and the direction worked out first); 3 used (low and high)",
"weak points":"lines drawn after pilots. Which bodies move is not dealt out by us: movers and stayers differ in place. 6-10 whites are the independent number, not bodies. A and B change together along the way. Pull .1 and .03 differ, so low and high food are not the same but for food. b = .002 has chi = +.3",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1); print(len(C))
