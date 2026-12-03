"""Independent re-derivation of the addendum B (B.*) and Intel cross-class (Y.*) numbers of paper 5 (draft 3),
plus checks used in review.md. Reads only the shipped CSVs (repo/repro/runs/**/log.csv); does not import or run any
of the authors' scorers or simulators. numpy + stdlib only. Own bootstrap seed (2027), so CIs differ from the
paper's by Monte-Carlo noise only.

    python rederive.py [path/to/repo]
"""
import csv
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo")
J2 = os.path.join(REPO, "repro", "runs", "j2live")
XI = os.path.join(REPO, "repro", "runs", "xclass_intel1")
TAGS = [f"_b1s{i}" for i in range(10)]
V = 0.25
B = 10000
RNG = np.random.default_rng(2027)


def rows(d):
    with open(os.path.join(d, "log.csv"), newline="") as fh:
        return list(csv.DictReader(fh))


def fnum(x):
    return float(x) if x not in ("", None) else math.nan


def run(root, arm, tag):
    """Own readouts: late window = rows with t >= t_end/2; extinct = any late row with n == 0 or empty last 'eta'."""
    R = rows(os.path.join(root, arm + tag))
    t = np.array([fnum(r["t"]) for r in R])
    late = [r for r, tt in zip(R, t) if tt >= t[-1] / 2]
    ext = (not late) or any(fnum(r["n"]) == 0 for r in late) or R[-1].get("eta", "") == ""
    col = lambda k: np.array([fnum(r[k]) for r in late])  # noqa: E731
    return dict(extinct=ext, t_end=t[-1], ill=float(np.nanmean(col("ill"))), pop=float(np.nanmean(col("n"))),
                end_s=fnum(R[-1]["s"]), s_sd_late=float(np.nanmean(col("s_sd"))), nrows=len(R))


def arm(root, a):
    return [run(root, a, t) for t in TAGS]


def ci(x):
    x = np.asarray(x, float)
    bs = x[RNG.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def summ(x):
    x = np.asarray(x, float)
    return dict(mean=float(x.mean()), ci=ci(x), pos=int((x > 0).sum()), n=len(x))


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def main():
    out = {}
    # ---------------------------------------------------------------- addendum B
    NEW = ["sd4s_f0", "sd2s_f0", "sd2v_f0", "sd2v_fv"]
    OLD = ["sd0s", "sd4s", "sd2s", "sd2v", "sd4v_f0", "sd4v_fv", "sd0v", "sd4v"]
    D = {a: arm(J2, a) for a in NEW + OLD}
    ill = {a: np.array([r["ill"] for r in D[a]]) for a in D}
    out["B.extinct"] = {a: sum(r["extinct"] for r in D[a]) for a in NEW + OLD}
    out["B.ill"] = {a: round(float(ill[a].mean()), 6) for a in NEW + OLD}
    C = {"B-1": ("sd4s", "sd4s_f0"), "B-2": ("sd4s_f0", "sd0s"), "B-3": ("sd2s", "sd2s_f0"),
         "B-4": ("sd2v_fv", "sd2v_f0"), "B-5": ("sd4v_f0", "sd2v_fv"), "B-6": ("sd2v", "sd2v_fv"),
         "X-1": ("sd4s_f0", "sd4v_fv"),
         # exploratory extras used in review.md (not registered)
         "x.sd4v_f0-sd2v_f0": ("sd4v_f0", "sd2v_f0"), "x.sd2v_f0-sd0v": ("sd2v_f0", "sd0v"),
         "x.sd0v-sd0s": ("sd0v", "sd0s"), "x.sd4v_fv-sd0v": ("sd4v_fv", "sd0v"),
         "x.sd4v-sd4v_fv": ("sd4v", "sd4v_fv")}
    con = {k: summ(ill[a] - ill[b]) for k, (a, b) in C.items()}
    out["B.contrasts"] = con
    up = lambda c: c["mean"] > 0 and c["ci"][0] > 0  # noqa: E731
    out["B.verdicts"] = {k: ("HIT" if (up(con[k]) if k != "B-4" else (con[k]["ci"][0] > -0.01 and con[k]["ci"][1] < 0.01))
                             else "miss") for k in ["B-1", "B-2", "B-3", "B-4", "B-5", "B-6"]}
    # duplicate-run check: are the static fixed-s arms at k = 2 and k = 4 the same simulation?
    out["dup.sd4s_f0_vs_sd2s_f0"] = {
        "log_identical": sum(md5(os.path.join(J2, "sd4s_f0" + t, "log.csv")) == md5(os.path.join(J2, "sd2s_f0" + t, "log.csv")) for t in TAGS),
        "diag_identical": sum(md5(os.path.join(J2, "sd4s_f0" + t, "diag.csv")) == md5(os.path.join(J2, "sd2s_f0" + t, "diag.csv")) for t in TAGS)}
    cfg = lambda a, t: json.load(open(os.path.join(J2, a + t, "config.json")))  # noqa: E731
    c4, c2 = cfg("sd4s_f0", "_b1s0"), cfg("sd2s_f0", "_b1s0")
    out["dup.config_diff_keys"] = sorted(k for k in c4["cfg"] if c4["cfg"][k] != c2["cfg"].get(k))
    out["B.t_end_mean"] = {a: float(np.mean([r["t_end"] for r in D[a]])) for a in NEW + OLD}
    out["B.sd4s_end_s_per_seed"] = [round(r["end_s"], 3) for r in D["sd4s"]]
    out["B.sd2v_end_s_per_seed"] = [round(r["end_s"], 3) for r in D["sd2v"]]
    out["B.s_sd_late"] = {a: round(float(np.mean([r["s_sd_late"] for r in D[a]])), 4) for a in ("sd4s", "sd2s", "sd4v", "sd2v")}
    out["B.s_sd_late_fixed_arms"] = {a: float(np.nanmax([r["s_sd_late"] for r in D[a]])) for a in NEW}
    out["B.end_s_fixed_arms"] = {a: sorted({round(r["end_s"], 6) for r in D[a]}) for a in NEW}
    # fraction of the evolved k4 shortfall matched by the static spread load (exploratory)
    out["x.ratio_B1_to_sd4v_minus_fv"] = float(con["B-1"]["mean"] / con["x.sd4v-sd4v_fv"]["mean"])

    # ---------------------------------------------------------------- Intel re-run (section 5b)
    YA = ["sd0v", "sd4v", "sd4s", "sd4v_f0", "sd4v_fv", "sd8v"]
    Y = {a: arm(XI, a) for a in YA}
    A = {a: (D[a] if a in D else arm(J2, a)) for a in YA}
    yi = {a: np.array([r["ill"] for r in Y[a]]) for a in YA}
    ye = {a: np.array([r["end_s"] for r in Y[a]]) for a in YA}
    out["Y.extinct"] = {a: sum(r["extinct"] for r in Y[a]) for a in YA}
    out["Y.end_s"] = {a: summ(ye[a]) for a in ("sd0v", "sd4v", "sd4s", "sd8v")}
    out["Y.ill"] = {a: round(float(yi[a].mean()), 6) for a in YA}
    sd6, sd7 = summ(yi["sd4v_f0"] - yi["sd4v_fv"]), summ(yi["sd4v_f0"] - yi["sd0v"])
    out["Y.SD6"], out["Y.SD7"] = sd6, sd7
    s4, s8 = out["Y.end_s"]["sd4v"], out["Y.end_s"]["sd8v"]
    out["Y.verdicts"] = {"SD-1": s4["mean"] > .1 and s4["ci"][0] > .05 and s8["mean"] > .1 and s8["ci"][0] > .05,
                         "SD-2": abs(s4["mean"] - V) < .08, "SD-4": abs(out["Y.end_s"]["sd0v"]["mean"]) < .1,
                         "SD-6": up(sd6), "SD-7": up(sd7)}
    f0, fv, ev = yi["sd4v_f0"].mean(), yi["sd4v_fv"].mean(), yi["sd4v"].mean()
    out["Y.recovery_sd4v"] = float((f0 - ev) / (f0 - fv))
    out["Y.s_sd_late_sd4v"] = float(np.mean([r["s_sd_late"] for r in Y["sd4v"]]))
    # Intel vs AMD, run by run
    same_rows = ident = 0
    maxrel, maxrel_where, maxabs_ill, maxabs_s = 0.0, None, 0.0, 0.0
    int_cols_equal = True
    diff_cols = set()
    for a in YA:
        for i, t in enumerate(TAGS):
            px, py = os.path.join(XI, a + t, "log.csv"), os.path.join(J2, a + t, "log.csv")
            ident += md5(px) == md5(py)
            X, Yr = rows(os.path.join(XI, a + t)), rows(os.path.join(J2, a + t))
            same_rows += len(X) == len(Yr)
            for rx, ry in zip(X, Yr):
                for k in rx:
                    u, w = fnum(rx[k]), fnum(ry[k])
                    if math.isnan(u) and math.isnan(w):
                        continue
                    if u != w:
                        diff_cols.add(k)
                        if k in ("t", "n", "world"):
                            int_cols_equal = False
                        rel = abs(u - w) / max(abs(w), 1e-12)
                        if rel > maxrel:
                            maxrel, maxrel_where = rel, (a + t, k, rx["t"])
            ill_amd, ill_int = A[a][i]["ill"], Y[a][i]["ill"]
            maxabs_ill = max(maxabs_ill, abs(ill_amd - ill_int))
            maxabs_s = max(maxabs_s, abs(A[a][i]["end_s"] - Y[a][i]["end_s"]))
    out["Y.vs_amd"] = dict(runs=len(YA) * 10, same_row_count=same_rows, byte_identical_logs=ident, max_rel_diff=maxrel,
                           max_rel_where=maxrel_where, int_cols_equal=int_cols_equal, cols_differing=sorted(diff_cols),
                           max_abs_diff_ill_readout=maxabs_ill, max_abs_diff_end_s=maxabs_s)
    out["Y.amd_same_quantities"] = {
        "end_s": {a: float(np.mean([r["end_s"] for r in A[a]])) for a in ("sd0v", "sd4v", "sd4s", "sd8v")},
        "recovery": float((ill["sd4v_f0"].mean() - ill["sd4v"].mean()) / (ill["sd4v_f0"].mean() - ill["sd4v_fv"].mean())),
        "SD6": float((ill["sd4v_f0"] - ill["sd4v_fv"]).mean()), "SD7": float((ill["sd4v_f0"] - ill["sd0v"]).mean())}

    # ---------------------------------------------------------------- labels (task 5)
    paper = open(os.path.join(REPO, "paper.md"), encoding="utf-8").read()
    keys = set()
    for line in open(os.path.join(REPO, "repro", "numbers.txt"), encoding="utf-8"):
        if line.strip():
            keys.add(line.split(" ", 1)[0])
    labels = set()
    for br in re.findall(r"\[([A-Z]\.[^\]]*)\]", paper):
        for lab in re.split(r",\s*", br):
            labels.add(lab.strip())
    missing = []
    for lab in sorted(labels):
        if lab.endswith(".*"):
            ok = any(k.startswith(lab[:-1]) for k in keys)
        else:
            ok = lab in keys or any(k.startswith(lab + ".") for k in keys)
        if not ok:
            missing.append(lab)
    out["labels"] = dict(n=len(labels), missing=missing)

    # ---------------------------------------------------------------- host list
    hosts = list(csv.DictReader(open(os.path.join(REPO, "prereg", "run_hosts.csv"), encoding="utf-8")))
    out["run_hosts"] = dict(n=len(hosts), columns=list(hosts[0].keys()) if hosts else [],
                            b1b_rows=sum(1 for h in hosts if any(x in json.dumps(h) for x in NEW)),
                            intel_rows=sum(1 for h in hosts if "intel" in json.dumps(h).lower()))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
