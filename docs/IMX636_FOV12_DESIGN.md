# IMX636 event camera, 11.9 × 6.7 mm eye field (m = −0.522): Design F

This is a follow-up to `IMX636_STOCK_DESIGN.md` (Design E2, 20.7 × 11.7 mm). It uses the same camera, the same
single-eye layout, the same stock-lens library and the same P1/P4 scoring (§4 of that document), but the eye field is
narrowed to **11.92 × 6.70 mm at m = −0.522**, which samples the eye at 9.31 µm per pixel. To rerun:
`M_T=0.522 python3 search_p4.py ...` in `src/imx636/`. Results are in `results/imx636/fov12/`.

## 1. Result

**Design F = AC254-100-B (reversed) + AC254-050-B, working f/2.0, eye → first lens 94 mm, eye → sensor 166 mm.**
It uses two Ø1-inch Thorlabs NIR achromats, 10 mm apart, in one SM1 tube on a C-mount adapter.

| Item | **F** (recommended) | F at iris Ø16 | F-short (highest score) |
|---|---|---|---|
| Lenses (eye → camera) | AC254-100-B rev. + AC254-050-B | same | AC254-100-B rev. + AC254-040-B |
| Magnification / eye field / sampling | 0.522 / 11.92 × 6.70 mm / 9.31 µm per px | same | same |
| Eye → first lens; eye → sensor | **94.2 mm**; 166 mm | same | 76.5 mm; 156 mm |
| Working f/# / object NA | **2.02** / 0.129 | 3.17 / 0.082 | 1.77 / 0.148 |
| Transmission centre / corner | 92 % / 86 % | 100 % / 100 % | 92 % / 82 % |
| RMS spot 830–870 nm: centre / central field / corner | 15.7 / 10.1–12.5 / 70 µm | 11.7 / 7.5–8.4 / 49 µm | 29 / 28–35 / 107 µm |
| MTF at 850 nm, 25 lp/mm (worst of T/S): centre / central field / corner | 0.17 / 0.35–0.49 / 0.02 | see `F_ladder_mc.json` | 0.18 / 0.04–0.14 / 0.08 |
| **P4 peak**, centre, eye depth 0 / +0.5 / −1 / +1 mm (× ideal f/4) | **3.6 / 3.6 / 0.5 / 1.5** | – | 2.6 / 3.7 / 0.5 / 2.7 |
| P4 score (4 fields, depth −1/0/+1 mm) | **1.65** | 1.04 | 1.81 |
| P1 halo radius, centre | 52 µm (0.10 mm in the eye, ≈0.9° of gaze) | – | 72 µm |
| Monte Carlo, 24 builds: worst / median / best score | 1.56 / 1.62 / 1.70 (≥ 96 % of nominal) | – | 1.67 / 1.75 / 1.81 |
| Focus sensitivity (sensor ±0.15 mm) | ≤ 7 % loss | – | ≤ 30 % loss |

**Why F rather than F-short.** F-short scores 10 % higher only because it is faster (f/1.77). Its image is about
2× blurrier (RMS 29 µm, MTF25 ≤ 0.18 everywhere), so it would throw away most of the finer sampling you asked for, and it
leaves only 76 mm in front of the eye for the LED. F gives a higher P4 peak at the nominal eye position (3.6 vs 2.6), has
an MTF at 25 lp/mm of 0.35–0.49 over the central field, gives 18 mm more working distance, and barely cares about focus.

![layout](../results/imx636/fov12/F_layout.png)

## 2. Prescription (Design F, mm; Optiland model `results/imx636/fov12/designF.json`)

| # | Item | Radius | Thickness after | Material | Clear Ø |
|---|---|---|---|---|---|
| OBJ | eye, P1/P4 mid-plane (≈3.9 mm behind the corneal apex) | ∞ | **94.20** | air | |
| 1 | AC254-100-B, **reversed** (R −259.41 face toward the eye) | +259.41 | 1.5 | N-SF6HT | 22.9 |
| 2 | | +53.70 | 4.0 | N-LAK22 | 22.9 |
| 3 | | −66.68 | 0.50 | air | 22.9 |
| STOP | iris; fully open (Ø ≥ 23, the lens rims set the aperture) | ∞ | 9.75 | air | |
| 4 | AC254-050-B, standard (R 33.55 face toward the eye) | +33.55 | 9.0 | N-LAK22 | 22.9 |
| 5 | | −27.05 | 2.0 | N-SF6HT | 22.9 |
| 6 | | −125.60 | **43.40** | air | 22.9 |
| 7 | IMX636 cover glass (assumed) | ∞ | 0.5 | N-BK7 | |
| 8 | gap to die (assumed) | ∞ | 0.7 | air | |
| IMA | IMX636 | | | | 6.22 × 3.50 |

L1 rear vertex → L2 front vertex: 10.25 mm. L2 rear vertex → sensor: 44.6 mm, so the last lens sits about 27 mm in front of
the C-mount flange. Focus here is the best-score focus, 0.05 mm closer than the best-RMS focus.

## 3. Iris ladder (same barrel, only the iris changes)

| Iris Ø | Working f/# | P4 score | RMS centre / half field / corner (µm) |
|---|---|---|---|
| open (≥ 23) | 2.07 | 1.61 | 15.6 / 9.9 / 68 |
| 20 | 2.54 | 1.31 | 15.0 / 9.7 / 61 |
| 16 | 3.17 | 0.95 (1.04 refocused) | 11.7 / 7.5 / 49 |
| 12 | 4.23 | 0.65 | 7.5 / 4.5 / 37 |
| 9 | 5.64 | 0.44 | 5.0 / 2.8 / 28 |

## 4. What the smaller field changes

* **P4 on the sensor:** a 0.10 mm P4 in the eye is now 52 µm, about 11 pixels across (E2: 6 px), which helps centroiding.
  The P1/P4 radiance and per-pixel signal still go as 1/f#², so the photon budget of `IMX636_STOCK_DESIGN.md` §4 holds:
  P4 is roughly 2 pA per pixel at 1 mW/cm² on the cornea.
* **P1/P4 separation:** with the LED about 20° off the camera axis, the minimum separation over −15°…+20° of gaze is
  0.73 mm in the eye, which is 381 µm (78 px) on the sensor, about 7× the P1 halo.
* **Depth window:** blur from depth grows as m², so the window is tighter than in E2. P4 peak stays ≥ 0.9× ideal f/4
  from about −0.5 to +1 mm of eye depth, and drops to 0.5× at −1 mm (eye closer than nominal). Keep the eye from coming
  closer than nominal; use a chin rest or bite bar.
* **Gaze range that keeps P4 in the frame:** P4 stays within 1.8 mm of the pupil centre (see `glint_pupil.txt`), and the
  pupil centre moves about 13.5 mm × sin(gaze) (rotation about a centre 13.5 mm behind the cornea). With the eye centred in
  the frame, P4 stays inside the 11.9 mm width for about ±18° of horizontal gaze. Inside the 6.7 mm height it stays only
  for about **±6.5° of vertical gaze**, and only with the head held to about ±1 mm. If you need more vertical range,
  rotate the camera 90°: you get ±18° vertical and ±6.5° horizontal instead. Or go back toward m ≈ 0.3 (Design E2).

## 5. Search
26 two-lens configurations: L1 ∈ AC254-100-B, AC254-150-B, AC508-150-B, AC254-200-B, AC508-250-B (both orientations);
L2 ∈ AC254-035 … 060-B, AC254-100-B, AC254-150-B, curved side to the stop, with f₂/f₁ between 0.34 and 0.78. The
P1-halo limit was scaled with magnification (115 µm, about 2° of gaze). Top four after refinement: 100 + 040 1.81,
100 + 035 1.68, **100 + 050 1.63 (F)**, 100 + 060 1.47 (106 mm working distance, if you need more room). Every
configuration preferred the largest aperture the 1-inch lenses allow. Longer-focal-length front lenses (150–250 mm) gave
more working distance (115–200 mm) but at most about 0.65× of F's P4 score, because the object NA drops.

## 6. Parts list (Design F)

| Qty | Part | Notes |
|---|---|---|
| 1 | Thorlabs **AC254-100-B** | mount reversed: the more strongly curved crown face (R 66.68) toward the camera |
| 1 | Thorlabs **AC254-050-B** | the more strongly curved crown face (R 33.55) toward the eye |
| 1 | SM1-threaded iris (optional), directly behind L1 | open for maximum P4; Ø12–16 for a sharper image |
| – | SM1 lens tubes / retaining rings | 10.25 mm vertex gap between the lenses |
| 1 | SM1 adjustable lens tube (e.g. SM1V10) | L2 → sensor ≈ 44.6 mm; focus on the live P4 event rate |
| 1 | Thorlabs **SM1A9** (internal SM1 → external C-mount) | camera in C-mount configuration |
| 1 | 850 nm bandpass, Ø25 mm (e.g. FBH850-40) | in front of L1 |
| 1 | 850 nm LED, ~2 mm emitting aperture, modulated | about 20° to one side of the camera axis, ~94 mm from the eye (a 0.10 mm P1/P4 at 94 mm needs a ≈2.4 mm source) |

The caveats are the same as in `IMX636_STOCK_DESIGN.md` §8: transcribed prescriptions (check against the vendor `.zmx`
files), assumed cover glass, simplified P4 model, no ghost/scatter/filter model, and a soft outer ~20 % of the field.
