"""on.py : the one case of PLAN_on.json, with the fourier steps on 4 threads"""
import json, subprocess, sys, tempfile
from pathlib import Path
import scipy.fft as sf
import rings
def main(P):
    (rings.H / P["dir"]).mkdir(exist_ok=True); so = str(Path(tempfile.mkdtemp()) / "tracer.so"); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", str(rings.T / "tracer.c"), "-o", so, "-lm"], check=True)
    with sf.set_workers(4):
        for k, c in P["cases"].items(): rings.say(rings.one((k, c, P["dir"], so)))
if __name__ == "__main__": main(json.loads((rings.H / sys.argv[1]).read_text()))
