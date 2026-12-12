import sys, numpy as np
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from eye import glints, rot_x, rot_y
COR = 13.5
def pupil_lab(tx, ty):
    R = rot_x(np.radians(tx)) @ rot_y(np.radians(ty))
    return R @ (np.array([0, 0, 3.05]) - np.array([0, 0, COR]))
print("beta  gaze: P1-P4 sep (mm) | P4 offset from pupil centre (mm)")
for beta in (10.0, 15.0, 20.0):
    for th in (-20, -15, -10, 0, 10, 15, 20):
        o = glints(0.0, th, beta_deg=beta, Lcam=150.0, stop_r=3.0)
        p1 = o[1][0]; p4 = o[4][0]; pc = pupil_lab(0, th)
        print(f"{beta:4.0f} {th:+4d}: sep {p4[0]-p1[0]:+.2f}  P4-pupil {p4[0]-pc[0]:+.2f}  P1-pupil {p1[0]-pc[0]:+.2f}")
