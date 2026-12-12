"""Continuous refinement of a search result: variables d12, stop fraction, stop diameter, focus; m held by
solving the eye distance paraxially. Merit = search_p4.merit (P4 peak, depth -1/0/+1, halo penalty)."""
import sys, json, numpy as np
from scipy.optimize import minimize
from search_p4 import merit, solve_layout_parts, focus
def unpack(x, parts, extra):
    d12, frac, d = x
    gt = [d12] + extra
    wd, img0 = solve_layout_parts(parts, gt)
    a = max(0.5, frac * d12); b = max(0.5, d12 - a)
    gaps = [(a, b)] + extra
    return wd, img0, gaps, d
def run(rec):
    parts = [tuple(p) for p in rec["parts"]]; extra = rec["gaps"][1:]
    a, b = rec["gaps"][0]; d12 = a + b
    x0 = [d12, a / d12, rec["stop_d"]]
    cache = {}
    def f(x):
        if x[1] < 0 or x[1] > 1 or x[2] < 3 or x[2] > 26 or x[0] < 1: return 10
        wd, img0, gaps, d = unpack(x, parts, extra)
        if not (60 <= wd <= 250 and img0 >= 18.8): return 10
        img = focus(parts, gaps, 0, wd, img0, d)
        v = merit(parts, gaps, 0, wd, img, d)
        cache[tuple(np.round(x, 4))] = (wd, img, gaps, d, v)
        return -v
    r = minimize(f, x0, method="Nelder-Mead", options=dict(maxiter=60, initial_simplex=[x0, [x0[0] + 8, x0[1], x0[2]], [x0[0], min(1, x0[1] + 0.2) if x0[1] < 0.8 else x0[1] - 0.2, x0[2]], [x0[0], x0[1], x0[2] - 3]]))
    wd, img0, gaps, d = unpack(r.x, parts, extra)
    img = focus(parts, gaps, 0, wd, img0, d)
    return dict(parts=parts, gaps=gaps, wd=wd, img=img, stop_d=d, merit=merit(parts, gaps, 0, wd, img, d))
if __name__ == "__main__":
    from multiprocessing import Pool
    recs = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]
    recs.sort(key=lambda r: -r["merit"]); recs = recs[:int(sys.argv[3])]
    with Pool(4) as p: out = p.map(run, recs)
    out.sort(key=lambda r: -r["merit"])
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    for o in out: print(round(o["merit"], 3), o["parts"], np.round(o["gaps"][0], 2).tolist(), round(o["wd"], 1), round(o["img"], 2), round(o["stop_d"], 2))
