"""Scorer for batch 1 addendum A (designs/b1a_k8_addendum.md; frozen with it). Reads runs/j2live/<arm>_b1a<iii>/ with
b1_score.load (same readout definitions as batch 1). Readouts go through readout_guard.require (no registered
undefined state: any missing end_s stops the scorer). Bootstrap B = 10000, seed 12345. Writes runs/b1a_score.json.
  python b1a_score.py [--root runs/j2live]"""
import argparse
import json
import math
import os

import numpy as np

import b1_score as S
from readout_guard import require

NEW = [f"_b1a{i:03d}" for i in range(100)]
OLD = S.TAGS


class Data(S.Data):
    def __init__(self, root, tags):
        super().__init__(root)
        self.tags = tags

    def cell(self, arm):
        if arm not in self.cache:
            self.cache[arm] = {t: S.load(self.root, arm, t) for t in self.tags}
        return self.cache[arm]


def summary(d, rng):
    out = {}
    for a in ("sd8v", "sd8s"):
        x = np.array(list(d.vals(a, "end_s").values()))
        out[a] = dict(mean=float(x.mean()), ci=S.boot(x, rng), n=int(len(x)), sd=float(x.std(ddof=1)),
                      frac_near_v=float(np.mean((x >= 0.15) & (x <= 0.35))), extinct=d.extinct(a))
    out["v_minus_s"] = S.paired(d, "sd8v", "sd8s", "end_s", rng)
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b1a_score.json"))
    a = ap.parse_args()
    dn = Data(a.root, NEW)
    if not dn.complete("sd8v", "sd8s"):
        print("pending"); return
    require(dn, ["sd8v", "sd8s"], "end_s")
    new = summary(dn, np.random.default_rng(12345))
    v = new["sd8v"]
    a1 = ("RESOLVED POSITIVE" if v["mean"] > 0.1 and v["ci"][0] > 0.05 else
          "RESOLVED NEGATIVE" if v["ci"][1] < 0.1 else "UNRESOLVED")
    a2 = new["v_minus_s"]["mean"] > 0 and new["v_minus_s"]["ci"][0] > 0
    dp = Data(a.root, OLD + NEW)
    pooled = summary(dp, np.random.default_rng(12345))
    res = dict(A1=a1, A2_hit=a2, new=new, pooled_secondary=pooled,
               note="SD-1 stays a frozen MISS (b1_batch1.md); this is the pre-registered addendum")
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print("A-1", a1, "| A-2", "HIT" if a2 else "miss", "| sd8v %.3f %s n %d" % (v["mean"], v["ci"], v["n"]))


if __name__ == "__main__":
    main()
