"""Independent re-derivation of batch 16 (paper 5 v2, Sec. 5d) from the shipped run outputs.
Does NOT import the authors' scorer. Readouts per prereg/b16_spread_mutation.md ("as paper 5"):
  late = rows with t >= t_end/2 (t_end = t of the last row); end_s = s in the last row;
  s_sd_late = mean of s_sd over late rows; ill = mean of ill over late rows (blank cells skipped).
P-1..P-3: paired over seed tags, mean difference, 95% percentile bootstrap (B 10000). P-4: mean of end_s(m01).
CIs computed twice: (a) own rng (seed 2026); (b) the registered convention (default_rng(12345), draws in the
registered order) to check the printed CIs exactly.
Extra checks (reviewer's): founders and mut_mask per run, spread trend in the late half (equilibrium?),
m01 - fv, b16 m10 vs the main study's sd4v (founders 0), b16 controls vs main controls.
  python rederive.py [path/to/repo]"""
import csv, json, math, os, sys
import numpy as np

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo")
J = os.path.join(REPO, "repro", "runs", "j2live")
ARMS = ["sd4v_s25m10", "sd4v_s25m03", "sd4v_s25m01", "sd4v_fv", "sd4v_f0"]
EVO = ARMS[:3]
SDS = {"sd4v_s25m10": 0.1, "sd4v_s25m03": 0.03, "sd4v_s25m01": 0.01}
B = 10000


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def readrun(d):
    rows = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    cfg = json.load(open(os.path.join(d, "config.json")))
    t = np.array([fnum(r["t"]) for r in rows])
    col = lambda k: np.array([fnum(r.get(k)) for r in rows])
    late = t >= t[-1] / 2
    n = col("n")
    s, ssd, ill = col("s"), col("s_sd"), col("ill")
    # spread trend in the late half: OLS slope of s_sd on generation, per 10 generations
    gen = col("gen")
    sl = np.polyfit(gen[late], ssd[late], 1)[0] * 10 if late.sum() > 2 else math.nan
    smask = [m for m in cfg["cfg"]["mut_mask"] if m[0] == "hebb2" and list(m[1]) == [2, 10, 5]]
    return dict(extinct=bool((n[late] == 0).any()), end_s=float(s[-1]), s_sd_late=float(np.nanmean(ssd[late])),
                ill=float(np.nanmean(ill[late])), s0=float(s[0]), sdmask=(smask[0][2] if smask else None),
                t_end=int(t[-1]), gen_end=float(gen[-1]), n_late_rows=int(late.sum()), sd_slope10=float(sl),
                ssd_first_late=float(ssd[late][0]), ssd_last=float(ssd[-1]), cfg=cfg)


def boot_mean(x, rng):
    x = np.asarray(x)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def boot_unpaired_diff(x, y, rng):
    x, y = np.asarray(x), np.asarray(y)
    bx = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    by = y[rng.integers(0, len(y), (B, len(y)))].mean(1)
    d = bx - by
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def main():
    tags = [f"_b16s{i}" for i in range(10)]
    R = {a: {t: readrun(os.path.join(J, a + t)) for t in tags} for a in ARMS}
    out = {}
    print("== per-run checks ==")
    bad = []
    for a in ARMS:
        for t in tags:
            r = R[a][t]
            exp_s0 = 0.0 if a == "sd4v_f0" else 0.25
            exp_mask = SDS.get(a)
            if r["s0"] != exp_s0 or r["sdmask"] != exp_mask or r["extinct"] or r["cfg"]["cfg"]["sd_k"] != 4 \
                    or r["cfg"]["cfg"]["sd_drift"] != 4 or not r["cfg"]["cfg"]["sd_gene"]:
                bad.append((a, t, r["s0"], r["sdmask"], r["extinct"]))
    print("runs failing founder/mask/extinction/sd_k/sd_drift/sd_gene checks:", bad or "none")
    # seeds equal across arms per tag (pairing)
    seeds_ok = all(len({R[a][t]["cfg"]["seed"] for a in ARMS}) == 1 for t in tags)
    print("same seed across the 5 arms for every tag:", seeds_ok)
    # fixed arms really fixed
    for a in ("sd4v_fv", "sd4v_f0"):
        print(a, "max |s_sd_late|:", max(R[a][t]["s_sd_late"] for t in tags),
              "end_s range:", min(R[a][t]["end_s"] for t in tags), max(R[a][t]["end_s"] for t in tags))

    V = lambda a, k: np.array([R[a][t][k] for t in tags])
    print("\n== per-seed readouts ==")
    for a in ARMS:
        print(a, "end_s", np.round(V(a, "end_s"), 4), "\n   s_sd", np.round(V(a, "s_sd_late"), 4),
              "\n   ill ", np.round(V(a, "ill"), 4), "\n   t_end", V(a, "t_end"))

    def contrasts(rng):
        C = {}
        for pid, a1, a2, k in (("P-1", "sd4v_s25m10", "sd4v_s25m01", "s_sd_late"),
                               ("P-2", "sd4v_s25m10", "sd4v_s25m01", "ill"),
                               ("P-3", "sd4v_s25m03", "sd4v_s25m01", "s_sd_late")):
            x = V(a1, k) - V(a2, k)
            C[pid] = dict(mean=float(x.mean()), ci=boot_mean(x, rng), n=len(x), pos=int((x > 0).sum()))
        x = V("sd4v_s25m01", "end_s")
        C["P-4"] = dict(mean=float(x.mean()), ci=boot_mean(x, rng), n=len(x))
        return C

    def cells(rng):
        return {k: {a: dict(mean=float(V(a, k).mean()), ci=boot_mean(V(a, k), rng))
                    for a in (EVO if k != "ill" else ARMS)} for k in ("end_s", "s_sd_late", "ill")}

    rngA = np.random.default_rng(2026)
    CA, CellA = contrasts(rngA), cells(rngA)
    rngR = np.random.default_rng(12345)  # registered convention and order
    CR = contrasts(rngR)
    CellR = cells(rngR)
    verd = {p: ("HIT" if CA[p]["mean"] > 0 and CA[p]["ci"][0] > 0 else "miss") for p in ("P-1", "P-2", "P-3")}
    verd["P-4"] = "HIT" if abs(CA["P-4"]["mean"] - 0.25) < 0.08 else "miss"
    ill = {a: V(a, "ill").mean() for a in ARMS}
    share = {a: float((ill["sd4v_f0"] - ill[a]) / (ill["sd4v_f0"] - ill["sd4v_fv"])) for a in EVO}
    # per-seed share (alternative definition, as the main study's per_seed list)
    share_ps = {a: np.round((V("sd4v_f0", "ill") - V(a, "ill")) / (V("sd4v_f0", "ill") - V("sd4v_fv", "ill")), 3).tolist()
                for a in EVO}
    out.update(contrasts_own_rng=CA, contrasts_registered_rng=CR, verdicts=verd, cells_own_rng=CellA,
               cells_registered_rng=CellR, gap_share=share, gap_share_per_seed=share_ps)

    # compare with numbers.txt
    print("\n== comparison with repro/numbers.txt (M.*) ==")
    NT = {}
    for line in open(os.path.join(REPO, "repro", "numbers.txt"), encoding="utf-8"):
        k, _, v = line.strip().partition(" ")
        if k.startswith("M."):
            NT[k] = json.loads(v)
    mism = []

    def cmp(key, mine, tol=1e-12):
        theirs = NT.get(key)
        if theirs is None:
            mism.append((key, "missing in numbers.txt", mine)); return
        if isinstance(theirs, dict):
            for f in ("mean", "ci", "pos", "n"):
                if f in theirs:
                    a, b = np.atleast_1d(mine[f]), np.atleast_1d(theirs[f])
                    if np.max(np.abs(a - b)) > tol:
                        mism.append((key + "." + f, b.tolist(), a.tolist()))
        elif isinstance(theirs, str):
            if theirs != mine: mism.append((key, theirs, mine))
        elif abs(theirs - mine) > tol:
            mism.append((key, theirs, mine))

    for p in CR: cmp("M.contrasts." + p, CR[p])
    for p in verd: cmp("M.verdicts." + p, verd[p])
    for k in CellR:
        for a in CellR[k]: cmp(f"M.cells.{k}.{a}", dict(CellR[k][a], n=10))
    for a in share: cmp("M.gap_share_exploratory." + a, share[a])
    for a in ARMS: cmp("M.extinct." + a, sum(R[a][t]["extinct"] for t in tags))
    print("mismatches (key, numbers.txt, mine):", mism or "NONE (exact to 1e-12, incl. CIs under the registered rng)")
    print("verdicts:", verd)
    print("own-rng CIs:", {p: [round(c, 4) for c in CA[p]["ci"]] for p in CA})
    print("gap shares:", {a: round(v, 4) for a, v in share.items()}, "per-seed:", share_ps)

    print("\n== reviewer checks ==")
    rng = np.random.default_rng(7)
    d = V("sd4v_s25m01", "ill") - V("sd4v_fv", "ill")
    print("m01 - fv illness (paired): mean %.4f CI %s pos %d/10" % (d.mean(), np.round(boot_mean(d, rng), 4), (d > 0).sum()))
    d = V("sd4v_s25m03", "ill") - V("sd4v_s25m01", "ill")
    print("m03 - m01 illness (paired): mean %.4f CI %s pos %d/10" % (d.mean(), np.round(boot_mean(d, rng), 4), (d > 0).sum()))
    for a in EVO:
        sl = V(a, "sd_slope10")
        print(f"{a}: late-half s_sd slope per 10 gens mean {sl.mean():+.4f} (seeds >0: {(sl > 0).sum()}/10); "
              f"s_sd first late row {V(a, 'ssd_first_late').mean():.4f} -> last row {V(a, 'ssd_last').mean():.4f}")
    # neutral expectation of spread from identical founders after G generations: sd*sqrt(G)
    for a in EVO:
        print(f"{a}: neutral-drift-free mutational SD after 50/100 gens = {SDS[a]*math.sqrt(50):.3f}/{SDS[a]*math.sqrt(100):.3f}; "
              f"observed late s_sd {V(a, 's_sd_late').mean():.3f}")
    # within-arm correlation spread vs illness
    for a in EVO:
        print(f"{a}: across-seed r(s_sd_late, ill) = {np.corrcoef(V(a, 's_sd_late'), V(a, 'ill'))[0, 1]:+.2f}")
    # pooled across evolvable arms
    xs = np.concatenate([V(a, "s_sd_late") for a in EVO]); ys = np.concatenate([V(a, "ill") for a in EVO])
    print("pooled 30 evolvable runs: r(s_sd, ill) = %+.3f" % np.corrcoef(xs, ys)[0, 1])

    # main study (founders 0) for comparison, same readouts
    m_tags = [f"_b1s{i}" for i in range(10)]
    M = {a: {t: readrun(os.path.join(J, a + t)) for t in m_tags} for a in ("sd4v", "sd4v_fv", "sd4v_f0")}
    MV = lambda a, k: np.array([M[a][t][k] for t in m_tags])
    print("\nmain study founders s0:", sorted({M["sd4v"][t]["s0"] for t in m_tags}), "mask SD on s:",
          sorted({M["sd4v"][t]["sdmask"] for t in m_tags}))
    for k in ("s_sd_late", "ill", "end_s"):
        x, y = V("sd4v_s25m10", k), MV("sd4v", k)
        print(f"b16 m10 vs main sd4v {k}: {x.mean():.4f} vs {y.mean():.4f}; diff {x.mean()-y.mean():+.4f} "
              f"CI {np.round(boot_unpaired_diff(x, y, rng), 4)}")
    for a in ("sd4v_fv", "sd4v_f0"):
        x, y = V(a, "ill"), MV(a, "ill")
        print(f"control {a} ill: b16 {x.mean():.4f} vs main {y.mean():.4f}; diff {x.mean()-y.mean():+.4f} "
              f"CI {np.round(boot_unpaired_diff(x, y, rng), 4)}")
    sf_b16 = V("sd4v_s25m10", "ill").mean() - V("sd4v_fv", "ill").mean()
    sf_main = MV("sd4v", "ill").mean() - MV("sd4v_fv", "ill").mean()
    print(f"shortfall vs own fv: b16 m10 {sf_b16:.4f}, main sd4v {sf_main:.4f} (main 'B1 share' denominator 0.0921)")
    print("main sd4v per-seed s_sd_late:", np.round(MV("sd4v", "s_sd_late"), 3))
    print("main sd4v late-half s_sd slope/10 gen:", np.round(MV("sd4v", "sd_slope10"), 4))
    print("b16 m10 per-seed end_s:", np.round(V("sd4v_s25m10", "end_s"), 3))
    if os.environ.get("REDERIVE_JSON"):  # optional dump, only where the caller asks
        json.dump(out, open(os.environ["REDERIVE_JSON"], "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
