"""ends.py DIR PATTERN.. : for every body that began as a ring: last time it is a ring, its end, largest mean X and A"""
import sys,json,numpy as np
from pathlib import Path
for p in sys.argv[2:]:
    for f in sorted(Path(sys.argv[1]).glob(p+"*.json")):
        r=json.loads(f.read_text())
        print(f.stem,"ok" if r["ok"] else "BROKEN",*["%d: ring till %d of %d %s, X max %.2f, A %.2f>%.2f, depth %.1f>%.1f;"%(i,300+(r["T"]-300 if "T" in r else (r["case"]["T"]-300 if "case" in r else 1900))*max(j for j,k in enumerate(b["kind"]) if k=="ring")/95 if 0 else max(j for j,k in enumerate(b["kind"]) if k=="ring"),len(b["kind"])-1,b["end"],max(b["X"]),b["A"][0],b["A"][-1],b["depth"][0],b["depth"][-1]) for i,b in enumerate(r["bodies"]) if b["kind"][0]=="ring"],sep="\n    ")
