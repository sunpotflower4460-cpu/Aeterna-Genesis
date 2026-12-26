import json
b=dict(cb=.06,a0=1.,kd=.003,T0=200,r=.2,B=2.1,g=0.,kp=.008,T=1400); G={}; S=range(226101,226107)
def add(name,S,**c): G.update({f"{name}-{s}":{**b,**c,"seed":s} for s in S})
add("full",S); add("steady",S,puavg=1,tm=200.); add("weak",S,b=-.05)
for n,c in (("full",{}),("steady",{"puavg":1,"tm":200.})): add(f"half_{n}",S[:1],**{**c,"dt":.025,"T":800})
P={"dir":"evidence","approved":"user in this chat, 2026-12-26: go on with 'why do rings close just before the beat'. The whites are changed only before t=0; nothing is touched after",
"rung":"before R2, class B laws, 3D (2D not run: no soap ring with a hole lasts there). The rung is not raised",
"question":"why does a hungry beating ring close just before the beat? The beat reaches the soap in two ways only: soap is made of X, and X pushes on the shape (b). Is it the push?",
"groups":"full: hungry beating white of 20261225-living-ring (b -.2, no attraction of food). steady: the same, the shape is pushed by the running average of X over 200 (a CONTROL, not a law of nature; soap is still made with the beat). weak: a law without any control, the push four times weaker (b -.05). half_: half the time step, one box, told only",
"seen before":"the old records: 24 of 26 rings of the full white and 21 of 21 of the attracting white closed 4-24 before a peak. Pilots, one old box (225801): full 3/3 closed at 560, b -.1 3/3 at 720-724, b -.05 and steady none by 1000. The dip of Q4 in old records: full -.04 to -.11, steady +.04, b -.05 +.02 (the lines were set knowing this). Averaging the MAKING was tried and dropped: more soap early, other rings. These six boxes are new",
"put in":"the push and its strength, the averaging in the control, making, falling apart, foods. Not put in: rings, beats, when or whether a ring closes",
"amended before any case was finished or read, 2026-12-26":"looking at the shape of one old ring showed that a hole shut by a beat OPENED again 12 later, while beat.track had stopped there and called the ring closed. The first form of Q1-Q3 (commit before this one) used that time. Now rings are followed on (holes.py): LOST = the hole shuts and stays shut >= 200 (one beat), or the ring joins, goes or gets a second hole; a shorter shut is a momentary shut. Kept, or shut at the end for less than a beat = 1400. The limits are unchanged",
"lines":{
"Q1 it is so again":"full: the FIRST shut of the hole (momentary or for good) of each ring that ever shuts: >= 80 % start 0-28 before the nearest peak of X inside soap of the box (by chance about 15 %). At least 6 such rings",
"Q2 the push shortens life":"loss time (median over rings of t=200 of a box, kept = 1400), steady - full: later in all boxes but at most one, and median >= 100",
"Q3 also without a control":"the same, weak - full",
"Q4 the fall before the beat is the push":"for every ring of t=200, over the beats of its first 400 (hole open or shut): change of its cells from 28 before the peak of its X to the peak, divided by the cells 28 before; median over rings of a box. full <= -.03 in >= 5 of 6 boxes, and steady above full by >= .03 in >= 5 of 6"},
"answer":"the push of the beat closes them = Q1, Q2, Q3, Q4 all pass. The push shortens life, but how is not settled = Q2 and Q3 pass, not all of Q1, Q4. Else cannot be decided",
"told, no line":"share of first shuts that open again within 200; Q3 with steady instead; share of closures before the beat in steady and weak; soap of the ring before closing; food eaten per soap; joined rings left out",
"expected":"Q1 and Q4 pass, many shuts open again. Q2 and Q3 pass, but now less sure than before the amendment: the push may only shut holes for a moment. Least sure Q3",
"counting":"a joined ring counts as lost; the unit is the box; a box without a ring at 200 in one of the two groups is left out, at least 5 boxes needed","cases":G}
json.dump(P,open("PLAN.json","w"),indent=1); print(len(G))
