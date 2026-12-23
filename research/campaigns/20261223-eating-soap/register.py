"""writes PLAN.json (run once, before any registered run)"""
import json
c = {}; A = lambda w, m, kd, kp, eps, T, seed, **k: dict(white=w, mean=m, kd=kd, kp=kp, eps=eps, T=T, seed=seed, every=5, n=48, dim=3) | k
for i in range(12):
    c[f'still-{224601+i}'] = A('still', -.9, .01, .03, 0, 1000, 224601+i); c[f'fed-{224601+i}'] = A('fed', -.9, .01, .03, 0, 1000, 224601+i)
for i in range(8):
    for w in ('fed', 'once', 'none'): c[f'{w}slow-{224601+i}'] = A(w, -.9, .003, .01, 0, 1000, 224601+i)
for e in (.01, .05):
    for i in range(8):
        for w in ('still', 'fed'): c[f'{w}-heat{e}-{224621+i}'] = A(w, -.92, .01, .03, e, 600, 224621+i)
for i in range(3): c[f'flat-fed-{224601+i}'] = A('fed', -.9, .01, .03, 0, 1000, 224601+i, n=256, dim=2)
json.dump(dict(version=1, rung="R1 (eats and keeps its form); law class B, so no rung is claimed whatever comes out",
question="Soap made from food and falling apart, the same everywhere, in the white from the start. Does a donut keep its form while its stuff is replaced, better than soap that neither eats nor falls apart? Does it breathe by itself? Do ball, rod and donut each stay what they are (a memory in the form) while the stuff goes?",
rule_from_user="Only the field before the symmetry breaking may be changed: the stuff, its amount, the law. After that nothing is added, stopped, poked or put back.",
placed="law, numbers, mean, noise .01 at the start (same for the same seed in every white); heat: even random stirring from t=0 at a fixed strength. The soap energy likes tubes: in the law.",
whites="still = no making or falling apart. fed = food keeps coming, in balance from t=0, soap lives 1/kd = 100 on average. fedslow = same, 333. onceslow = the same food at the start and none after. noneslow = no food; its soap only falls apart, so it is expected to lose by arithmetic, not as evidence.",
renewal="Falling apart does not depend on place, so all first soap left anywhere in the box is exp(-kd t) of the start: at t=1000 0.0045 % (fed), 5 % (fedslow). This is arithmetic from the law, not a measurement of one donut.",
prior_access="20 pilots, all in pilots.txt with settings, seed 1, read. Renewal 1/kd = 33 to 1000 kept 3-4 donuts to t=400; 1/kd = 10 and 3.3 grew nothing. The eight older still boxes at mean -.90 (seeds 224501-508), read with the same rule: 16 donuts at t=200, 8 kept to 1000; this is why -.90 is used as the breakable condition. Three older still boxes at -.92, untouched, to t=10000: 12 of 12 donuts there, size within 3 % over the last 2000.",
measurement="run.py read(): born = followed ring, one hole, no branch, at t=200. kept = same ring still there and plain at T. breathes: rule of fed-whites on sizes every 5 time units from t=200 (chance gives up to about 11 %). fates(): kind of each piece at t=200 and at T.",
main_test="kept share = all kept / all born over 12 seeds, fed minus still. Exact test: swap the two whites within a seed in all 4096 ways, one-sided. 'Eating helps' = difference >= 0.25 AND p < .05. 'Eating hurts' = the same the other way. Else: no difference shown (not the same as no difference).",
predictions=dict(E1="fed keeps more than still by >= 0.25, p < .05", E2="donuts of one box are more alike in size at the end when fed: mean over boxes with >= 2 kept donuts of (sd/mean) is lower in fed than in still",
E3="breathing: in fed at most 11 % of the judged donuts", E4="onceslow: born in >= 6 of 8, none left at 1000 in 8 of 8; noneslow: none born in 8 of 8", E5="heat .05: fewer donuts born than at .01, in both whites; kept share of fed and still within .25 of each other at both strengths",
E6="fed: of the pieces at t=200 that did not merge, >= 90 % are of the same kind at 1000", E7="2D fed: no ring with a hole at the end in 3 of 3"),
independent_unit="one seed", stopping="all runs to T; runs broken off by the computer go on from the saved state (tested: identical)", cases=c), open('PLAN.json', 'w'), indent=1, ensure_ascii=False); print(len(c))
