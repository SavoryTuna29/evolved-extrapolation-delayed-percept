"""Independent re-derivation of version-2 (section 5d) numbers from shipped logs. Reads only log.csv / config.json.
Usage: python check_v2.py <repo>"""
import csv, json, os, sys
import numpy as np

R = os.path.join(sys.argv[1], "repro", "runs", "j2live")
T16 = [f"_b16s{i}" for i in range(10)]
T1 = [f"_b1s{i}" for i in range(10)]


def load(run):
    rs = list(csv.DictReader(open(os.path.join(R, run, "log.csv"))))
    out = {}
    for k in ("t", "gen", "s", "s_sd", "ill"):
        out[k] = np.array([float(r[k]) if r[k] not in ("", "nan") else np.nan for r in rs])
    return out


def late(d, k):
    m = d["t"] >= d["t"][-1] / 2
    return np.nanmean(d[k][m])


arms16 = ["sd4v_s25m10", "sd4v_s25m03", "sd4v_s25m01", "sd4v_fv", "sd4v_f0"]
D = {a: [load(a + t) for t in T16] for a in arms16}
M = {a: [load(a + t) for t in T1] for a in ("sd4v", "sd4v_fv", "sd4v_f0")}
rng = np.random.default_rng(7)


def boot(x):
    x = np.asarray(x)
    b = x[rng.integers(0, len(x), (20000, len(x)))].mean(1)
    return round(float(x.mean()), 4), [round(float(np.percentile(b, 2.5)), 4), round(float(np.percentile(b, 97.5)), 4)], int((x > 0).sum())


def per(a, k, src=D):
    return np.array([late(d, k) for d in src[a]])


ends = {a: np.array([d["s"][-1] for d in D[a]]) for a in arms16}
print("P-1 spread m10-m01", boot(per("sd4v_s25m10", "s_sd") - per("sd4v_s25m01", "s_sd")))
print("P-2 ill m10-m01", boot(per("sd4v_s25m10", "ill") - per("sd4v_s25m01", "ill")))
print("P-3 spread m03-m01", boot(per("sd4v_s25m03", "s_sd") - per("sd4v_s25m01", "s_sd")))
print("P-4 end_s m01", boot(ends["sd4v_s25m01"]))
for a in arms16:
    print(a, "end_s %.4f s_sd_late %.4f ill %.4f" % (ends[a].mean(), per(a, "s_sd").mean(), per(a, "ill").mean()),
          "t_end mean %.0f" % np.mean([d["t"][-1] for d in D[a]]))
f0, fv = per("sd4v_f0", "ill").mean(), per("sd4v_fv", "ill").mean()
for a in arms16[:3]:
    print("gap share", a, round((f0 - per(a, "ill").mean()) / (f0 - fv), 4))
print("m01 - fv ill", boot(per("sd4v_s25m01", "ill") - per("sd4v_fv", "ill")))
print("founders row0 s", {a: sorted({round(d["s"][0], 6) for d in D[a]}) for a in arms16})
print("founders row0 s_sd", {a: sorted({round(d["s_sd"][0], 6) for d in D[a]}) for a in arms16})


def traj(ds):
    out = []
    for b in range(0, 110, 10):
        v = [np.nanmean(d["s_sd"][(d["gen"] >= b) & (d["gen"] < b + 10)]) for d in ds if ((d["gen"] >= b) & (d["gen"] < b + 10)).any()]
        out.append(round(float(np.mean(v)), 3) if v else None)
    return out


print("traj m10", traj(D["sd4v_s25m10"]))
print("traj m03", traj(D["sd4v_s25m03"]))
print("traj m01", traj(D["sd4v_s25m01"]))
print("traj main sd4v", traj(M["sd4v"]))
sl = []
for d in D["sd4v_s25m10"]:
    m = d["t"] >= d["t"][-1] / 2
    sl.append(np.polyfit(d["gen"][m], d["s_sd"][m], 1)[0] * 10)
print("late slope m10", boot(sl), "neg", int((np.array(sl) < 0).sum()))
print("last row s_sd m10", round(float(np.mean([d["s_sd"][-1] for d in D["sd4v_s25m10"]])), 4),
      "per seed", [round(d["s_sd"][-1], 3) for d in D["sd4v_s25m10"]])
# m01 late slope
sl1 = []
for d in D["sd4v_s25m01"]:
    m = d["t"] >= d["t"][-1] / 2
    sl1.append(np.polyfit(d["gen"][m], d["s_sd"][m], 1)[0] * 10)
print("late slope m01", boot(sl1))
# m10 illness late slope
sli = []
for d in D["sd4v_s25m10"]:
    m = d["t"] >= d["t"][-1] / 2
    sli.append(np.polyfit(d["gen"][m], d["ill"][m], 1)[0] * 10)
print("late ill slope m10", boot(sli))
for a in arms16[:3]:
    print("within-arm r(s_sd, ill)", a, round(float(np.corrcoef(per(a, "s_sd"), per(a, "ill"))[0, 1]), 3))


def unp(x, y):
    bx = x[rng.integers(0, len(x), (20000, len(x)))].mean(1) - y[rng.integers(0, len(y), (20000, len(y)))].mean(1)
    return round(float(x.mean() - y.mean()), 4), [round(float(np.percentile(bx, 2.5)), 4), round(float(np.percentile(bx, 97.5)), 4)]


print("xbatch s_sd", unp(per("sd4v_s25m10", "s_sd"), per("sd4v", "s_sd", M)))
print("xbatch ill", unp(per("sd4v_s25m10", "ill"), per("sd4v", "ill", M)))
print("xbatch ill fv", unp(per("sd4v_fv", "ill"), per("sd4v_fv", "ill", M)))
print("xbatch ill f0", unp(per("sd4v_f0", "ill"), per("sd4v_f0", "ill", M)))
print("shortfall b16 m10-fv %.4f main sd4v-fv %.4f" % (per("sd4v_s25m10", "ill").mean() - fv,
                                                       per("sd4v", "ill", M).mean() - per("sd4v_fv", "ill", M).mean()))
print("main sd4v s_sd_late %.4f ill %.4f" % (per("sd4v", "s_sd", M).mean(), per("sd4v", "ill", M).mean()))
# share of b16 shortfall removed by SD 0.01
print("share of m10 shortfall removed by m01", round((per("sd4v_s25m10", "ill").mean() - per("sd4v_s25m01", "ill").mean()) /
                                                     (per("sd4v_s25m10", "ill").mean() - fv), 3))
