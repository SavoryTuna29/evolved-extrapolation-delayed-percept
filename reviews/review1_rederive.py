"""Independent re-derivation of paper 5 headline numbers from the shipped CSVs (red-team review).
Reads repo/repro/runs/j2live/<arm><tag>/{log.csv,config.json} only; writes nothing into ./repo.
Does NOT import the authors' scorers (stdlib csv + numpy only). Readout definitions are taken from the prereg text
(prereg/b1_batch1.md section 1): end_s = s in the last log row; ill / pop = mean over log rows with t >= t_end / 2.
Bootstrap: own implementation (percentile, B 10000, numpy seed 2026), so CIs differ from the authors' only by
Monte-Carlo noise (3rd decimal); means and verdicts must match exactly.
    python rederive.py [path/to/repo]      (prints JSON)
"""
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "repo", "repro", "runs", "j2live")
V, B = 0.25, 10000
rng = np.random.default_rng(2026)
MAIN = [f"_b1s{i}" for i in range(10)]
NEW = [f"_b1a{i:03d}" for i in range(100)]
ARMS = [f"sd{k}{d}" for k in (0, 2, 4, 8) for d in "vs"] + ["sd4v_f0", "sd4v_fv"]


def run(arm, tag):
    d = os.path.join(ROOT, arm + tag)
    cf = json.load(open(os.path.join(d, "config.json")))
    R = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    col = lambda k: np.array([float(r[k]) if r[k] != "" else np.nan for r in R])  # noqa: E731
    t, s = col("t"), col("s")
    late = t >= t[-1] / 2
    assert cf["arm"] == arm and "minutes" in cf
    return dict(end_s=float(s[-1]), ill=float(np.nanmean(col("ill")[late])), pop=float(col("n")[late].mean()),
                s_sd=float(col("s_sd")[late].mean()), t_end=float(t[-1]), gen_end=float(col("gen")[-1]),
                extinct=bool((col("n")[late] == 0).any()), steps_cap=cf["steps"],
                s_q25=float(s[int(0.25 * len(s)) - 1]), host=cf.get("host"))


def ci(x):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def mc(x):
    x = np.asarray(x, float)
    return dict(mean=round(float(x.mean()), 4), ci=ci(x), n=int(len(x)))


def main():
    out = {}
    R = {a: {t: run(a, t) for t in MAIN} for a in ARMS}
    g = lambda a, k: np.array([R[a][t][k] for t in MAIN])  # noqa: E731  (paired by tag order)
    allr = [r for a in ARMS for r in R[a].values()]
    out["n_runs_main"] = len(allr)
    out["extinct_main"] = sum(r["extinct"] for r in allr)
    out["steps_cap"] = sorted({r["steps_cap"] for r in allr})
    out["t_end_range"] = [min(r["t_end"] for r in allr), max(r["t_end"] for r in allr)]
    out["t_end_mean_by_arm"] = {a: round(float(g(a, "t_end").mean())) for a in ARMS}
    out["gen_end_range"] = [round(min(r["gen_end"] for r in allr), 2), round(max(r["gen_end"] for r in allr), 2)]
    out["hosts_recorded"] = sorted({str(r["host"]) for r in allr})
    s = {a: mc(g(a, "end_s")) for a in ARMS}
    out["end_s"] = s
    out["end_s_seed_sd"] = {a: round(float(g(a, "end_s").std(ddof=1)), 4) for a in ARMS}
    out["end_s_range"] = {a: [round(float(g(a, "end_s").min()), 4), round(float(g(a, "end_s").max()), 4)] for a in ARMS}
    out["ill"] = {a: round(float(g(a, "ill").mean()), 4) for a in ARMS}
    out["pop"] = {a: round(float(g(a, "pop").mean()), 1) for a in ARMS}
    out["s_sd_late"] = {a: round(float(g(a, "s_sd").mean()), 4) for a in ARMS}
    out["s_at_25pct_sd4v"] = round(float(g("sd4v", "s_q25").mean()), 4)
    # SD verdicts, rules as written in prereg/b1_batch1.md section 1
    e_ma = [float(np.abs(g(f"sd{k}v", "end_s") - V).mean()) for k in (2, 4, 8)]   # mean |end_s - v| (registered)
    e_am = [abs(s[f"sd{k}v"]["mean"] - V) for k in (2, 4, 8)]                       # |mean end_s - v|
    d6 = g("sd4v_f0", "ill") - g("sd4v_fv", "ill")
    d7 = g("sd4v_f0", "ill") - g("sd0v", "ill")
    c6, c7 = mc(d6), mc(d7)
    out["SD"] = {
        "SD-1": all(s[a]["mean"] > 0.1 and s[a]["ci"][0] > 0.05 for a in ("sd4v", "sd8v")),
        "SD-2": abs(s["sd4v"]["mean"] - V) < 0.08,
        "SD-3": all(abs(s[a]["mean"]) < 0.05 for a in ("sd4s", "sd8s")),
        "SD-4": abs(s["sd0v"]["mean"]) < 0.1,
        "SD-5": e_ma[0] > e_ma[1] > e_ma[2],
        "SD-6": c6["mean"] > 0 and c6["ci"][0] > 0,
        "SD-7": c7["mean"] > 0 and c7["ci"][0] > 0}
    out["SD5_mean_abs_err_k2_4_8"] = [round(x, 4) for x in e_ma]
    out["SD5_abs_err_of_mean_k2_4_8"] = [round(x, 4) for x in e_am]
    out["SD6"], out["SD7"] = c6, c7
    out["fv_minus_sd0v"] = mc(g("sd4v_fv", "ill") - g("sd0v", "ill"))   # = SD7 - SD6 exactly
    out["sd2v_minus_sd4v"] = mc(g("sd2v", "ill") - g("sd4v", "ill"))
    out["sd2v_minus_f0"] = mc(g("sd2v", "ill") - g("sd4v_f0", "ill"))
    out["sd8v_minus_f0"] = mc(g("sd8v", "ill") - g("sd4v_f0", "ill"))
    out["sd4s_minus_sd0s"] = mc(g("sd4s", "ill") - g("sd0s", "ill"))
    out["sd2s_minus_sd0s"] = mc(g("sd2s", "ill") - g("sd0s", "ill"))
    out["sd4s_minus_fv"] = mc(g("sd4s", "ill") - g("sd4v_fv", "ill"))
    out["sd0v_minus_sd0s"] = mc(g("sd0v", "ill") - g("sd0s", "ill"))
    # recovery share (post-hoc in the authors' package)
    f0, fv, ev = g("sd4v_f0", "ill"), g("sd4v_fv", "ill"), g("sd4v", "ill")
    idx = rng.integers(0, 10, (B, 10))
    rb = (f0[idx].mean(1) - ev[idx].mean(1)) / (f0[idx].mean(1) - fv[idx].mean(1))
    per = (f0 - ev) / (f0 - fv)
    out["recovery"] = dict(ratio_of_means=round(float((f0.mean() - ev.mean()) / (f0.mean() - fv.mean())), 4),
                           ci=[round(float(np.percentile(rb, q)), 4) for q in (2.5, 97.5)],
                           per_seed=np.round(per, 4).tolist(), mean_per_seed=round(float(per.mean()), 4),
                           median_per_seed=round(float(np.median(per)), 4))
    sdv, errv = g("sd4v", "s_sd"), np.abs(g("sd4v", "end_s") - V)
    out["sd4v_per_seed"] = dict(s_sd=np.round(sdv, 3).tolist(), end_s=np.round(g("sd4v", "end_s"), 3).tolist(),
                                corr_recovery_vs_s_sd=round(float(np.corrcoef(per, sdv)[0, 1]), 3),
                                corr_recovery_vs_abs_err=round(float(np.corrcoef(per, errv)[0, 1]), 3))
    # addendum (new tags only = confirmatory; pooled = secondary)
    A = {a: {t: run(a, t) for t in NEW} for a in ("sd8v", "sd8s")}
    ga = lambda a, k: np.array([A[a][t][k] for t in NEW])  # noqa: E731
    add = {}
    for a in ("sd8v", "sd8s"):
        x = ga(a, "end_s")
        add[a] = dict(**mc(x), sd=round(float(x.std(ddof=1)), 4),
                      frac_in_0p15_0p35=float(np.mean((x >= 0.15) & (x <= 0.35))),
                      extinct=sum(r["extinct"] for r in A[a].values()), ill=round(float(ga(a, "ill").mean()), 4),
                      pop=round(float(ga(a, "pop").mean()), 1), s_sd_late=round(float(ga(a, "s_sd").mean()), 4))
    vm = mc(ga("sd8v", "end_s") - ga("sd8s", "end_s"))
    add["v_minus_s_end_s"] = vm
    add["v_minus_s_ill"] = mc(ga("sd8v", "ill") - ga("sd8s", "ill"))
    add["A-1"] = ("RESOLVED POSITIVE" if add["sd8v"]["mean"] > 0.1 and add["sd8v"]["ci"][0] > 0.05 else
                  "RESOLVED NEGATIVE" if add["sd8v"]["ci"][1] < 0.1 else "UNRESOLVED")
    add["A-2"] = bool(vm["mean"] > 0 and vm["ci"][0] > 0)
    pv = np.concatenate([g("sd8v", "end_s"), ga("sd8v", "end_s")])
    add["pooled_sd8v"] = dict(**mc(pv), sd=round(float(pv.std(ddof=1)), 4))
    add["t_end_range"] = [min(r["t_end"] for a in A for r in A[a].values()),
                          max(r["t_end"] for a in A for r in A[a].values())]
    out["addendum"] = add
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
