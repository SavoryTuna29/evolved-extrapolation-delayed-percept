"""Batch 1 scorer (designs/b1_batch1.md; frozen with it). Reads runs/j2live/<arm>_b1s<i>/log.csv.
  python b1_score.py [--root runs/j2live] [--out runs/b1_score.json] [--parts SD,RS,ETA,MS2,GK,TSH]
Parts with no complete cell are reported as "pending". A cell is complete when all 10 seeds have a finished run
(config.json has "minutes"); extinct runs (no agents before t_end / 2) are dropped from that cell and counted."""
import argparse
import csv
import json
import math
import os

import numpy as np

TAGS = [f"_b1s{i}" for i in range(10)]
B = 10000
V = 0.25  # SD drift speed (cells per step)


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
    if not late or any(f(r, "n") == 0 for r in late) or not rows[-1].get("eta"):
        return dict(extinct=True)
    first, last = rows[0], rows[-1]
    m = lambda k: float(np.nanmean([f(r, k) for r in late]))  # noqa: E731
    out = dict(extinct=False, t_end=t_end, pop=m("n"))
    for k in ("s", "r", "wf"):
        if last.get(k, "") != "":
            out["end_" + k] = f(last, k)
    if last.get("ill", "") != "":
        out["ill"] = m("ill")
    out["dlog_eta"] = math.log(f(last, "eta") / f(first, "eta"))
    out["dlog_H"] = math.log(abs(f(last, "H")) / abs(f(first, "H"))) if f(first, "H") != 0 else math.nan
    eh0, eh1 = f(first, "etaH"), f(last, "etaH")
    out["dlog_etaH"] = math.log(eh1 / eh0) if eh0 > 0 and eh1 > 0 else math.nan
    return out


class Data:
    def __init__(self, root):
        self.root = root
        self.cache = {}

    def cell(self, arm):
        if arm not in self.cache:
            self.cache[arm] = {t: load(self.root, arm, t) for t in TAGS}
        return self.cache[arm]

    def complete(self, *arms):
        return all(all(v is not None for v in self.cell(a).values()) for a in arms)

    def vals(self, arm, key):
        return {t: v[key] for t, v in self.cell(arm).items() if v and not v["extinct"] and key in v
                and not math.isnan(v[key])}

    def extinct(self, arm):
        return sum(1 for v in self.cell(arm).values() if v and v["extinct"])


def boot(x, rng):
    x = np.asarray(x, float)
    if len(x) < 2:
        return [math.nan, math.nan]
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def mean_ci(d, arm, key, rng):
    v = list(d.vals(arm, key).values())
    return dict(mean=float(np.mean(v)) if v else math.nan, ci=boot(v, rng), n=len(v))


def paired(d, a1, a2, key, rng):
    v1, v2 = d.vals(a1, key), d.vals(a2, key)
    ts = sorted(set(v1) & set(v2))
    x = [v1[t] - v2[t] for t in ts]
    return dict(mean=float(np.mean(x)) if x else math.nan, ci=boot(x, rng), n=len(x))


def unpaired(d, a1, a2, key, rng):
    x1, x2 = np.array(list(d.vals(a1, key).values())), np.array(list(d.vals(a2, key).values()))
    if len(x1) < 2 or len(x2) < 2:
        return dict(mean=math.nan, ci=[math.nan, math.nan])
    bs = x1[rng.integers(0, len(x1), (B, len(x1)))].mean(1) - x2[rng.integers(0, len(x2), (B, len(x2)))].mean(1)
    return dict(mean=float(x1.mean() - x2.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])


def strictly(seq, down=True):
    return all((a > b) if down else (a < b) for a, b in zip(seq, seq[1:]))


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def part_sd(d, rng):
    arms = [f"sd{k}{v}" for k in (0, 2, 4, 8) for v in "vs"] + ["sd4v_f0", "sd4v_fv"]
    if not d.complete(*arms):
        return "pending"
    s = {a: mean_ci(d, a, "end_s", rng) for a in arms}
    p = {}
    p["SD-1"] = all(s[a]["mean"] > 0.1 and s[a]["ci"][0] > 0.05 for a in ("sd4v", "sd8v"))
    p["SD-2"] = abs(s["sd4v"]["mean"] - V) < 0.08
    p["SD-3"] = all(abs(s[a]["mean"]) < 0.05 for a in ("sd4s", "sd8s"))
    p["SD-4"] = abs(s["sd0v"]["mean"]) < 0.1
    err = [float(np.mean([abs(x - V) for x in d.vals(f"sd{k}v", "end_s").values()])) for k in (2, 4, 8)]
    p["SD-5"] = strictly(err, down=True)
    c6 = paired(d, "sd4v_f0", "sd4v_fv", "ill", rng)
    c7 = paired(d, "sd4v_f0", "sd0v", "ill", rng)
    p["SD-6"] = c6["mean"] > 0 and c6["ci"][0] > 0
    p["SD-7"] = c7["mean"] > 0 and c7["ci"][0] > 0
    ill = {a: mean_ci(d, a, "ill", rng) for a in arms}
    pop = {a: mean_ci(d, a, "pop", rng) for a in arms}
    return dict(hits=p, end_s=s, abs_err_vs_k=err, ill=ill, pop=pop, SD6=c6, SD7=c7,
                extinct={a: d.extinct(a) for a in arms})


def part_rs(d, rng):
    arms = ["rsT150", "rsT600", "rsST", "rsT150S", "rsT150free", "rsT150shuf", "rsT150none"]
    if not d.complete(*arms):
        return "pending"
    r = {a: mean_ci(d, a, "end_r", rng) for a in arms}
    c = {k: paired(d, a, b, "end_r", rng) for k, a, b in (("RS-3", "rsT150shuf", "rsT150"), ("RS-4", "rsST", "rsT150"),
                                                         ("RS-5", "rsT150S", "rsT150"), ("RS-6", "rsT600", "rsT150"))}
    c7 = paired(d, "rsT150free", "rsT150none", "ill", rng)
    p = {"RS-1": r["rsT150free"]["mean"] > 0.15 and r["rsT150free"]["ci"][0] > 0.1,
         "RS-2": r["rsT150"]["mean"] < 0.07}
    for k in ("RS-3", "RS-4", "RS-5"):
        p[k] = c[k]["mean"] < 0 and c[k]["ci"][1] < 0
    p["RS-7"] = c7["mean"] < 0 and c7["ci"][1] < 0
    return dict(hits=p, end_r=r, contrasts=c, RS6_exploratory=c["RS-6"], RS7=c7,
                ill={a: mean_ci(d, a, "ill", rng) for a in arms}, pop={a: mean_ci(d, a, "pop", rng) for a in arms},
                extinct={a: d.extinct(a) for a in arms})


def part_eta(d, rng):
    arms = ["live", "live_mm", "live_swap", "live_nc", "live_mm_nc", "live_swap_nc"]
    if not d.complete(*arms):
        return "pending"
    e = {a: mean_ci(d, a, "dlog_eta", rng) for a in arms}
    h = {a: mean_ci(d, a, "dlog_H", rng) for a in arms}
    c2 = paired(d, "live_nc", "live", "dlog_eta", rng)
    c3e = paired(d, "live_swap", "live_mm", "dlog_eta", rng)
    c3h = paired(d, "live_swap", "live_mm", "dlog_H", rng)
    c4 = paired(d, "live_mm_nc", "live_nc", "dlog_eta", rng)
    p = {"ETA-1": e["live"]["mean"] < 0, "ETA-2": c2["mean"] > 0 and c2["ci"][0] > 0,
         "ETA-3": c3e["mean"] > 0 and c3h["mean"] < 0, "ETA-4": abs(c4["mean"]) < 0.05}
    return dict(hits=p, dlog_eta=e, dlog_H=h, ETA2=c2, ETA3_eta=c3e, ETA3_H=c3h, ETA4=c4,
                extinct={a: d.extinct(a) for a in arms})


def part_ms2(d, rng):
    ps = [0, 15, 30, 45, 60]
    arms = ["g0dM"] + [f"g0dM_av{p}" for p in ps[1:]] + ["g4dM"]
    if not d.complete(*arms):
        return "pending"
    ill = {a: mean_ci(d, a, "ill", rng) for a in arms}
    eh = {a: mean_ci(d, a, "dlog_etaH", rng) for a in arms}
    k0 = arms[:-1]
    target = ill["g4dM"]["mean"]
    matched = min(k0[1:], key=lambda a: abs(ill[a]["mean"] - target))
    p = {"MS2-0": strictly([ill[a]["mean"] for a in k0], down=True),
         "MS2-1": eh[matched]["mean"] > eh["g4dM"]["mean"] + 0.15,
         "MS2-2": spearman(ps, [eh[a]["mean"] for a in k0]) < 0}
    return dict(hits=p, matched_p=matched, ill=ill, dlog_etaH=eh,
                matched_minus_g4=unpaired(d, matched, "g4dM", "dlog_etaH", rng),
                extinct={a: d.extinct(a) for a in arms})


def part_gk(d, rng):
    arms = [f"g{k}d{r}" for r in "XL" for k in (0, 1, 2, 4)]
    if not d.complete(*arms):
        return "pending"
    eh = {a: mean_ci(d, a, "dlog_etaH", rng) for a in arms}
    c4 = paired(d, "g0dX", "g4dX", "dlog_etaH", rng)
    l1 = paired(d, "g0dL", "g1dL", "dlog_etaH", rng)
    p = {"GKX-3": strictly([eh[f"g{k}dX"]["mean"] for k in (0, 1, 2, 4)], down=True),
         "GKX-4": c4["mean"] > 0 and c4["ci"][0] > 0, "GKL-1": l1["mean"] > 0 and l1["ci"][0] > 0,
         "GKL-2": all(eh[f"g{k}dL"]["mean"] < 0 for k in (0, 1, 2, 4))}
    return dict(hits=p, dlog_etaH=eh, GKX4=c4, GKL1=l1, extinct={a: d.extinct(a) for a in arms})


def part_tsh(d, rng):
    arms = ["tshd", "texp", "texp_sh"]
    if not d.complete(*arms):
        return "pending"
    wf = {a: mean_ci(d, a, "end_wf", rng) for a in arms}
    c6 = unpaired(d, "tshd", "texp_sh", "end_wf", rng)
    c7 = paired(d, "texp", "tshd", "end_wf", rng)
    p = {"TS-6": c6["mean"] > 0 and c6["ci"][0] > 0, "TS-7": c7["mean"] > 0 and c7["ci"][0] > 0}
    return dict(hits=p, end_wf=wf, TS6=c6, TS7=c7, extinct={a: d.extinct(a) for a in arms})


PARTS = dict(SD=part_sd, RS=part_rs, ETA=part_eta, MS2=part_ms2, GK=part_gk, TSH=part_tsh)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b1_score.json"))
    ap.add_argument("--parts", default=",".join(PARTS))
    a = ap.parse_args()
    d = Data(a.root)
    res = {}
    for k in a.parts.split(","):
        res[k] = PARTS[k](d, np.random.default_rng(12345))
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    for k, v in res.items():
        print(k, "pending" if v == "pending" else {h: ("HIT" if x else "miss") for h, x in v["hits"].items()})


if __name__ == "__main__":
    main()
