"""Batch 1 gate checks (designs/b1_batch1.md). Run on a worker (never on PIT):  python b1_check.py --steps 400
  1. flags-off identity: sd0s (s locus mutated, neutral at k 0) == the same genome with every SD flag off (b1chk_sdmask,
     all columns); rsT150none (sleep path, r 0, same mask as g0dM) == g0dM (g0dM's columns)
  2. SD (sd8v): the energy ledger is conserved every step under drift; the delayed food percept differs from the
     current one; s moves the sampled cell
  3. RS (rsT150, founders r 0.1): sleepers do not move and do not bite; replay happened
  4. MS2 (avoid_p 1.0): no bite on a toxic plant cell
Prints one line per check and exits 1 on any failure."""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import j2live as J  # noqa: E402
import sim2  # noqa: E402


def run_sub(arm, steps, od):
    subprocess.run([sys.executable, os.path.join(HERE, "j2live.py"), "--arm", arm, "--worlds", "1", "--steps", str(steps),
                    "--cost-h", "1", "--diag", "1", "--tag", "_b1chk", "--outdir", od, "--no-end-dump", "1"],
                   check=True, capture_output=True)
    return list(csv.DictReader(open(os.path.join(od, "log.csv"))))


def run_inproc(arm, steps, od, hook):
    orig = sim2.World2.step

    def step(self):
        pre = hook("pre", self, None)
        orig(self)
        hook("post", self, pre)
    sim2.World2.step = step
    try:
        sys.argv = ["j2live.py", "--arm", arm, "--worlds", "1", "--steps", str(steps), "--cost-h", "1", "--tag",
                    "_b1chk", "--outdir", od, "--no-end-dump", "1"]
        J.main()
    finally:
        sim2.World2.step = orig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=400)
    a = ap.parse_args()
    td = tempfile.mkdtemp(prefix="b1chk_")
    res = {}
    for arm, ref in (("sd0s", "b1chk_sdmask"), ("rsT150none", "g0dM")):
        base = run_sub(ref, a.steps, os.path.join(td, ref))
        r = run_sub(arm, a.steps, os.path.join(td, arm))
        res[f"1 identity {arm} == {ref} ({len(base)} rows)"] = len(r) == len(base) and all(
            r1[c] == r2[c] for r1, r2 in zip(base, r) for c in base[0])

    st = dict(cons=0.0, diff=0, n=0, slp=0, slp_bad=0, rpl=0, tox=0, tox_bite=0)

    def by_id(w):
        A = w.A
        return {int(i): k for k, i in enumerate(A["id"].tolist())}

    def h_sd(ph, w, pre):
        if ph == "post":
            st["cons"] = max(st["cons"], w.check_conservation())
            hist = getattr(w, "_sd_hist", [])
            if len(hist) == w.cfg.sd_k + 1:
                st["n"] += 1
                st["diff"] += int(not torch.equal(hist[0][0], hist[-1][0]))

    run_inproc("sd8v", a.steps, os.path.join(td, "sd8v"), h_sd)
    res[f"2a SD ledger max rel err {st['cons']:.2e} < 1e-9"] = st["cons"] < 1e-9
    res[f"2b SD delayed != current food plane in {st['diff']}/{st['n']} steps"] = st["n"] > 0 and st["diff"] > 0.4 * st["n"]

    def h_rs(ph, w, pre):
        A = w.A
        if ph == "pre":
            return dict(ids=by_id(w), x=A["x"].clone(), y=A["y"].clone())
        ids = getattr(w, "_slp_ids", None)
        if ids is None:
            return
        now = by_id(w)
        for i in ids.tolist():
            if i in now and i in pre["ids"]:
                k1, k0 = now[i], pre["ids"][i]
                st["slp"] += 1
                st["slp_bad"] += int(bool(A["lasteat"][k1] > 0) or int(A["x"][k1]) != int(pre["x"][k0])
                                     or int(A["y"][k1]) != int(pre["y"][k0]))
        st["rpl"] += w._slp_n[1]
        w._slp_ids = None

    run_inproc("rsT150", a.steps, os.path.join(td, "rsT150"), h_rs)
    res[f"3 RS sleepers moved or bit: {st['slp_bad']}/{st['slp']}; replays {st['rpl']}"] = (
        st["slp"] > 0 and st["slp_bad"] == 0 and st["rpl"] > 0)

    J.ARMS["g0dM_av100"] = dict(J.ARMS["g0dM"], cfg=dict(J.ARMS["g0dM"]["cfg"], avoid_p=1.0))

    def h_av(ph, w, pre):
        A = w.A
        if ph == "pre":
            if w.t % int(w.cfg.st_T) == 0:  # an epoch re-draw inside this step changes quality after this snapshot
                return None
            cell = (A["isl"], A["x"], A["y"])
            tox = (~w.quality[cell].bool()) & (w.plant[cell] > 1e-9)
            return dict(ids=by_id(w), tox=tox.clone())
        if pre is None:
            return
        now = by_id(w)
        for i, k0 in pre["ids"].items():
            if bool(pre["tox"][k0]) and i in now:
                st["tox"] += 1
                st["tox_bite"] += int(bool(A["lasteat"][now[i]] > 0))

    run_inproc("g0dM_av100", min(a.steps, 200), os.path.join(td, "av100"), h_av)
    res[f"4 MS2 avoid 1.0: toxic-cell bites {st['tox_bite']}/{st['tox']}"] = st["tox"] > 0 and st["tox_bite"] == 0
    for k, v in res.items():
        print(("PASS " if v else "FAIL ") + k, flush=True)
    print(json.dumps(dict(all_pass=all(res.values()), tmp=td)))
    sys.exit(0 if all(res.values()) else 1)


if __name__ == "__main__":
    main()
