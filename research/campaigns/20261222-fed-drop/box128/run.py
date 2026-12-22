"""Same solver, measurement and rules as ../run.py and ../analyze.py; only the box (128^3), the time and the seeds differ.
python run.py --out DIR   then   python run.py --out DIR --read"""
import argparse, json, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as base  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--out", required=True); p.add_argument("--read", action="store_true")
    a = p.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cases = json.loads((HERE / "PLAN.json").read_text())["cases"]
    if a.read:
        ns = {"__file__": str(HERE.parent / "analyze.py")}
        exec((HERE.parent / "analyze.py").read_text().split("\nR = {")[0], ns)  # the registered row(), nothing else
        R = {n: json.loads((out / (n + ".json")).read_text()) for n in cases}
        rows = {k or "0.3": [ns["row"](r, k) for r in R.values()] for k in ("", "05")}
        (HERE / "results.json").write_text(json.dumps(rows, indent=1))
        for k, v in rows.items():
            print("threshold", k)
            for r in v:
                print(r)
    else:
        exe = str(Path(tempfile.mkdtemp()) / "solver")
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fno-finite-math-only", "-fopenmp", str(HERE.parent / "solver.c"), "-o", exe, "-lm"], check=True)
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(base.one, [(n, c, exe, a.out) for n, c in cases.items() if not (out / (n + ".json")).exists()]):
                print(*r, flush=True)
