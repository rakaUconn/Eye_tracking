"""P4 / P1 detectability metrics on the IMX636 from real-ray spots (Optiland traces).

Signal model (extended specular images, radiance conserved):
  sensor irradiance of an in-focus image of a source of radiance L  = pi * L * T * NA_img^2
  P1 radiance = R1 * L_led, P4 radiance = R1 * L_led / RATIO (RATIO ~ 100).
The P1/P4 images in the eye are disks of diameter S_EYE (set by the LED size and distance).
Blur (aberrations + defocus, 830-870 nm) is taken from the real-ray spot; the image is convolved with
the disk and with the 4.86 um pixel. Output: peak-pixel irradiance relative to an ideal f/1 system
(so 1/(4 F#^2) scale), and the P1 halo radius at which P1 falls below P4's peak / 3.
"""
import numpy as np
from imxsys import *
from scipy.signal import fftconvolve
GRID = 1.0e-3   # mm (1 um)
def disk(diam_mm):
    r = diam_mm / 2 / GRID; n = int(np.ceil(r)) + 1
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    k = (x**2 + y**2 <= r**2).astype(float)
    if k.sum() == 0: k[n, n] = 1
    return k / k.sum()
def box(w_mm):
    n = int(round(w_mm / GRID)); k = np.ones((n, n)); return k / k.sum()
PIXK = box(PIX)

def rays_xy(o, fx, fy, wl=WL, n=15):
    g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g); m = X**2 + Y**2 <= 1
    px, py = X[m], Y[m]
    Hx, Hy = field_H(o, fx, fy)
    xs, ys, ws = [], [], []
    for w in wl:
        r = o.trace_generic(np.full(px.size, Hx), np.full(px.size, Hy), px, py, w)
        x = np.asarray(r.x); y = np.asarray(r.y); i = np.asarray(r.i)
        ok = (i > 0) & np.isfinite(x)
        xs.append(x[ok]); ys.append(y[ok]); ws.append(i[ok])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(ws), px.size * len(wl)

def image_map(x, y, w, ntot, s_img, half=0.12):
    """irradiance map (relative: 1.0 = unblurred, unvignetted extended-image level)"""
    cx, cy = np.average(x, weights=w), np.average(y, weights=w)
    nb = int(2 * half / GRID)
    H, _, _ = np.histogram2d(x - cx, y - cy, bins=nb, range=[[-half, half], [-half, half]], weights=w)
    H /= ntot                                        # fraction of an unvignetted pupil
    K = disk(s_img)
    E = fftconvolve(H, K, mode="same")
    E = fftconvolve(E, PIXK, mode="same")
    # an ideal point image convolved with K and PIXK has peak = K-peak * ... normalise by ideal
    ideal = np.zeros_like(H); ideal[nb // 2, nb // 2] = 1.0
    Ei = fftconvolve(fftconvolve(ideal, K, mode="same"), PIXK, mode="same")
    return E / Ei.max(), nb

def working_na(o):
    y, u = o.paraxial.marginal_ray(); return abs(float(np.squeeze(u)[-1]))

def p4_metrics(o, s_eye=0.10, ratio=100.0, fields=((0, 0), (0.5, 0.0), (0, 0.6), (1, 1)), wl=WL):
    """Return dict per field: peak (fraction of ideal, includes vignetting), relative peak irradiance
    (peak * NA_img^2 / NA_ref^2 with NA_ref = 0.125 i.e. f/4) and halo radius in um."""
    m = abs(float(np.squeeze(o.paraxial.magnification())))
    na = working_na(o); fno = 1.0 / (2 * na)
    s_img = s_eye * m
    out = []
    for fx, fy in fields:
        x, y, w, nt = rays_xy(o, fx, fy, wl)
        if len(x) < 10: out.append(dict(peak=0, rel=0, halo_um=np.inf)); continue
        E, nb = image_map(x, y, w, nt, s_img)
        pk = E.max()
        # radial profile of the P1 image (same shape, ratio x brighter)
        yy, xx = np.mgrid[0:nb, 0:nb]; r = np.hypot(xx - nb // 2, yy - nb // 2) * GRID
        thr = pk / ratio / 3.0              # P1 halo must fall below P4_peak/3
        bins = np.arange(0, r.max(), 0.002)
        prof = np.array([E[(r >= b) & (r < b + 0.002)].max() if np.any((r >= b) & (r < b + 0.002)) else 0 for b in bins])
        above = np.where(prof > thr)[0]
        halo = (bins[above[-1]] + 0.002) * 1e3 if len(above) else 0.0
        out.append(dict(peak=float(pk), rel=float(pk * (na / 0.125) ** 2), halo_um=float(halo)))
    return dict(m=m, fno=fno, na_img=na, s_img_um=s_img * 1e3, fields=out)
