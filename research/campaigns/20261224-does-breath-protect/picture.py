"""picture.py : reruns three registered whites of one box (checked against evidence), hole radius every 2 -> analysis/protect.png, hole.json (what happens inside a run is not registered)"""
import json, sys, glob
from concurrent.futures import ProcessPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import fate
from fate import H, run
sys.path.insert(0, str(H.parent / "20261224-breath-or-not"))
def one(a):
    k, T = a; from loop import hole
    r = json.loads((H / "evidence" / f"{k}.json").read_text()); P = r["params"]
    O = run.rhythm.grow(P, P["seed"], T, n=48, every=2, react=P.get("react", True), ti=P["ti"]); same = all(abs(float(np.maximum(O[50][0][m] / 100. - .5, 0).sum()) - x["M"][0]) < .06 for x in r["rings"] for m in [min((q[0] for q in fate.pieces(O[50][0]) if q[1] == 1), key=lambda m: abs(m.sum() - x["n0"]))]); out = []
    for x in r["rings"]:
        m = min((q[0] for q in fate.pieces(O[50][0]) if q[1] == 1), key=lambda m: abs(int(m.sum()) - x["n0"])); U = np.array([o[0] for o in O[50:]], float) / 100 - 1; I, E = hole(U, m, np.angle(np.exp(2j * np.pi * np.argwhere(m) / 48).mean(0)) * 48 / 2 / np.pi); v = (np.argwhere(m) - x["at"] + 24) % 48 - 24.; ax = np.linalg.svd(v - v.mean(0), full_matrices=False)[2]; from scipy.ndimage import map_coordinates
        g = np.linspace(-13, 13, 105); A, B = np.meshgrid(g, g, indexing="ij"); pts = (np.array(x["at"]) + A[..., None] * ax[0] + B[..., None] * ax[1]) % 48; shot = lambda t: map_coordinates(np.pad(O[t // 2][0] / 100. - 1, 2, mode="wrap"), pts.reshape(-1, 3).T + 2, order=1).reshape(105, 105); out.append(dict(hole=I, outer=E, fate=x["fate"], t=x["t"], shots={t: shot(t) for t in (100, 160, 200, 240, 280) if t <= T}))
    return k, same, out
if __name__ == "__main__":
    s = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: R = {k.split("-")[0]: (same, o) for k, same, o in ex.map(one, [(f"{a}-{s}", 284) for a in ("still", "steady", "beat")])}
    print({k: (v[0], [(x["fate"], x["t"], x["hole"][::10]) for x in v[1]]) for k, v in R.items()}); (H / "hole.json").write_text(json.dumps({k: [dict(hole=x["hole"], outer=x["outer"], fate=x["fate"], t=x["t"]) for x in v[1]] for k, v in R.items()})); pass
    plt.rcParams.update({"font.family": ["WenQuanYi Zen Hei"], "font.size": 11, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#b5b3ab", "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"}); COL = dict(still="#8a8880", steady="#1baf7a", beat="#eb6834"); NAME = dict(still="拍なし", steady="反応は続くが拍なし", beat="拍あり（呼吸する）")
    f = plt.figure(figsize=(13, 7.2), facecolor="#fcfcfb"); g = f.add_gridspec(3, 10, left=.05, right=.97, top=.8, bottom=.09, wspace=.5, hspace=.35); cm = matplotlib.colors.LinearSegmentedColormap.from_list("s", ["#f1efe9", "#52514e"])
    for i, (a, key) in enumerate(NAME.items()):
        x = R[a][1][0]
        for j, t in enumerate((100, 160, 200, 240)):
            q = f.add_subplot(g[i, j]); q.imshow(x["shots"][t].T > 0, cmap=matplotlib.colors.ListedColormap(["#f1efe9", COL[a]]), origin="lower", interpolation="nearest"); q.set_xticks([]); q.set_yticks([]); [s_.set_visible(False) for s_ in q.spines.values()]
            if i == 0: q.set_title(f"時間 {t}", fontsize=10)
            if j == 0: q.set_ylabel(key.replace("（", "\n（").replace("続くが", "続くが\n"), fontsize=10, color="#0b0b0b")
    b = f.add_subplot(g[:, 4:7])
    for a in NAME:
        for n_, x in enumerate(R[a][1]): y = np.array([np.nan if v is None else v for v in x["hole"]]); k_ = np.where(np.isnan(y))[0]; y[k_[0] if len(k_) else len(y):] = np.nan; b.plot(100 + 2 * np.arange(len(y)), y, color=COL[a], lw=2, label=NAME[a] if n_ == 0 else None)
    b.set_ylim(0, 4.6); b.set_xlabel("時間"); b.set_title("穴の半径（マス）。1つの箱の輪6個", loc="left", fontsize=11); b.legend(frameon=False, loc="lower left", fontsize=10)
    c = f.add_subplot(g[:, 7:]); C = json.loads((H / "PLAN.json").read_text())["cases"]; T = np.arange(100, 401, 4)
    for a in NAME: L = [x["t"] if x["fate"] != "kept" else 999 for k in C if k.startswith(a + "-") for x in json.loads((H / "evidence" / f"{k}.json").read_text())["rings"]]; c.step(T, [100 * np.mean(np.array(L) > t) for t in T], color=COL[a], lw=2, where="post"); c.text(398, 100 * np.mean(np.array(L) > 400) + 2, f"{sum(l > 400 for l in L)}/{len(L)}", ha="right", color="#0b0b0b")
    c.set_ylim(0, 108); c.set_xlabel("時間"); c.set_title("輪のまま残った割合（%）。12箱（登録した本番）", loc="left", fontsize=11)
    f.suptitle("穴がふさがりやすい白では、呼吸が輪を早く壊した", x=.05, y=.965, ha="left", fontsize=17); f.text(.05, .89, "違うのは最初の白に入れた化学だけ。破れたあとは触っていない。左の列：上から見た輪の切り口（同じ箱）。", fontsize=10.5, color="#52514e"); f.savefig(H / "analysis" / "protect.png", dpi=150)
