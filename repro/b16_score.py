"""Batch 16 scorer (designs/b16_spread_mutation.md; frozen with it). Reads <root>/<arm>_b16s<i>/log.csv (j2b8.py runs),
arms sd4v_s25m10 / m03 / m01 (s evolvable from founders 0.25, mutation SD on s 0.1 / 0.03 / 0.01), sd4v_fv (s fixed
0.25) and sd4v_f0 (s fixed 0). Per run (rows with t >= t_end / 2 = "late", as paper 5's b1_score.py):
  end_s = s in the last row; s_sd_late = mean within-population SD of s over late rows; ill = mean illness onsets per
  agent-step over late rows. Extinct runs (no agents in a late row) are dropped and counted.
Paired bootstrap over seed tags, B 10000, seed 12345. HIT = registered direction with the 95% CI excluding 0; P-4 is an
interval test on the mean. readout_guard.require on every readout; anything missing stops the scorer.
  python b16_score.py [--root runs/j2live] [--out runs/b16_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

TAGS = [f"_b16s{i}" for i in range(10)]
B = 10000
ARMS = ["sd4v_s25m10", "sd4v_s25m03", "sd4v_s25m01", "sd4v_fv", "sd4v_f0"]
EVO = ARMS[:3]


def load(root, arm, tag):
    d = os.path.join(root, arm + tag)
    try:
        cf = json.load(open(os.path.join(d, "config.json")))
    except Exception:
        return None
    if "minutes" not in cf:
        return None
    rows = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    f = lambda r, k: float(r[k]) if r.get(k, "") not in ("", None) else math.nan  # noqa: E731
    t_end = int(f(rows[-1], "t"))
    late = [r for r in rows if f(r, "t") >= t_end / 2]
    if not late or any(f(r, "n") == 0 for r in late):
        return dict(extinct=True)
    m = lambda k: float(np.nanmean([f(r, k) for r in late]))  # noqa: E731
    return dict(extinct=False, end_s=f(rows[-1], "s"), s_sd_late=m("s_sd"), ill=m("ill"))


class Data:
    def __init__(self, root):
        self.c = {a: {t: load(root, a, t) for t in TAGS} for a in ARMS}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v and not v.get("extinct")}


def paired(d, a1, a2, k, rng):
    v1, v2 = d.vals(a1, k), d.vals(a2, k)
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x),
                pos=int((x > 0).sum()))


def mci(d, a, k, rng):
    x = np.array(list(d.vals(a, k).values()))
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b16_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(v is not None for arm in ARMS for v in d.cell(arm).values()):
        print("pending"); return
    require(d, ARMS, "ill")
    require(d, EVO, "s_sd_late")
    require(d, EVO, "end_s")
    rng = np.random.default_rng(12345)
    C = {"P-1": paired(d, "sd4v_s25m10", "sd4v_s25m01", "s_sd_late", rng),
         "P-2": paired(d, "sd4v_s25m10", "sd4v_s25m01", "ill", rng),
         "P-3": paired(d, "sd4v_s25m03", "sd4v_s25m01", "s_sd_late", rng),
         "P-4": mci(d, "sd4v_s25m01", "end_s", rng)}
    up = lambda c: c["mean"] > 0 and c["ci"][0] > 0  # noqa: E731
    V = {"P-1": up(C["P-1"]), "P-2": up(C["P-2"]), "P-3": up(C["P-3"]), "P-4": abs(C["P-4"]["mean"] - 0.25) < 0.08}
    cells = {k: {arm: mci(d, arm, k, rng) for arm in (EVO if k != "ill" else ARMS)} for k in ("end_s", "s_sd_late", "ill")}
    # exploratory: share of the f0 -> fv illness gap closed by each evolvable arm (means over seeds)
    ill = {arm: cells["ill"][arm]["mean"] for arm in ARMS}
    share = {arm: (ill["sd4v_f0"] - ill[arm]) / (ill["sd4v_f0"] - ill["sd4v_fv"]) for arm in EVO}
    ext = {arm: sum(1 for v in d.cell(arm).values() if v.get("extinct")) for arm in ARMS}
    out = dict(verdicts={k: ("HIT" if v else "miss") for k, v in V.items()}, contrasts=C, cells=cells,
               gap_share_exploratory=share, extinct=ext)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], {k: round(v, 3) for k, v in share.items()}, ext)


if __name__ == "__main__":
    main()
