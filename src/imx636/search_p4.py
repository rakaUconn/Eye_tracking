"""Stock two/three-element search for the IMX636 eye camera, merit = P4 peak-pixel irradiance averaged over
eye depth -1/0/+1 mm and four field points (centre weighted), at m = -M_T. See p4metric.py."""
import sys, os, json, itertools, numpy as np
from multiprocessing import Pool
from scipy.optimize import minimize_scalar
from imxsys import *
from p4metric import p4_metrics, working_na
from search_pair import abcd, nidx
M_T = float(os.environ.get("M_T", 0.30)); S_EYE = float(os.environ.get("S_EYE", 0.10))
HALO_MAX = float(os.environ.get("HALO_MAX", 220.0 * M_T))   # ~2 deg of gaze on the sensor
FW = np.array([0.4, 0.2, 0.2, 0.2])
def solve_layout_parts(parts, gaps_tot):
    M = abcd(*parts[0])
    for (p, g) in zip(parts[1:], gaps_tot):
        M = abcd(*p) @ np.array([[1, g], [0, 1]]) @ M
    A, B, C, D = M.ravel()
    s = (-1 / M_T - D) / C; sp = -(A * s + B) / (C * s + D)
    return s, sp - COVER_T / 1.51 - COVER_GAP

def merit(parts, gaps, stop_after, wd, img, d, full=False):
    vals = []; det = {}
    for dz in (-1.0, 0.0, 1.0):
        o = build(parts, gaps, wd=wd + dz, stop_after=stop_after, stop_d=d, img_gap=img)
        r = p4_metrics(o, s_eye=S_EYE)
        rel = np.array([f["rel"] for f in r["fields"]]); vals.append(np.dot(FW, rel))
        det[dz] = r
    v = float(np.mean(vals))
    halo = np.dot(FW, [f["halo_um"] for f in det[0.0]["fields"]])
    v *= min(1.0, (HALO_MAX / max(halo, 1e-3)) ** 2)
    return (v, det) if full else v

def focus(parts, gaps, stop_after, wd, img0, d):
    def f(x):
        o = build(parts, gaps, wd=wd, stop_after=stop_after, stop_d=d, img_gap=x)
        r, t, c = fast_spots(o, [(0, 0), (0.5, 0), (0, 0.6), (1, 1)])
        return np.dot(FW, r) + 0.3 * r.max() + 100 * np.sum(np.clip(0.9 - t, 0, None))
    g = np.linspace(img0 - 1.5, img0 + 1.5, 13); v = [f(x) for x in g]; x0 = g[int(np.argmin(v))]
    res = minimize_scalar(f, bounds=(x0 - 0.25, x0 + 0.25), method="bounded", options=dict(xatol=2e-3))
    return res.x

def run_cfg(job):
    parts, kind = job
    best = None
    d12s = np.linspace(3, 150, 10)
    for d12 in d12s:
        gtot = [d12] if len(parts) == 2 else [d12, 1.0]
        try: wd, img0 = solve_layout_parts(parts, gtot)
        except Exception: continue
        if not (60 <= wd <= 250 and 18.8 <= img0 <= 140): continue
        for frac in (0.0, 0.5, 1.0):
            a = max(0.5, frac * d12); b = max(0.5, d12 - a)
            gaps = [(a, b)] + ([1.0] if len(parts) == 3 else [])
            img = focus(parts, gaps, 0, wd, img0, 6.0)
            prev = -1
            for d in (6, 8, 10, 12, 14, 16, 18, 20, 22, 24):
                img_d = focus(parts, gaps, 0, wd, img, d) if d >= 12 else img
                v = merit(parts, gaps, 0, wd, img_d, d)
                if best is None or v > best["merit"]:
                    best = dict(parts=parts, gaps=gaps, wd=wd, img=img_d, stop_d=d, merit=v)
                if v < prev * 0.97: break
                prev = max(prev, v)
    return best

if __name__ == "__main__":
    L1s = json.loads(sys.argv[1]); L2s = json.loads(sys.argv[2]); out = sys.argv[3]
    jobs = []
    for n1, n2 in itertools.product(L1s, L2s):
        r = LIB[n2]["efl"] / LIB[n1]["efl"]
        if not (0.65 * M_T <= r <= 1.5 * M_T): continue
        for fl1, fl2 in itertools.product((True, False), (False,)):   # L2 curved side to the stop (other way was 2-3x worse)
            jobs.append(([(n1, fl1), (n2, fl2)], "pair"))
    res = []
    with Pool(4) as p:
        for r in p.imap_unordered(run_cfg, jobs):
            if r: print(json.dumps(r), flush=True); res.append(r)
    res.sort(key=lambda r: -r["merit"])
    json.dump(res, open(out, "w"), indent=1)
