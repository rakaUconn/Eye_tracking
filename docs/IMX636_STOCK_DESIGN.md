# Stock-lens eye camera for the IDS DS-UE-39B4XLS-E event camera (IMX636): Design E2

Goal: one eye per camera, off-the-shelf lenses only, C-mount, 850 nm, and the best chance of capturing **both P1 and P4**
(P4 ≈ 1/100 of P1). Designed and simulated in **Optiland 0.6.3** (`src/imx636/`). The earlier Lux19HS binocular designs
(Design 3, 4A, ...) are not changed; this is a separate design for a different sensor.

Sensor: IMX636, 1280 × 720, 4.86 µm pixels (Nyquist 102.9 lp/mm), 6.221 × 3.499 mm, clear cover glass (no IR cut).

## 1. Result

**Design E2 = AC254-100-B (reversed) + iris + AC254-040-B, m = 0.30, working f/2.1.**
Two Ø1-inch Thorlabs NIR achromats in one SM1 tube on a C-mount adapter. Eye → first lens 135 mm, eye → sensor 233 mm.

| Item | E2, iris Ø20 (max light) | E2, iris Ø16 (sharper) | E1 alternative, iris Ø24.5 |
|---|---|---|---|
| Lenses (eye → camera) | AC254-100-B rev. + AC254-040-B | same | AC254-150-B rev. + AC254-050-B |
| Magnification / eye field | 0.300 / **20.7 × 11.7 mm** | same | same |
| Eye sampling | 16.2 µm per pixel | same | same |
| Working f/# (image side) / object NA | **2.08** / 0.072 | 2.58 / 0.058 | 1.98 / 0.076 |
| Transmission (vignetting) centre / corner | 100 % / 94 % | 100 % / 100 % | 92 % / 69 % |
| RMS spot 830–870 nm: centre / half field / corner | 13.3 / 11.5–15.8 / 62 µm | 9.7 / 7.2–10.9 / 54 µm | 12.3 / 9.2–13.0 / 56 µm |
| MTF at 850 nm, 25 lp/mm (worst of T/S): centre / half field / corner | 0.24 / 0.36–0.53 / 0.04 | 0.48 / 0.51–0.67 / 0.05 | 0.37 / 0.50–0.61 / 0.03 |
| MTF at 850 nm, 50 lp/mm, central fields | 0.05–0.13 | 0.08–0.47 | 0.03–0.26 |
| **P4 peak signal**, centre field, eye depth 0 / +0.5 / −1 mm (×ideal f/4) | **2.3 / 3.5 / 0.7** | 2.3 / 2.4 / 0.6 | 2.7 / 3.5 / 0.7 |
| P4 score (mean over 4 fields and depth −1/0/+1 mm) | **1.94** | 1.54 | 1.95 |
| P1 halo radius (P1 brighter than P4/3), centre | 36 µm (0.12 mm in the eye, ≈1.1° of gaze) | 32 µm | 34 µm |
| Monte Carlo, 24 builds (worst / median / best P4 score) | 1.83 / 1.90 / 1.97 | – | 1.79 / 1.93 / 1.98 |
| Eye → first lens; eye → sensor | 135 mm; 233 mm | same | 162 mm; 273 mm |

"×ideal f/4" is the P4 peak-pixel irradiance relative to a perfect, unvignetted f/4 lens imaging the same P4
(definition in §4). E2 and E1 tie on P4 score; E2 is recommended because it is 40 mm shorter, vignettes less, and keeps more
P4 signal when the iris is closed (iris ladder, §3).

![layout](../results/imx636/E2_layout.png)

## 2. Prescription (Design E2, z along the axis, mm; Optiland model `results/imx636/designE2.json`)

| # | Item | Radius | Thickness after | Material | Clear Ø |
|---|---|---|---|---|---|
| OBJ | eye, P1/P4 mid-plane (≈3.9 mm behind the corneal apex) | ∞ | **135.09** | air | |
| 1 | AC254-100-B, **reversed** (R −259.41 face toward the eye) | +259.41 | 1.5 | N-SF6HT | 22.9 |
| 2 | | +53.70 | 4.0 | N-LAK22 | 22.9 |
| 3 | | −66.68 | 0.61 | air | 22.9 |
| STOP | iris Ø19.9 (max-light setting) | ∞ | 51.35 | air | |
| 4 | AC254-040-B, standard (R 26.12 face toward the eye) | +26.12 | 10.0 | N-BAF10 | 22.9 |
| 5 | | −21.28 | 2.0 | N-SF6HT | 22.9 |
| 6 | | −137.09 | **27.16** | air | 22.9 |
| 7 | IMX636 cover glass (assumed) | ∞ | 0.5 | N-BK7 | |
| 8 | gap to die (assumed) | ∞ | 0.7 | air | |
| IMA | IMX636 | | | | 6.22 × 3.50 |

L1 rear vertex → L2 front vertex 51.96 mm; L2 rear vertex → sensor 28.36 mm, so the last lens sits about 10.8 mm in front of
the C-mount flange (flange focal distance 17.526 mm). For the Ø16 setting, refocus by +0.05 mm (sensor 0.05 mm farther).

## 3. Iris ladder: light vs depth and sharpness (one barrel, change only the iris)

| Iris Ø | Working f/# | P4 score | RMS centre / half field / corner (µm) |
|---|---|---|---|
| 19.9 (max) | 2.08 | 1.94 | 13.3 / 13.2 / 62 |
| 16 | 2.58 | 1.48 (1.54 refocused) | 12.1 / 7.2 / 51 |
| 12 | 3.44 | 0.96 | 8.9 / 4.6 / 43 |
| 9 | 4.59 | 0.60 | 6.4 / 3.3 / 35 |

P4 score falls steadily as the iris closes (a little slower than 1/f#², because defocus blur shrinks too). In the ±1 mm
depth window the extra light always beats the extra blur, because the P4 image is already ~6 pixels wide. Close the iris only if you need a sharper pupil edge, or if the eye moves in depth
by more than ±1 mm.

## 4. How P1/P4 detectability was scored

* **Signal model.** P1 and P4 are specular images of the LED, so they keep the LED radiance times the reflectance. On the
  sensor, an in-focus image of radiance L gives irradiance π·L·T·NA² (NA on the image side). So the per-pixel P4 signal grows
  as 1/f#², and P4/P1 = 1/100 on every pixel. The P1/P4 images in the eye are disks of diameter S_EYE: 0.10 mm (a ~3.5 mm
  LED aperture at 135 mm) and 0.05 mm were both run. At m = 0.3, a 0.10 mm P4 is 30 µm (≈6 px) on the sensor.
* **Blur.** Real-ray spots from Optiland (830/850/870 nm, 15 × 15 pupil grid) are convolved with the disk and with the
  4.86 µm pixel. "Peak" is the brightest pixel, with vignetting included, relative to a perfect f/4 lens.
* **Score.** Peak averaged over eye depth −1/0/+1 mm and four field points (centre 40 %, half-width, 60 % height, corner
  20 % each), multiplied by a penalty if the P1 halo radius exceeds 66 µm (about 2° of gaze).
* **P1 halo.** The radius at which the P1 image (100× brighter) falls below one third of the P4 peak, which is the closest P4
  can sit to P1 and still be found. For E2 it is 32–60 µm in the central field, about 1–1.8° of gaze.

### Eye geometry: keep P4 away from P1 (`src/imx636/glint_pupil.py`, Navarro eye from `src/eye.py`)
P1–P4 separation changes by 0.11 mm per degree of gaze and is zero at a gaze set by the LED angle β from the camera axis.

| β | Gaze where P1 and P4 coincide | Min. P1–P4 separation over −15°…+20° | P4 offset from pupil centre |
|---|---|---|---|
| 10° | −9° (inside range) | 0 | ≤ 1.2 mm |
| 15° | −14° | 0.13 mm | ≤ 1.5 mm |
| **20°** | **−21° (outside range)** | **0.73 mm = 220 µm on sensor** | **≤ 1.8 mm** |

With the LED about 20° to one side of the camera axis (horizontal), P1 and P4 never overlap within −15° to +20° of gaze, and
the minimum separation is 6× the P1 halo. P4 stays within 1.8 mm of the pupil centre, so it is visible with pupils of 4 mm
and up (pupil-edge clipping of P4 is not modelled). Gaze toward the LED side beyond about −18° brings P1 and P4 together;
put the LED on the side you need least.

### Absolute signal (rough budget, for the event pixel)
Corneal irradiance 1 mW/cm² (10 % of the IEC 62471 IR-A eye limit for >1000 s), P1 = 2.5 % Fresnel, P4 = P1/100,
S_EYE = 0.10 mm, f/2.08, T = 0.9, assumed QE ≈ 20 % at 850 nm. Result: P4 is ≈ 0.5–0.7 W/m² on the sensor, ≈ 10–15 pW per pixel,
≈ 10⁷ e⁻/s (≈ 2 pA). That is roughly 100–400 lux-equivalent at the sensor, far above the IMX636 low-light cutoff. A
Lambertian iris (20 %) gives ≈ 7× less per pixel than P4, and the dark pupil much less, so P4's log contrast against its
surroundings is ≈ 2 (event threshold ~0.2). Within ±1 mm of focus, P4 detection is limited by blur and depth, not by
photons. An event camera reports only changes, so P4 produces events only while the eye moves. For steady fixations,
modulate the LED (e.g. a square wave at 1–5 kHz) so that P1 and P4 fire ON/OFF events continuously.

Comparison with Design 4A (Lux19HS, f/7.2, 10 µm pixels): E2 puts 12× more P4 irradiance on the sensor and about 2.8× more
P4 power per pixel, and P4 covers a similar number of pixels (6 vs 5.5).

## 5. Search (what was tried)
`src/imx636/search_p4.py`, `refine_p4.py`, `search_p4_3.py`; raw results in `results/imx636/search_*.jsonl`.

* Lens library (`src/imx636/stock_lenses_imx636.json`): 59 stock parts. These are Thorlabs B-coated (650–1050 nm)
  achromats, cross-checked against an independent public transcription of the Thorlabs prescriptions; the model EFL is within
  1.1 % of the catalogue value at 855 nm for every 1-inch part used, and AC254-100-B also reproduces the catalogue BFL
  (97.1 mm). The repo's N-BK7 singlets and the Design 3/4A AC508-150-B are also included. Parts whose source prescription
  is just a copy of the C-coated version are flagged `trust: LOW` and were not used (all 2-inch B achromats except
  AC508-150-B and f ≥ 250 mm).
* Layout: eye – L1 – stop – L2 – IMX636, with the eye and sensor distances solved paraxially for m = 0.30. Each configuration
  is scanned over 10 lens spacings × 3 stop positions × up to 10 iris sizes, with real-ray refocus at each step, then the
  best four are refined with Nelder–Mead.
* 40 two-lens configurations (L1 ∈ AC254-100/150/200-B, AC508-150-B, AC508-250-B, both orientations; L2 ∈
  AC254-030…060-B, curved side toward the stop; the other L2 orientation was 2–3× worse in a first pass).
  Top four after refinement: AC508-150-B + AC254-050-B 1.96, **AC254-100-B + AC254-040-B 1.94**,
  AC254-150-B + AC254-050-B 1.94, AC254-100-B + AC254-035-B 1.88.
* 8 three-lens versions (L1 + an AC254-100-B pair at the back): best 1.38, so a third lens did not help.
* m = 0.30 was chosen so that the 16:9 sensor covers the eye opening: 20.7 mm horizontally covers the pupil over ±20° of
  gaze, and 11.7 mm vertically covers it over about ±12° with a 6 mm pupil. For a larger vertical range, rerun with
  `M_T=0.25` (field 24.9 × 14.0 mm, 19.4 µm per pixel).

## 6. Tolerances and focus
24-build Monte Carlo (`ladder_mc.py`): radii ±0.5 % (1σ, covers prescription uncertainty), centre thicknesses ±0.05 mm,
air gaps ±0.1 mm, eye distance ±0.5 mm, refocus by the camera. Every build keeps ≥ 94 % of the nominal P4 score
(E1 ≥ 92 %), and magnification stays within 0.297–0.303. The refocus needed was −0.32…+0.21 mm.

Focus is the sensitive adjustment: moving the sensor ±0.05 mm costs 5–30 % of the score, and P4 is brightest when the eye is
0.5–1 mm farther away than the plane in best RMS focus. **Use a fine-focus tube and set focus on the live P4 event rate**
(LED modulated, eye fixating). Do not rely on a sharp image of the iris.

## 7. Parts list (Design E2)

| Qty | Part | Notes |
|---|---|---|
| 1 | Thorlabs **AC254-100-B** | Ø1", f = 100 mm, NIR achromat; mount reversed (more strongly curved crown face toward the camera) |
| 1 | Thorlabs **AC254-040-B** | Ø1", f = 40 mm, NIR achromat; strongly curved crown face toward the eye |
| 1 | SM1-threaded iris, ≥ 20 mm max opening, directly behind L1 | or fixed Ø20 / Ø16 / Ø12 stop plates in SM1 retaining rings |
| 1 | SM1 adjustable lens tube (e.g. SM1V10) | fine focus of the L2 → sensor distance (≈ 28.4 mm) |
| – | SM1 lens tubes and retaining rings | L1 → L2 vertex spacing 51.96 mm |
| 1 | Thorlabs **SM1A9** (internal SM1 → external C-mount) | onto the camera's C-mount (use the C-mount configuration, not CS) |
| 1 | 850 nm bandpass filter, Ø25 mm (e.g. Thorlabs FBH850-40) | in front of L1; blocks room light; not in the optical model (thin plate in the slow, ~f/7 cone in front of L1) |
| 1 | 850 nm LED with a ~3–4 mm emitting aperture | about 20° to one side of the camera axis, ≈135 mm from the eye, modulated |

Check every part number and the current Thorlabs prescriptions before ordering. The vendor `.zmx` files could not be fetched
from this environment.

## 8. Caveats
* Prescriptions are transcribed, not vendor files; the crown/flint split is from the transcription. Check E2 against the
  Thorlabs `.zmx` files in OpticStudio or Optiland (`optiland.fileio` reads Zemax files) before ordering.
* IMX636 cover glass thickness and gap are assumed (0.5 + 0.7 mm); a different stack only shifts focus.
* P4 is modelled as a disk of the same size as P1 with exactly 1/100 of its radiance. Real P4 size, shape and the ratio
  change with the lens shape, accommodation and age, so the comparison between designs is more reliable than the absolute
  numbers.
* Not modelled: ghosts from the B coatings (R < 0.5 % per face in band), scatter, the filter plate, pupil-edge clipping of P4,
  event-pixel noise and latency, IR safety in detail.
* The corners of the field (outer ~20 %) are soft at full aperture (RMS 50–60 µm). They still image the eye for coarse
  pupil and head tracking, but use the central ~70 % of the field for P4.
