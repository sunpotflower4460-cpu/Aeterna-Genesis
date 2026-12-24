"""after.py : NOT REGISTERED, after result2.json: beat of the medium, swing and time of loss, fast vs slow return, all firm rings"""
from read2 import D2, swing, np
for a, v in D2.items():
    R = [(s, x) for s, r in v.items() for x in r]; L = [(swing(np.array(x["log"])[:25, 0]), x["t"], x["fate"] == "kept", np.array(x["log"])[0, 1], np.array(x["log"])[:25, 0]) for s, x in R if len(x["log"]) >= 25]
    print(a, len(R), "swing t100-200 median %.3f" % np.median([l[0] for l in L]), "kept %.3f lost %.3f" % tuple(np.median([l[0] for l in L if l[2] == q] or [np.nan]) for q in (True, False)), "loss times", sorted(x["t"] for s, x in R if x["fate"] != "kept"), "soap change 100->200 %.3f" % np.median([l[4][-1] / l[4][0] for l in L]))
