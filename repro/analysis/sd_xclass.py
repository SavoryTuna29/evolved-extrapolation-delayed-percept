"""Paper 5 section 5b: exploratory cross-class check (written after the AMD results were known; not a frozen scorer).
The six core arms (sd0v, sd4v, sd4s, sd4v_f0, sd4v_fv, sd8v), the same 10 tags, re-run on intel-1 with the exact
batch 1 args; outputs in runs/xclass_intel1/<arm>_b1s<i>/. Uses the frozen batch 1 loader and the frozen SD rules
for the predictions these arms cover (SD-2, SD-4, SD-6, SD-7, and SD-1's two cells), plus the recovery share and the
within-population spread. Also reports how close the intel-1 logs are to the AMD logs (same number of rows; maximum
relative difference of any logged value).
Writes runs/sd_xclass.json.  python analysis/sd_xclass.py"""
import csv
import json
import os
import sys

import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, H)
from b1_score import TAGS, load  # noqa: E402

ARMS = ["sd0v", "sd4v", "sd4s", "sd4v_f0", "sd4v_fv", "sd8v"]
B = 10000


def boot(x, rng):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def late_s_sd(d):
    R = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    t = np.array([float(r["t"]) for r in R])
    return float(np.nanmean([float(r["s_sd"]) for r, tt in zip(R, t) if tt >= t[-1] / 2]))


def main():
    root = os.path.join(H, "runs", "xclass_intel1")
    amd = os.path.join(H, "runs", "j2live")
    rng = np.random.default_rng(12345)
    D = {a: {t: load(root, a, t) for t in TAGS} for a in ARMS}
    out = {"extinct": {a: sum(1 for v in D[a].values() if v["extinct"]) for a in ARMS}}
    es = lambda a: np.array([D[a][t]["end_s"] for t in TAGS])  # noqa: E731
    il = lambda a: np.array([D[a][t]["ill"] for t in TAGS])  # noqa: E731
    out["end_s"] = {a: dict(mean=float(es(a).mean()), ci=boot(es(a), rng)) for a in ("sd0v", "sd4v", "sd4s", "sd8v")}
    out["ill"] = {a: dict(mean=float(il(a).mean()), ci=boot(il(a), rng)) for a in ARMS}
    sd6, sd7 = il("sd4v_f0") - il("sd4v_fv"), il("sd4v_f0") - il("sd0v")
    out["SD6"] = dict(mean=float(sd6.mean()), ci=boot(sd6, rng))
    out["SD7"] = dict(mean=float(sd7.mean()), ci=boot(sd7, rng))
    s4, s8 = out["end_s"]["sd4v"], out["end_s"]["sd8v"]
    out["verdicts"] = {
        "SD-1": bool(s4["mean"] > 0.1 and s4["ci"][0] > 0.05 and s8["mean"] > 0.1 and s8["ci"][0] > 0.05),
        "SD-2": bool(abs(s4["mean"] - 0.25) < 0.08),
        "SD-4": bool(abs(out["end_s"]["sd0v"]["mean"]) < 0.1),
        "SD-6": bool(out["SD6"]["mean"] > 0 and out["SD6"]["ci"][0] > 0),
        "SD-7": bool(out["SD7"]["mean"] > 0 and out["SD7"]["ci"][0] > 0)}
    f0, fv, ev = il("sd4v_f0"), il("sd4v_fv"), il("sd4v")
    out["recovery_sd4v"] = float((f0.mean() - ev.mean()) / (f0.mean() - fv.mean()))
    out["s_sd_late_sd4v"] = float(np.mean([late_s_sd(os.path.join(root, "sd4v" + t)) for t in TAGS]))
    same_len, rel, diffcols = 0, 0.0, set()
    for a in ARMS:
        for t in TAGS:
            x = list(csv.reader(open(os.path.join(root, a + t, "log.csv"))))
            y = list(csv.reader(open(os.path.join(amd, a + t, "log.csv"))))
            same_len += len(x) == len(y)
            for rx, ry in zip(x[1:], y[1:]):
                for col, u, v in zip(x[0], rx, ry):
                    if u != v:
                        diffcols.add(col)
                for u, v in zip(rx, ry):
                    try:
                        fu, fv_ = float(u), float(v)
                    except ValueError:
                        continue
                    if fu != fv_:
                        rel = max(rel, abs(fu - fv_) / max(abs(fv_), 1e-12))
    out["vs_amd"] = dict(runs=len(ARMS) * len(TAGS), same_row_count=same_len, max_rel_diff=rel,
                         columns_that_differ=sorted(diffcols))
    json.dump(out, open(os.path.join(H, "runs", "sd_xclass.json"), "w"), indent=1)
    print(json.dumps(out["verdicts"]), out["vs_amd"], out["recovery_sd4v"])


if __name__ == "__main__":
    main()
