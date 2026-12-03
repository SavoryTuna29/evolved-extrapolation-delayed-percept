"""Version 2 post-scoring numbers for §5d (EXPLORATORY; added after red-team review v2-1). Reads the shipped logs only.
  m01_minus_fv_ill   paired over _b16s seeds: illness at SD 0.01 minus s fixed at v (residual load)
  founders           s and s_sd in the first log row per arm (founders are not in config.json; checked here)
  traj_m10 / traj_main  mean within-population SD of s by 10-generation bin (batch 16 SD 0.1; main study sd4v)
  late_slope_m10     per-seed OLS slope of s_sd over the late half, per 10 generations; count of negative seeds
  last_row_s_sd_m10  mean s_sd in the last row; traj_m01 as traj_m10 for SD 0.01; r_ssd_ill_within: per-arm correlation
                     across seeds of late spread and late illness; late_slope_ill_m10: per-seed slope of illness (late half)
  xbatch             UNPAIRED differences, batch 16 m10 minus the main study's sd4v (and fv minus fv), bootstrap CI
Bootstrap B 10000, seed 12345.  python analysis/b16_extra.py [--root runs/j2live] [--out runs/b16_extra.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np


def rows(root, run):
    return list(csv.DictReader(open(os.path.join(root, run, "log.csv"))))


def f(r, k):
    try:
        return float(r[k])
    except (TypeError, ValueError, KeyError):
        return math.nan


def late(rs, k):
    t_end = f(rs[-1], "t")
    return float(np.nanmean([f(r, k) for r in rs if f(r, "t") >= t_end / 2]))


def ci(x, rng):
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def ci2(x, y, rng):
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1) - y[rng.integers(0, len(y), (10000, len(y)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def bins(rs, k):
    g = np.array([f(r, "gen") for r in rs]); v = np.array([f(r, k) for r in rs])
    return [float(np.nanmean(v[(g >= b) & (g < b + 10)])) if ((g >= b) & (g < b + 10)).any() else math.nan for b in range(0, 110, 10)]


def main():
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b16_extra.json"))
    a = ap.parse_args()
    rng = np.random.default_rng(12345)
    T16 = [f"_b16s{i}" for i in range(10)]
    T1 = [f"_b1s{i}" for i in range(10)]
    R = {arm: {t: rows(a.root, arm + t) for t in T16} for arm in ("sd4v_s25m10", "sd4v_s25m03", "sd4v_s25m01", "sd4v_fv", "sd4v_f0")}
    M = {arm: {t: rows(a.root, arm + t) for t in T1} for arm in ("sd4v", "sd4v_fv")}
    out = {}
    x = np.array([late(R["sd4v_s25m01"][t], "ill") - late(R["sd4v_fv"][t], "ill") for t in T16])
    out["m01_minus_fv_ill"] = dict(mean=float(x.mean()), ci=ci(x, rng), n=len(x), pos=int((x > 0).sum()))
    out["founders"] = {arm: dict(s=sorted({round(f(R[arm][t][0], "s"), 6) for t in T16}),
                                 s_sd=sorted({round(f(R[arm][t][0], "s_sd"), 6) for t in T16})) for arm in R}
    out["traj_m10"] = list(np.nanmean([bins(R["sd4v_s25m10"][t], "s_sd") for t in T16], 0))
    out["traj_main"] = list(np.nanmean([bins(M["sd4v"][t], "s_sd") for t in T1], 0))
    sl = []
    for t in T16:
        rs = R["sd4v_s25m10"][t]; t_end = f(rs[-1], "t")
        lr = [r for r in rs if f(r, "t") >= t_end / 2]
        g = np.array([f(r, "gen") for r in lr]); v = np.array([f(r, "s_sd") for r in lr])
        sl.append(float(np.polyfit(g, v, 1)[0] * 10))
    sl = np.array(sl)
    out["late_slope_m10"] = dict(mean=float(sl.mean()), ci=ci(sl, rng), neg=int((sl < 0).sum()), n=len(sl))
    out["last_row_s_sd_m10"] = float(np.mean([f(R["sd4v_s25m10"][t][-1], "s_sd") for t in T16]))
    out["traj_m01"] = list(np.nanmean([bins(R["sd4v_s25m01"][t], "s_sd") for t in T16], 0))
    out["r_ssd_ill_within"] = {arm: float(np.corrcoef([late(R[arm][t], "s_sd") for t in T16], [late(R[arm][t], "ill") for t in T16])[0, 1])
                               for arm in ("sd4v_s25m10", "sd4v_s25m03", "sd4v_s25m01")}
    sl = []
    for t in T16:
        rs = R["sd4v_s25m10"][t]; t_end = f(rs[-1], "t")
        lr = [r for r in rs if f(r, "t") >= t_end / 2]
        sl.append(float(np.polyfit([f(r, "gen") for r in lr], [f(r, "ill") for r in lr], 1)[0] * 10))
    sl = np.array(sl)
    out["late_slope_ill_m10"] = dict(mean=float(sl.mean()), ci=ci(sl, rng), neg=int((sl < 0).sum()), n=len(sl))
    for k, (a16, a1) in {"s_sd": ("sd4v_s25m10", "sd4v"), "ill": ("sd4v_s25m10", "sd4v"), "s": ("sd4v_s25m10", "sd4v"),
                         "ill_fv": ("sd4v_fv", "sd4v_fv")}.items():
        kk = "ill" if k == "ill_fv" else k
        rd = (lambda rs: f(rs[-1], "s")) if k == "s" else (lambda rs, kk=kk: late(rs, kk))
        x16 = np.array([rd(R[a16][t]) for t in T16]); x1 = np.array([rd(M[a1][t]) for t in T1])
        out[f"xbatch_{k}"] = dict(mean=float(x16.mean() - x1.mean()), ci=ci2(x16, x1, rng), b16=float(x16.mean()), main=float(x1.mean()))
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("traj")}, indent=None)[:900])


if __name__ == "__main__":
    main()
