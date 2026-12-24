"""why.py : NOT REGISTERED, after result.json. Does the F3 link (more swing, more food A per soap) hold in other windows, for more rings, for food per cell, and is it explained by the shape?"""
from read import *
def rows(q, a, b, food):
    out = []
    for s, R in D[q].items():
        for x in R:
            L = np.array(x["log"])
            if len(L) >= b: L = L[a:b]; out.append((swing(L[:, 0]), L[:, 3].sum() / L[:, {"soap": 0, "cell": 1}[food]].sum(), L[:, 1].mean(), x["t"], s, L[:, 4].sum() / L[:, 0].sum(), L[:, 0].sum() / L[:, 1].sum(), x["fate"] == "kept"))
    return np.array(out)
for q in ("firm-0.1", "frag-20.0", "frag-0.1", "frag-0.03"):
    for a, b in ((0, 15), (0, 25), (0, 35), (25, 50), (50, 75), (25, 75)):
        z = rows(q, a, b, "soap")
        if len(z) < 6: continue
        c = rows(q, a, b, "cell"); P = lambda x, y: "%.2f (p %.3f)" % tuple(partial(x, y, z[:, 2], z[:, 4], 4000)[k] for k in ("rho", "p"))
        print(q, f"t {100+4*a}-{100+4*b}", len(z), "rings", len(set(z[:, 4])), "boxes | swing~A/soap", P(z[:, 0], z[:, 1]), "| swing~A/cell", P(z[:, 0], c[:, 1]), "| swing~B/soap", P(z[:, 0], z[:, 5]), "| swing~soap/cell (density)", P(z[:, 0], z[:, 6]), "| food spread %.1f %%" % (100 * z[:, 1].std() / z[:, 1].mean()), "| swing~time of loss", P(z[:, 0], z[:, 3]))
z = rows("firm-0.1", 25, 75, "soap"); print(z[:, [4, 0, 1, 2, 6]].round(4))
