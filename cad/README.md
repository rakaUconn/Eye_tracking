# CAD: Würth WR-WTB 1.00 mm female terminal housing

Camera cable connector (IDS DS-UE-39B4XLS-E, cable AD00334 uses the 8-pin version).
Built in SolidCraft from the Würth dimension drawing. Pin count is a parameter `n`.

| File | Use |
|---|---|
| `WR-WTB_1mm_female_housing_8pin.step` / `_10pin.step` | Open in SolidWorks, Fusion, FreeCAD, Onshape |
| `*.stl` | Mesh for printing or quick viewing |
| `*.sc` | SolidCraft design (editable, parametric) |
| `wr_wtb_housing.py` | Rebuilds and exports any pin count: `pip install solidcraft && python wr_wtb_housing.py 8 10` |

Origin: centred on the row, mating face at Z = 0, pin 1 at -X, wire-entry windows on -Y.

## Dimensions

From the Würth datasheets (665008113322, 665010113322):

| | 8 pin | 10 pin |
|---|---|---|
| L (overall, ±0.20) | 11.00 | 13.00 |
| L1 (lower body, ±0.20) | 8.35 | 10.35 |
| Pl (pin 1 to end, ±0.15) | 7.00 | 9.00 |

Pitch 1.00, height 5.0, depth 2.8, top section 1.9, lower body depth 2.10 for all sizes.
So L = n + 3, L1 = n + 0.35, Pl = n - 1.

Estimated from the drawing (not dimensioned by Würth): ear height 1.0 and depth 2.4,
shoulder width L - 2, contact cavity 0.55 x 1.2, front window 0.7 x 2.7, top recess 0.3 deep.
The latch ramps, crimp-retention notches and the pin-1 triangle are not modelled.
Use it for envelope and clearance checks, not as tooling data.
