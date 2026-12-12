# IMX636 event-camera eye optics (Optiland)
Requires `pip install optiland` (0.6.3 used). Run from this folder.

* `stock_lenses_imx636.json` – stock lens prescriptions with a `trust` note per part; `lenslib.py`, `imxsys.py` – Optiland system builder and fast spot evaluation
* `p4metric.py` – P4 peak-pixel / P1 halo metric (see docs/IMX636_STOCK_DESIGN.md §4)
* `search_p4.py L1_list L2_list out.json` – two-lens search (env `M_T`, `S_EYE`, `HALO_MAX`); `search_p4_3.py` – three-lens variant; `refine_p4.py log out.json N` – refine the top N
* `analyze_design.py ../../results/imx636/designE2.json E2 outdir` – layout, MTF at 850 nm, spots, depth, P4 images
* `ladder_mc.py design.json N out.json` – iris ladder and Monte Carlo; `refocus_merit.py` – focus scan on the P4 score
* `glint_pupil.py` – P1/P4 separation and P4 position vs gaze for several LED angles (uses `../eye.py`)
