"""Paper 5 post-scoring numbers (written after scoring; NOT part of any frozen scorer). Reads runs/j2live/sd*_b1s*.
Writes runs/sd_paper_extra.json and, with --figs DIR, fig_s_traj.png and fig_ill.png.
  - s trajectory: population mean s at 10/25/50/75/100% of each run, mean over seeds (and per-seed final values);
  - s_sd: within-population SD of s, mean over the late half (t >= t_end/2), per arm (selection compresses it);
  - recovery: (ill f0 - ill sd4v) / (ill f0 - ill fv), the share of the fixed-s gap the evolved arm closes, per seed
    tag (paired) and as a ratio of means, with a bootstrap CI (B 10000, seed 12345);
  - per-arm late-half ill and population, mean and 95% bootstrap CI.
  python sd_paper_extra.py [--root runs/j2live] [--figs DIR]"""
import argparse
import csv
import json
import math
import os

import numpy as np

ARMS = ["sd0v", "sd0s", "sd2v", "sd2s", "sd4v", "sd4s", "sd8v", "sd8s", "sd4v_f0", "sd4v_fv"]
TAGS = [f"_b1s{i}" for i in range(10)]
B = 10000
FR = (0.1, 0.25, 0.5, 0.75, 1.0)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def boot(x, rng):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def run(root, arm, tag):
    R = list(csv.DictReader(open(os.path.join(root, arm + tag, "log.csv"))))
    t = np.array([num(r["t"]) for r in R])
    late = t >= t[-1] / 2
    col = lambda k: np.array([num(r[k]) for r in R])  # noqa: E731
    s = col("s")
    return dict(t=t, s=s, s_traj=[float(s[min(len(s) - 1, int(f * len(s)) - 1)]) for f in FR],
                s_sd=float(np.nanmean(col("s_sd")[late])), ill=float(np.nanmean(col("ill")[late])),
                n=float(np.nanmean(col("n")[late])), end_s=float(s[-1]))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "sd_paper_extra.json"))
    ap.add_argument("--figs", default="")
    a = ap.parse_args()
    rng = np.random.default_rng(12345)
    D = {arm: {t: run(a.root, arm, t) for t in TAGS} for arm in ARMS}
    out = {"arms": {}}
    for arm in ARMS:
        v = D[arm]
        ill = [v[t]["ill"] for t in TAGS]
        n = [v[t]["n"] for t in TAGS]
        sd = [v[t]["s_sd"] for t in TAGS]
        out["arms"][arm] = dict(
            s_traj=[float(np.mean([v[t]["s_traj"][i] for t in TAGS])) for i in range(len(FR))],
            end_s_per_seed=[round(v[t]["end_s"], 4) for t in TAGS],
            s_sd_late=dict(mean=float(np.mean(sd)), ci=boot(sd, rng)),
            ill_late=dict(mean=float(np.mean(ill)), ci=boot(ill, rng)),
            pop_late=dict(mean=float(np.mean(n)), ci=boot(n, rng)))
    f0 = np.array([D["sd4v_f0"][t]["ill"] for t in TAGS])
    fv = np.array([D["sd4v_fv"][t]["ill"] for t in TAGS])
    ev = np.array([D["sd4v"][t]["ill"] for t in TAGS])
    per = (f0 - ev) / (f0 - fv)
    idx = rng.integers(0, 10, (B, 10))
    ratio_bs = (f0[idx].mean(1) - ev[idx].mean(1)) / (f0[idx].mean(1) - fv[idx].mean(1))
    out["recovery_sd4v"] = dict(
        ratio_of_means=float((f0.mean() - ev.mean()) / (f0.mean() - fv.mean())),
        ratio_ci=[float(np.percentile(ratio_bs, 2.5)), float(np.percentile(ratio_bs, 97.5))],
        per_seed=[round(float(x), 4) for x in per])
    out["fv_minus_sd0v_ill"] = dict(mean=float((fv - np.array([D["sd0v"][t]["ill"] for t in TAGS])).mean()),
                                    ci=boot(fv - np.array([D["sd0v"][t]["ill"] for t in TAGS]), rng))
    out["sd2v_minus_sd4v_ill"] = dict(
        mean=float(np.mean([D["sd2v"][t]["ill"] - D["sd4v"][t]["ill"] for t in TAGS])),
        ci=boot([D["sd2v"][t]["ill"] - D["sd4v"][t]["ill"] for t in TAGS], rng))
    # review 1 (draft 2), all exploratory: run length, spread load, the k = 2 cell
    def pd(a1, a2):
        x = np.array([D[a1][t]["ill"] - D[a2][t]["ill"] for t in TAGS])
        return dict(mean=float(x.mean()), ci=boot(x, rng))
    out["t_end"] = {arm: dict(mean=float(np.mean([D[arm][t]["t"][-1] for t in TAGS])),
                              min=float(min(D[arm][t]["t"][-1] for t in TAGS)),
                              max=float(max(D[arm][t]["t"][-1] for t in TAGS))) for arm in ARMS}
    out["t_end_all"] = dict(min=min(v["min"] for v in out["t_end"].values()), max=max(v["max"] for v in out["t_end"].values()))
    out["sd4s_minus_fv_ill"] = pd("sd4s", "sd4v_fv")
    out["sd4s_minus_sd0s_ill"] = pd("sd4s", "sd0s")
    out["sd2s_minus_sd0s_ill"] = pd("sd2s", "sd0s")
    out["sd2v_minus_f0_ill"] = pd("sd2v", "sd4v_f0")
    # review 2 (draft 4), exploratory: needs the addendum B arms (shipped in runs/j2live)
    if os.path.exists(os.path.join(a.root, "sd2v_f0_b1s9")):
        for arm in ("sd2v_f0", "sd2v_fv", "sd4s_f0", "sd2s_f0"):
            D[arm] = {t: run(a.root, arm, t) for t in TAGS}
        out["sd4v_f0_minus_sd2v_f0_ill"] = pd("sd4v_f0", "sd2v_f0")
        out["sd0v_minus_sd0s_ill"] = pd("sd0v", "sd0s")
        b1 = np.mean([D["sd4s"][t]["ill"] - D["sd4s_f0"][t]["ill"] for t in TAGS])
        gap = np.mean([D["sd4v"][t]["ill"] - D["sd4v_fv"][t]["ill"] for t in TAGS])
        out["B1_share_of_sd4v_shortfall"] = dict(B1=float(b1), shortfall=float(gap), share=float(b1 / gap))
        out["static_f0_k4_equals_k2_runs"] = int(sum(
            open(os.path.join(a.root, "sd4s_f0" + t, "log.csv"), "rb").read() ==
            open(os.path.join(a.root, "sd2s_f0" + t, "log.csv"), "rb").read() for t in TAGS))
    out["fv_minus_sd0v_ill"] = pd("sd4v_fv", "sd0v")
    rec = np.array(out["recovery_sd4v"]["per_seed"]); ssd = np.array([D["sd4v"][t]["s_sd"] for t in TAGS])
    out["corr_recovery_s_sd_sd4v"] = float(np.corrcoef(rec, ssd)[0, 1])
    out["corr_recovery_s_sd_sd4v_without_max_sd"] = float(np.corrcoef(np.delete(rec, ssd.argmax()), np.delete(ssd, ssd.argmax()))[0, 1])
    e2 = np.array([D["sd2v"][t]["end_s"] for t in TAGS])
    out["sd2v_end_s"] = dict(mean=float(e2.mean()), ci=boot(e2, rng), n_in_plateau=int(((e2 >= 0) & (e2 <= 0.5)).sum()))
    TA = [f"_b1a{i:03d}" for i in range(100)]  # k = 8 addendum runs (exploratory readouts, not in b1a_score)
    if os.path.exists(os.path.join(a.root, "sd8v_b1a099")):
        Q = {arm: {t: run(a.root, arm, t) for t in TA} for arm in ("sd8v", "sd8s")}
        for arm in Q:
            out[f"addendum_{arm}"] = dict(s_sd_late=float(np.mean([Q[arm][t]["s_sd"] for t in TA])),
                                          ill_late=float(np.mean([Q[arm][t]["ill"] for t in TA])))
        x = np.array([Q["sd8v"][t]["ill"] - Q["sd8s"][t]["ill"] for t in TA])
        out["addendum_v_minus_s_ill"] = dict(mean=float(x.mean()), ci=boot(x, rng))
        out["addendum_sd8v_abs_err"] = float(np.mean([abs(Q["sd8v"][t]["end_s"] - 0.25) for t in TA]))
    json.dump(out, open(a.out, "w"), indent=1)
    if a.figs:
        figs(D, a.figs)
    for arm in ARMS:
        o = out["arms"][arm]
        print(arm, "s_traj", np.round(o["s_traj"], 3), "s_sd %.3f ill %.3f pop %.0f" % (
            o["s_sd_late"]["mean"], o["ill_late"]["mean"], o["pop_late"]["mean"]))
    print("recovery", out["recovery_sd4v"]["ratio_of_means"], out["recovery_sd4v"]["ratio_ci"])


def figs(D, od):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(od, exist_ok=True)
    col = {"sd0v": "#7a7a7a", "sd2v": "#2a78b5", "sd4v": "#c0392b", "sd8v": "#1e8f5a"}
    lab = {"sd0v": "k = 0 (no delay)", "sd2v": "k = 2", "sd4v": "k = 4", "sd8v": "k = 8"}
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=150)
    grid = np.linspace(0, 1, 101)
    for arm in ("sd0v", "sd2v", "sd4v", "sd8v"):
        ys = []
        for t in TAGS:
            r = D[arm][t]
            ys.append(np.interp(grid, r["t"] / r["t"][-1], r["s"]))
        ys = np.array(ys)
        ax.plot(grid, ys.mean(0), color=col[arm], lw=2, label=lab[arm])
        ax.fill_between(grid, np.percentile(ys, 25, 0), np.percentile(ys, 75, 0), color=col[arm], alpha=0.12, lw=0)
    ax.axhline(0.25, color="#333333", lw=1, ls="--")
    ax.text(0.01, 0.27, "field speed v = 0.25 cells/step", fontsize=8, color="#333333")
    ax.set_xlabel("fraction of run (100 generations)")
    ax.set_ylabel("population mean s (cells/step)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(od, "fig_s_traj.png"))
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=150)
    order = ["sd0v", "sd4v_fv", "sd4v", "sd4v_f0", "sd2v", "sd8v"]
    names = ["k 0", "k 4, s = v\n(fixed)", "k 4, s\nevolved", "k 4, s = 0\n(fixed)", "k 2, s\nevolved", "k 8, s\nevolved"]
    rng = np.random.default_rng(12345)
    for i, arm in enumerate(order):
        x = np.array([D[arm][t]["ill"] for t in TAGS])
        lo, hi = boot(x, rng)
        ax.bar(i, x.mean(), width=0.6, color="#c0392b" if arm == "sd4v" else "#9aa5b1")
        ax.errorbar(i, x.mean(), yerr=[[x.mean() - lo], [hi - x.mean()]], color="#222222", capsize=3, lw=1)
        ax.text(i, hi + 0.004, "%.3f" % x.mean(), ha="center", fontsize=8)
    ax.set_xticks(range(len(order)), names, fontsize=8)
    ax.set_ylabel("illness onsets per agent-step\n(late half, drifting field)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(od, "fig_ill.png"))
    plt.close(fig)


if __name__ == "__main__":
    main()
