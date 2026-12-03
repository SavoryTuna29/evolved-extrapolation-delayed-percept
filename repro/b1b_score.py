"""Batch 1 addendum B scorer (designs/b1b_fixed_s_controls.md; frozen with it). Fixed-s controls for paper 5.
Reads <root>/<arm>_b1s<i>/ for the four new arms (j2b5.py runs) and six main-study arms (j2live.py runs, batch 1),
with the frozen batch 1 loader (b1_score.load): ill = illness onsets per agent-step, mean over log rows with
t >= t_end / 2. Every readout goes through readout_guard.require. Registered undefined state: an extinct run (as
batch 1), excluded and counted. Anything else missing stops the scorer. A contrast with fewer than 8 of 10 paired
seeds is UNRESOLVED. Paired bootstrap over the 10 tags, B = 10000, seed 12345.
  python b1b_score.py [--root runs/j2live] [--out runs/b1b_score.json]"""
import argparse
import json
import math
import os

import numpy as np

from b1_score import TAGS, load
from readout_guard import require

NEW = ["sd4s_f0", "sd2s_f0", "sd2v_f0", "sd2v_fv"]
OLD = ["sd0s", "sd4s", "sd2s", "sd2v", "sd4v_f0", "sd4v_fv"]
B = 10000
MIN_N = 8


class Data:
    def __init__(self, root):
        self.c = {a: {t: load(root, a, t) for t in TAGS} for a in NEW + OLD}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v and not v.get("extinct") and k in v and not math.isnan(v[k])}


def boot(x, rng):
    x = np.asarray(x, float)
    if len(x) < 2:
        return [math.nan, math.nan]
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def paired(d, a1, a2, rng):
    v1, v2 = d.vals(a1, "ill"), d.vals(a2, "ill")
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    return dict(mean=float(x.mean()) if len(x) else math.nan, ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b1b_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(all(v is not None for v in d.cell(x).values()) for x in NEW + OLD):
        print("pending"); return
    require(d, NEW + OLD, "ill")
    rng = np.random.default_rng(12345)
    C = {"B-1": paired(d, "sd4s", "sd4s_f0", rng),
         "B-2": paired(d, "sd4s_f0", "sd0s", rng),
         "B-3": paired(d, "sd2s", "sd2s_f0", rng),
         "B-4": paired(d, "sd2v_fv", "sd2v_f0", rng),
         "B-5": paired(d, "sd4v_f0", "sd2v_fv", rng),
         "B-6": paired(d, "sd2v", "sd2v_fv", rng),
         "X-1": paired(d, "sd4s_f0", "sd4v_fv", rng)}
    up = lambda c: c["mean"] > 0 and c["ci"][0] > 0  # noqa: E731
    ok = {"B-1": up(C["B-1"]), "B-2": up(C["B-2"]), "B-3": up(C["B-3"]),
          "B-4": C["B-4"]["ci"][0] > -0.01 and C["B-4"]["ci"][1] < 0.01, "B-5": up(C["B-5"]), "B-6": up(C["B-6"])}
    verdicts = {h: ("UNRESOLVED" if C[h]["n"] < MIN_N else ("HIT" if ok[h] else "miss")) for h in ok}
    ill = {x: dict(mean=float(np.mean(list(d.vals(x, "ill").values()))), n=len(d.vals(x, "ill"))) for x in NEW + OLD}
    extinct = {x: sum(1 for v in d.cell(x).values() if v.get("extinct")) for x in NEW + OLD}
    json.dump(dict(verdicts=verdicts, contrasts=C, X1_exploratory=C["X-1"], ill=ill, extinct=extinct),
              open(a.out, "w"), indent=1, default=float)
    print(verdicts, "extinct:", extinct)


if __name__ == "__main__":
    main()
