"""Full analysis of one IMX636 stock design: layout, spots, MTF at 850 nm, depth, field coverage, P1/P4."""
import sys, json, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from imxsys import *
from p4metric import p4_metrics, working_na, rays_xy, image_map
from optiland.mtf import FFTMTF

def load_design(path):
    d = json.load(open(path)); d["parts"] = [tuple(p) for p in d["parts"]]
    d["gaps"] = [tuple(g) if isinstance(g, list) else g for g in d["gaps"]]; return d
def mk(d, dz=0.0, stop=None, img_dz=0.0, wl=WL):
    return build(d["parts"], d["gaps"], wd=d["wd"] + dz, stop_after=0, stop_d=stop or d["stop_d"],
                 img_gap=d["img"] + img_dz, wl=wl)

def analyze(d, tag, outdir):
    os.makedirs(outdir, exist_ok=True); R = dict(name=tag, design=d)
    o = mk(d)
    m = float(np.squeeze(o.paraxial.magnification())); na = working_na(o)
    na_obj = na * abs(m)
    R.update(m=m, na_img=na, working_fno=1 / (2 * na), na_obj=na_obj)
    # field coverage (real chief rays of sensor corners): object height for image at sensor edge
    hx, hy = o._hxy; R["field_mm"] = [2 * hx, 2 * hy]; R["eye_um_per_px"] = PIX / abs(m) * 1e3
    # spots + vignetting
    F = [(0, 0), (0.5, 0), (1, 0), (0, 0.5), (0, 1), (0.5, 0.5), (1, 1)]
    rms, tr, cen = fast_spots(o, F)
    ideal = np.array([[fx * hx * m, fy * hy * m] for fx, fy in F])
    dist = np.where(np.hypot(*ideal.T) > 0, (np.hypot(*cen.T) - np.hypot(*ideal.T)) / np.maximum(np.hypot(*ideal.T), 1e-9) * 100, 0)
    R["fields"] = [dict(f=f, rms_um=float(r), transmission=float(t), distortion_pct=float(dd)) for f, r, t, dd in zip(F, rms, tr, dist)]
    # MTF at 850 nm (FFT, diffraction included)
    mt = FFTMTF(o, fields=[field_H(o, *f) for f in F], wavelength=0.85, num_rays=128, max_freq=110)
    ft = [np.asarray(f) for f in mt.freq_tang]; fs = [np.asarray(f) for f in mt.freq_sag]
    def at(fq):
        return [[float(np.interp(fq, ft[k], np.asarray(x[0]))), float(np.interp(fq, fs[k], np.asarray(x[1])))] for k, x in enumerate(mt.mtf)]
    R["mtf_850"] = {str(fq): at(fq) for fq in (25, 50, 75, 102.9)}
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for k, f in enumerate(F):
        ax.plot(ft[k], np.asarray(mt.mtf[k][0]), color=f"C{k}", label=f"field {f} T")
        ax.plot(fs[k], np.asarray(mt.mtf[k][1]), "--", color=f"C{k}")
    ax.axvline(102.9, color="k", lw=0.8); ax.text(100, 0.92, "Nyquist", ha="right")
    ax.set_xlabel("lp/mm (sensor)"); ax.set_ylabel("MTF at 850 nm"); ax.set_ylim(0, 1); ax.set_xlim(0, 110)
    ax.legend(fontsize=7); ax.set_title(f"{tag}: MTF at 850 nm (solid T, dashed S)")
    fig.tight_layout(); fig.savefig(f"{outdir}/{tag}_mtf.png", dpi=130); plt.close(fig)
    # layout
    try:
        fig, ax = o.draw(fields=[(0, 0), (0, 1), (1, 1)] if False else "all", num_rays=5, figsize=(12, 3.5), show=False,
                         title=f"{tag} (eye at left, IMX636 at right)")
        fig.savefig(f"{outdir}/{tag}_layout.png", dpi=130); plt.close(fig)
    except Exception as e:
        R["layout_err"] = str(e)
    # depth: P4 metrics at -2..+2 mm and two source sizes
    R["p4"] = {}
    for s in (0.05, 0.10):
        R["p4"][str(s)] = {}
        for dz in (-2, -1, -0.5, 0, 0.5, 1, 2):
            r = p4_metrics(mk(d, dz), s_eye=s)
            R["p4"][str(s)][str(dz)] = dict(peak=[f["peak"] for f in r["fields"]], rel=[f["rel"] for f in r["fields"]],
                                            halo_um=[f["halo_um"] for f in r["fields"]])
    # depth spot rms (centre / corner)
    R["depth_rms"] = {}
    for dz in (-2, -1, 0, 1, 2):
        rr, tt, cc = fast_spots(mk(d, dz), [(0, 0), (1, 1)])
        mm = float(np.squeeze(mk(d, dz).paraxial.magnification()))
        R["depth_rms"][str(dz)] = dict(rms=rr.tolist(), m=mm)
    # P1 / P4 profile figure (centre field, s=0.10 mm), depth -1/0/+1
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.2))
    for ax, dz in zip(axs, (-1, 0, 1)):
        oo = mk(d, dz); x, y, w, nt = rays_xy(oo, 0, 0)
        E, nb = image_map(x, y, w, nt, 0.10 * abs(m), half=0.06)
        ax.imshow(E.T * (na / 0.125) ** 2, extent=[-60, 60, -60, 60], cmap="magma", vmin=0, vmax=(na / 0.125) ** 2)
        ax.set_title(f"P4 image, eye depth {dz:+d} mm"); ax.set_xlabel("um")
        for k in range(-60, 61, int(PIX * 1e3 * 2)): pass
    fig.suptitle(f"{tag}: P4 (0.10 mm in the eye) on the sensor, irradiance rel. to ideal f/4", fontsize=9)
    fig.tight_layout(); fig.savefig(f"{outdir}/{tag}_p4.png", dpi=130); plt.close(fig)
    json.dump(R, open(f"{outdir}/{tag}.json", "w"), indent=1, default=float)
    return R

if __name__ == "__main__":
    d = load_design(sys.argv[1]); R = analyze(d, sys.argv[2], sys.argv[3])
    print(json.dumps({k: R[k] for k in ("m", "working_fno", "na_obj", "field_mm", "eye_um_per_px")}, default=float))
    for f in R["fields"]: print(f)
    print(R["mtf_850"]); print(R["depth_rms"])
    for s, v in R["p4"].items():
        for dz, x in v.items(): print(s, dz, np.round(x["rel"], 2), np.round(x["halo_um"]))
