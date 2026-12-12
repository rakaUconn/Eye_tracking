"""Optiland model of a stock-lens eye camera for the IDS DS-UE-39B4XLS-E (IMX636)."""
import numpy as np, warnings
warnings.filterwarnings("ignore")
from optiland import optic
from lenslib import load, element
LIB = load()
PIX = 4.86e-3; SX, SY = 6.221, 3.499           # mm
WL = (0.83, 0.85, 0.87)                       # 850 nm LED band (~40 nm FWHM)
COVER_T, COVER_GAP = 0.5, 0.7                  # IMX636 cover glass (assumed) and gap to die
M_DESIGN = float(__import__('os').environ.get('M_T', 0.30))   # design magnification (env M_T)
CLEAR = 0.90                                   # clear aperture fraction of mechanical diameter

def build(parts, gaps, wd, stop_after, stop_d, img_gap=None, m_field=None, wl=WL, field_scale=1.0):
    """parts: list of (name, flip) eye -> sensor. gaps: one entry per air space between parts; the air space
    that holds the stop (after part index stop_after) is a tuple (a, b) = (part -> stop, stop -> next part).
    stop_d is the stop DIAMETER (optiland float_by_stop_size); lens clear apertures are 90 % of the
    mechanical diameter. wd = eye (P1/P4 mid-plane) -> first vertex; img_gap = last vertex -> cover glass."""
    m_field = M_DESIGN if m_field is None else m_field
    o = optic.Optic()
    o.surfaces.add(index=0, radius=np.inf, thickness=wd)
    idx = 1
    def add(**kw):
        nonlocal idx
        o.surfaces.add(index=idx, **kw); idx += 1
    if stop_after == -1:
        add(radius=np.inf, thickness=gaps[0][1] if isinstance(gaps[0], tuple) else 0.0, is_stop=True)
    for j, (name, flip) in enumerate(parts):
        L = LIB[name]; S = element(L, flip); ca = CLEAR * L["D"]          # optiland: numeric aperture = clear DIAMETER
        for i, (R, t, g) in enumerate(S):
            R = np.inf if abs(R) > 1e15 else R
            last = i == len(S) - 1
            if not last:
                add(radius=R, thickness=t, material=g, aperture=ca)
            else:
                if j == len(parts) - 1:
                    th = img_gap if img_gap is not None else 30.0
                    add(radius=R, thickness=th, aperture=ca)
                else:
                    gp = gaps[j]
                    if j == stop_after:
                        a, b = gp
                        add(radius=R, thickness=a, aperture=ca)
                        add(radius=np.inf, thickness=b, is_stop=True)
                    else:
                        add(radius=R, thickness=gp, aperture=ca)
    add(radius=np.inf, thickness=COVER_T, material="N-BK7")
    add(radius=np.inf, thickness=COVER_GAP)
    add(radius=np.inf)
    o.set_aperture("float_by_stop_size", stop_d)
    o.fields.set_type("object_height")
    hx, hy = SX / 2 / m_field * field_scale, SY / 2 / m_field * field_scale
    o.fields.add(y=0.0); o.fields.add(y=float(np.hypot(hx, hy)))
    for w in wl:
        o.wavelengths.add(value=w, is_primary=(w == 0.85))
    o._hxy = (hx, hy)
    return o

FIELDS = [(0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0.5), (0.7, 1), (1, 0.5)]
def field_H(o, fx, fy):
    hx, hy = o._hxy; r = np.hypot(hx, hy)
    return fx * hx / r, fy * hy / r

def spots(o, rings=6, fields=FIELDS, wl=WL):
    """Return per-field rms (um, polychromatic about the 850 nm-weighted centroid), transmission, centroids."""
    out = []
    for fx, fy in fields:
        Hx, Hy = field_H(o, fx, fy)
        X, Y, I = [], [], []
        for w in wl:
            r = o.trace(Hx, Hy, w, rings, "hexapolar")
            X.append(np.asarray(r.x)); Y.append(np.asarray(r.y)); I.append(np.asarray(r.i))
        X = np.concatenate(X); Y = np.concatenate(Y); I = np.concatenate(I)
        ok = (I > 0) & np.isfinite(X) & np.isfinite(Y)
        n_tot = len(I) 
        if ok.sum() < 5:
            out.append((1e3, 0.0, (np.nan, np.nan))); continue
        cx, cy = X[ok].mean(), Y[ok].mean()
        rms = np.sqrt(np.mean((X[ok] - cx) ** 2 + (Y[ok] - cy) ** 2)) * 1e3
        out.append((rms, ok.sum() / n_tot, (cx, cy)))
    return out

def system_len(o):
    return float(sum(float(s.thickness) for s in o.surfaces.surfaces[:-1]) if hasattr(o.surfaces, 'surfaces') else 0)

def _pupil_grid(n=7):
    g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g); m = X**2 + Y**2 <= 1.0
    return X[m], Y[m]
PX, PY = _pupil_grid(9)

def fast_spots(o, fields=FIELDS, wl=WL, px=None, py=None):
    """Vectorised: one trace_generic call per wavelength. Returns rms (um) per field, transmission per field,
    chief-centroid per field (850 nm)."""
    px = PX if px is None else px; py = PY if py is None else py
    nf, npup = len(fields), len(px)
    H = np.array([field_H(o, fx, fy) for fx, fy in fields])
    Hx = np.repeat(H[:, 0], npup); Hy = np.repeat(H[:, 1], npup)
    Px = np.tile(px, nf); Py = np.tile(py, nf)
    Xs, Ys, Is = [], [], []
    for w in wl:
        r = o.trace_generic(Hx, Hy, Px, Py, w)
        Xs.append(np.asarray(r.x).reshape(nf, npup)); Ys.append(np.asarray(r.y).reshape(nf, npup))
        Is.append(np.asarray(r.i).reshape(nf, npup))
    X = np.concatenate(Xs, 1); Y = np.concatenate(Ys, 1); I = np.concatenate(Is, 1)
    ok = (I > 0) & np.isfinite(X) & np.isfinite(Y)
    rms = np.full(nf, 1e3); tr = ok.mean(1); cen = np.full((nf, 2), np.nan)
    for k in range(nf):
        if ok[k].sum() >= 5:
            cx, cy = X[k, ok[k]].mean(), Y[k, ok[k]].mean(); cen[k] = cx, cy
            rms[k] = 1e3 * np.sqrt(np.mean((X[k, ok[k]] - cx)**2 + (Y[k, ok[k]] - cy)**2))
    return rms, tr, cen
