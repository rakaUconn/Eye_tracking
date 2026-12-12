import sys, json, numpy as np
from search_p4 import merit
d = json.load(open(sys.argv[1])); parts = [tuple(p) for p in d["parts"]]; gaps = [tuple(g) if isinstance(g, list) else g for g in d["gaps"]]
stop = float(sys.argv[3]) if len(sys.argv) > 3 else d["stop_d"]
best = None
for dz in np.arange(-0.15, 0.151, 0.025):
    v = merit(parts, gaps, 0, d["wd"], d["img"] + dz, stop)
    print(round(dz, 3), round(v, 3), flush=True)
    if best is None or v > best[1]: best = (dz, v)
d2 = dict(d, img=d["img"] + best[0], stop_d=stop, merit=best[1]); json.dump(d2, open(sys.argv[2], "w"), indent=1)
print("best", best)
