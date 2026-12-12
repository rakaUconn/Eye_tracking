"""Three-element variant: L1 - stop - (L2a + L2b) rear pair, 1 mm between rear elements."""
import sys, json, itertools
from multiprocessing import Pool
from search_p4 import run_cfg
if __name__ == "__main__":
    L1s = json.loads(sys.argv[1]); pairs = json.loads(sys.argv[2]); out = sys.argv[3]
    jobs = []
    for n1, fl1 in L1s:
        for a, b in pairs:
            for fa, fb in itertools.product((False, True), (False, True)):
                jobs.append(([(n1, fl1), (a, fa), (b, fb)], "triple"))
    res = []
    with Pool(4) as p:
        for r in p.imap_unordered(run_cfg, jobs):
            if r: print(json.dumps(r), flush=True); res.append(r)
    res.sort(key=lambda r: -r["merit"])
    json.dump(res, open(out, "w"), indent=1)
