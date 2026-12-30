import json
b0={"B":1.9,"T":1600,"eta":"inf","beat":1,"DF":.1,"r":1.0,"chi":-.3}
C={f"{n}-{s}":{**b0,"B":B,"b":b,"seed":s} for s in range(229401,229409) for n,B,b in (("push19",1.9,-.2),("push17",1.7,-.2),("push15",1.5,-.2),("nopush",1.9,-.002))}
json.dump({"approved":"user's own words, relayed 2026-12-30T00:45:38Z in answer to this chat's question: 'compare with boxes where no beat arises, with the proposals'. Scope: registration, run, report; no merge, no next experiment",
"rung":"before R2, class B, not raised. 3D only (2D keeps no ring with a hole)",
"question":"rings in boxes with a strong push were larger. Did the BEAT enlarge them, or only the substance being there and pushing?",
"idea":"same push b -.2; the uniform food strength B0 decides whether a beat arises: 1.5 and 1.7 none, 1.9 yes. nopush (b -.002) is the size without a push. Only B0, b and the seed differ, all fixed before t=0. Nothing is touched afterwards",
"known before":"20270105-own-beat (4 old whites): push -.2 rings larger than push -.002 by 279, 532, 291, 376. Pilots (pilots.txt, 2 of those whites): no beat at 1.5 and 1.7 (swing of X <= .004 against .8 at 1.9); ring size 1145/1147/1148 and 1622/1651/1656 at B0 1.5/1.7/1.9: hardly any difference",
"count":"size.py. 8 NEW whites, one white = one vote (mean size of its rings kept 400 to 1600). A white counts for a line if both boxes keep >= 1 ring; >= 7 counted whites needed, else not decided. 'nearly all' = all but at most one",
"lines":{
"N0 tool":"beat <= .02 in every B0 1.5 / 1.7 box and >= .4 in every 1.9 box; a box that fails is left out and named",
"N1 MAIN: the beat enlarges rings":"S = size(push19) - size(push17). Yes: S > 0 in nearly all and median S >= 100. No: median of |S| <= 50. Else not decided",
"N2 the push without a beat enlarges rings":"size(push17) - size(nopush) > 0 in nearly all and median >= 100: yes. Median <= 50: no. Else not decided",
"N3 smooth or sudden":"only if N1 is yes: median S is >= 100 more than the median of size(push17) - size(push15): sudden, so the beat. Else it may be the amount of material",
"N4 very big ball":"big = a ball kept to the end with mean soap >= 3500. It arises after the breaking, so picking boxes by it can bias; N1 is read over all whites first, then N1 and N2 again for whites whose two boxes agree (both with, both without). If the sign of the median differs from all whites, the answer is called fragile",
"N5 the open question of 20270105":"spacing of the beat at push19 minus nopush, at equal size: R = difference + 7.298 * (1000/size19 - 1000/size_nopush) (curve found afterwards on the old whites, fixed here). Yes, slower: R >= .6 in nearly all. No: median |R| <= .3. Else not decided"},
"expected":"N0 holds. N1 NO (from the pilots; before them I leaned to yes). N2 yes. N4 same. N5 yes, about +1.3",
"weak points":"B0 also changes Y and the pull on food; mean X is nearly the same. A box where a big ball arises in one setting only can give a large S. One resolution, one push. N1 no = 'the beat does not enlarge', it does not say that the beat never changes shape: it breathes. N5 yes = the push changes the speed, not one ring by itself",
"cases":C},open("PLAN.json","w"),ensure_ascii=False,indent=1)
