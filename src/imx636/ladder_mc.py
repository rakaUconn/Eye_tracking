"""Stop (iris) ladder and Monte-Carlo build/prescription tolerance for one design."""
import sys, json, copy, numpy as np
from imxsys import *
import imxsys
from p4metric import p4_metrics, working_na
from search_p4 import merit, focus
d = json.load(open(sys.argv[1])); parts = [tuple(p) for p in d["parts"]]; gaps = [tuple(g) if isinstance(g, list) else g for g in d["gaps"]]
out = dict(ladder=[], mc=[])
FW = np.array([0.4, 0.2, 0.2, 0.2])
for s in (24.5, 20, 16, 12, 9):
    s = min(s, d["stop_d"]) if s == 24.5 else s
    img = focus(parts, gaps, 0, d["wd"], d["img"], s)
    v, det = merit(parts, gaps, 0, d["wd"], img, s, full=True)
    o = build(parts, gaps, wd=d["wd"], stop_after=0, stop_d=s, img_gap=img)
    rms, tr, c = fast_spots(o, [(0, 0), (0.5, 0), (0, 0.6), (1, 1)])
    row = dict(stop=s, img=img, merit=v, fno=1 / (2 * working_na(o)), T=tr.tolist(), rms=rms.tolist(),
               rel={dz: [f["rel"] for f in det[dz]["fields"]] for dz in det},
               halo={dz: [f["halo_um"] for f in det[dz]["fields"]] for dz in det})
    out["ladder"].append(row); print(json.dumps(dict(stop=s, merit=round(v, 3), fno=round(row["fno"], 2), rms=np.round(rms, 1).tolist(), T=np.round(tr, 2).tolist())), flush=True)
# Monte Carlo: air gaps +-0.2 mm, element decentre +-0.1 mm (via radius perturbation proxy not available) ->
# radii +-1 % (prescription uncertainty), thickness +-0.1 mm, refocus with the camera
rng = np.random.default_rng(1)
LIB0 = copy.deepcopy(imxsys.LIB)
for k in range(int(sys.argv[2]) if len(sys.argv) > 2 else 20):
    for n, _ in parts:
        L = imxsys.LIB[n]; L0 = LIB0[n]
        L["R"] = [r * (1 + rng.normal(0, 0.01 / 2)) for r in L0["R"]]
        L["t"] = [t + rng.normal(0, 0.05) for t in L0["t"]]
    g2 = [(a + rng.normal(0, 0.1), b + rng.normal(0, 0.1)) if isinstance(gp, tuple) else gp + rng.normal(0, 0.1) for gp in gaps for a, b in [gp if isinstance(gp, tuple) else (0, 0)]]
    wd = d["wd"] + rng.normal(0, 0.5)
    img = focus(parts, g2, 0, wd, d["img"], d["stop_d"])
    v = merit(parts, g2, 0, wd, img, d["stop_d"])
    o = build(parts, g2, wd=wd, stop_after=0, stop_d=d["stop_d"], img_gap=img)
    m = float(np.squeeze(o.paraxial.magnification()))
    out["mc"].append(dict(merit=v, m=m, dimg=img - d["img"])); print("mc", k, round(v, 3), round(m, 4), round(img - d["img"], 2), flush=True)
for n, _ in parts: imxsys.LIB[n] = LIB0[n]
json.dump(out, open(sys.argv[3], "w"), indent=1, default=float)
