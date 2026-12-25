import json
base=dict(cb=.06,a0=1.,kd=.003); G={}
def add(g,S,**c): G.update({f"{g}-{s}":{**base,**c,"seed":s,"T0":200} for s in S})
S=range(225801,225807)
add("alive",S,kp=.009,r=.2,B=2.1,T=1600); add("still",S,kp=.009,r=.2,B=1.6,T=1600)
add("nomake",S[:4],kp=0.,r=.2,B=2.1,T=1000); add("nofood",S[:4],kp=.009,r=0.,B=2.1,T=1000)
add("edgebeat",S[:3],kp=.008,r=.2,B=2.1,T=1600); add("edgestill",S[:3],kp=.008,r=.2,B=1.6,T=1600)
add("selfborn",S[:3],kp=.0065,r=1.,B=1.9,T=1000); add("flow",S[:3],kp=.009,r=.2,B=2.1,eta=.3,T=1000)
add("fine",[225801],kp=.009,r=.2,B=2.1,n=72,T=1000)
P={"dir":"evidence","approved":"user in this chat, 2026-12-25: go on until much is clear; decisions on the way are left to me within the principles. Whites are changed only before t=0; nothing is touched after",
"rung":"before R2, class B laws, 3D (2D not run: no soap ring with a hole lasts there). The rung is not raised",
"the white":"soap falls apart evenly (kd .003, life 333) and a thin broth of soap comes in evenly (cb .06, less than the about .08 beside a piece, so broth alone cannot keep a piece). Inside soap food A -> X -> soap (kp). Foods come back outside soap (r). B sets whether the chemistry beats",
"seen before (pilots, box 225701 only)":"k, l in PLAN_pilot.json: directions of alive, still, nomake, edge (B 1.9 / 1.6), flow (B 1.9) were seen in one box; nofood, selfborn, fine and edge at B 2.1 were not run. All boxes here but none of the results are new",
"lines":{
"L1 the ring lives":"alive: of rings there at t=200, >= 80 % kept at 1600, and rings kept in >= 5 of 6 boxes",
"L2 at its own size":"alive: median over kept rings of |soap(1420-1600)/soap(700-880) - 1| <= .10",
"L3 it is new matter":"follows from the law: of the soap molecules in the box at t=200 at most exp(-.003 x 1400) = 1.5 % are left at 1600. Said only if L1 and L2 pass. That molecules fall apart is PUT IN; that the ring stays is not",
"L4 it needs to make its own soap":"nomake: of rings there at t=100 at most 10 % kept at 1000",
"L5 it needs food":"nofood (r 0: only the food of the start): of rings there at t=100 at most 10 % kept at 1000, and no ring or ball has a beat after t=600",
"L6 it beats":"alive: >= 80 % of kept rings pass the beat rule (uniform.beats, from t=200) with a median spacing of 150-210; still: at most 10 % of kept rings pass",
"L7 the beat brings food":"alive against still, same boxes, t 400-1600, food A eaten per soap: brings = mean of 6 ratios >= 1.03 and >= 5 of 6 above 1; does not = all 6 within .97-1.03",
"L8 the beat keeps alive at the edge of hunger":"edgebeat against edgestill: median time at which rings of t=200 are lost (kept = 1600), per box: helps = later by >= 100 in 3 of 3; harms = earlier by >= 100 in 3 of 3; else undecided",
"L9 beat not of the even white":"selfborn (r 1, B 1.9: the even white's swing dies, even.py): >= 80 % of rings of t=200 kept at 1000, >= 80 % of these beat",
"L10 with a liquid":"flow: >= 80 % of rings of t=200 kept at 1000 and beating; share of A carried by the flow into soap < 5 % (flow does not feed) / >= 5 % (feeds)",
"L11 fine grid":"72^3, one box: >= 80 % of rings of t=200 kept at 1000 and beating, spacing within 10 % of the same box at 48^3"},
"answers":{
"(a) does flow of food become a beat":"yes for food passing through = L5 (beat part) and L6 and L9; it is not the liquid flow (that was answered no before)",
"(i) does the beat carry the next energy":"yes = L7 brings and L8 helps; no, in this law = L7 does not and L8 not helps; else cannot be decided",
"(u) does the form stay while the inside is replaced":"yes, in this law = L1, L2, L3 with L4"},
"expected":"L1, L2, L4, L5, L6, L9, L10 (< 5 %), L11 pass; L7 does not (the law of A does not contain the beat: it is linear and has no X); L8 harms or undecided. Least sure: L5, L9",
"counting":"a joined ring counts as lost. The unit is the box", "cases":G}
json.dump(P,open("PLAN.json","w"),indent=1); print(len(G))
