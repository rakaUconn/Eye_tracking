"""Stock lens library for the IMX636 design (Thorlabs B-coated achromats + N-BK7 singlets)."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def load():
    lib = json.load(open(os.path.join(HERE, "stock_lenses_imx636.json")))
    return lib
def element(L, flip=False):
    """Return list of (R, t_after, material_after) for the glass surfaces; last t is 0 (caller sets air gap)."""
    R, t, g = list(L["R"]), list(L["t"]), list(L["g"])
    if flip:
        R = [-r for r in R[::-1]]; t = t[::-1]; g = g[::-1]
    S = []
    for i in range(len(R)):
        S.append((R[i], t[i] if i < len(t) else 0.0, g[i] if i < len(g) else "air"))
    return S
