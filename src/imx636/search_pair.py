"""Two-element stock search with free stop position (no telecentric constraint).
For each (L1, L2, orientations, d12, stop fraction) the eye distance and sensor distance are solved
paraxially for m = -M_T, focus is fine-tuned on real rays, and the stop is opened until the worst
polychromatic RMS spot (830/850/870 nm, 5 fields) exceeds RMS_MAX or vignetting exceeds 10 %."""
import sys, json, itertools, numpy as np
from multiprocessing import Pool
from scipy.optimize import minimize_scalar
from optiland.materials import Material
from imxsys import *
M_T = float(__import__("os").environ.get("M_T", 0.30)); RMS_MAX = 10.0
FF = [(0, 0), (1, 0), (0, 1), (1, 1), (0.6, 0.6)]
_n = {}
def nidx(g):
    if g == "air": return 1.0
    if g not in _n: _n[g] = float(np.squeeze(Material(g).n(0.85)))
    return _n[g]
def abcd(name, flip):
    M = np.eye(2); n = 1.0
    for R, t, g in element(LIB[name], flip):
        n2 = nidx(g); P = 0 if abs(R) > 1e15 else (n2 - n) / R
        M = np.array([[1, 0], [-P, 1]]) @ M
        if g != "air" and t: M = np.array([[1, t / n2], [0, 1]]) @ M
        n = n2
    return M
def solve_layout(cfg, d12):
    M = abcd(cfg[2], cfg[3]) @ np.array([[1, d12], [0, 1]]) @ abcd(cfg[0], cfg[1])
    A, B, C, D = M.ravel()
    s = (-1 / M_T - D) / C
    sp = -(A * s + B) / (C * s + D)
    img = sp - COVER_T / 1.51 - COVER_GAP
    return s, img

def run_cfg(args):
    cfg, = args
    f1, f2 = LIB[cfg[0]]["efl"], LIB[cfg[2]]["efl"]
    best = None
    for d12 in np.linspace(5, 160, 14):
        try:
            wd, img0 = solve_layout(cfg, d12)
        except Exception:
            continue
        if not (60 <= wd <= 250 and 18.8 <= img0 <= 120): continue
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            a = max(0.5, frac * d12); b = max(0.5, d12 - a)
            def mk(img, d): return build([(cfg[0], cfg[1]), (cfg[2], cfg[3])], [(a, b)], wd=wd, stop_after=0, stop_d=d, img_gap=img)
            def score(d, img):
                r, t, c = fast_spots(mk(img, d), FF); return r, t
            def focus(d, img):
                res = minimize_scalar(lambda x: (lambda r: r[0].max() + 0.5 * r[0].mean())(score(d, x)),
                                      bounds=(img - 1.5, img + 1.5), method="bounded", options=dict(xatol=5e-3, maxiter=25))
                return res.x
            lo, hi, img = 0.0, 22.0, img0
            # bisection on stop diameter
            info = None
            for it in range(6):
                d = 0.5 * (lo + hi) if it else 6.0
                im = focus(d, img); r, t = score(d, im)
                ok = r.max() <= RMS_MAX and t.min() >= 0.9
                if ok: lo = d; img = im; info = (d, im, r.tolist(), t.tolist())
                else: hi = d
                if it == 0 and not ok: break
            if info is None: continue
            d, im, r, t = info
            o = mk(im, d)
            fno = float(np.squeeze(o.paraxial.FNO()))
            rec = dict(cfg=cfg, d12=d12, a=a, b=b, wd=wd, img=im, stop_d=d, rms=r, tr=t,
                       m=float(np.squeeze(o.paraxial.magnification())), fno_w=fno)
            # working image-side NA from real marginal ray would be better; use stop/epd geometry later
            if best is None or d / abs(fno or 1) > 0 and (rec["stop_d"], ) and score_rec(rec) > score_rec(best):
                best = rec
    return best
def score_rec(r):
    # light ~ 1/(working F#)^2 (image-side irradiance for an extended source)
    return 1.0 / max(abs(r["fno_w"]), 1e-3) ** 2

if __name__ == "__main__":
    L1s = json.loads(sys.argv[1]); L2s = json.loads(sys.argv[2]); out = sys.argv[3]
    jobs = []
    for n1, n2 in itertools.product(L1s, L2s):
        if n1 == n2 and False: continue
        for fl1, fl2 in itertools.product((False, True), (False, True)):
            jobs.append(((n1, fl1, n2, fl2),))
    res = []
    with Pool(4) as p:
        for r in p.imap_unordered(run_cfg, jobs):
            if r: print(json.dumps(r), flush=True); res.append(r)
    res.sort(key=score_rec, reverse=True)
    json.dump(res, open(out, "w"), indent=1)
