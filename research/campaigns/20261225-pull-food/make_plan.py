import json
b=dict(cb=.06,a0=1.,kd=.003,T0=200,r=.2,B=2.1); G={}; S=range(226001,226007)
def add(name,S,**c): G.update({f"{name}-{s}":{**b,**c,"seed":s} for s in S})
for q,c in (("now",{"g":-.3}),("avg",{"g":-.3,"tm":200.})):
    add(f"fed_{q}",S,kp=.0095,T=1000,**c); add(f"hungry_{q}",S,kp=.008,T=1400,**c)
    add(f"plus_{q}",S[:3],kp=.0095,T=600,**{**c,"g":.3}); add(f"half_{q}",S[:1],kp=.0095,T=600,dt=.025,**c)
add("fed_none",S,kp=.0095,T=600,g=0.)
P={"dir":"evidence","approved":"user in this chat, 2026-12-25: go on, straight to the main run. The whites are changed only before t=0; nothing is touched after",
"rung":"before R2, class B laws, 3D (2D not run: no soap ring with a hole lasts there). The rung is not raised",
"question":"when food A and the product X attract (one more term in the energy, even, from the start), does the BEAT then carry the next food in and keep a hungry ring alive?",
"the pairs":"now: A is pulled by X as it is, so with the beat. avg: A is pulled by the running average of X over 200 time units: the same steady pull, (nearly) no beat in it. Same first white, same foods, both beat. Any difference = the work of the beat in the pull. avg is a control and not a law of nature",
"put in":"the attraction and its strength -.3 (-.6 broke in a pilot), made of soap kp, falling apart, thin broth, foods. Not put in: rings, beat, whether food moves with the beat, whether more comes in all",
"seen before (pilots, box 225701 only)":"fed kp .01 and hungry kp .0088: link .82/.84 now, .42/.38 avg; eaten now/avg .982 in both; all rings kept. Loss at kp .008 seen for now only (812). These boxes are all new; plus and half not run in a big box",
"lines":{
"P1 food moves with the beat":"fed: link of X inside with A inside (t 204-600) >= .6 with now, and larger than with avg, in >= 5 of 6 boxes",
"P2 more in all":"fed: A eaten per soap, t 204-600, now / avg: brings = mean >= 1.03 and >= 5 of 6 above 1; takes = mean <= .97 and >= 5 of 6 below 1; nothing = all 6 within .97-1.03; else undecided",
"P3 keeps the hungry alive":"hungry: median time of loss of rings of t=200 (kept = 1400), now - avg: helps = later in all boxes but at most one and median >= 50; harms = the reverse; else undecided. At least 5 boxes with rings",
"P4 rings live here":"fed now: >= 80 % of rings of t=200 kept at 1000, >= 80 % of these beat after 600"},
"answer":"beat brings food and keeps the ring = P1, P2 brings, P3 helps. In and out with the beat but nothing more in all = P1, P2 nothing or takes, P3 not helps. Else cannot be decided",
"told, no line":"P2 for hungry; plus: the same pair with g +.3 (A and X push each other away), 3 boxes; half: the same pair with half the time step, 1 box; fed_none",
"expected":"P1 and P4 pass. P2 nothing (slightly below 1). P3 undecided or harms. So: in and out, nothing more. Least sure P3",
"counting":"a joined ring counts as lost; the unit is the box","cases":G}
json.dump(P,open("PLAN.json","w"),indent=1); print(len(G))
