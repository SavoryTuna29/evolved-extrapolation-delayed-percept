"""Re-derive every number quoted in paper.md from the run outputs in runs/ (numpy; matplotlib only for --figs).

    python reproduce_numbers.py [--figs]     # prints each number with its paper label, writes numbers.json

It checks the SHA-256 of each frozen scorer against its registered value, runs them unchanged, runs the post-scoring
script analysis/sd_paper_extra.py, and collects outputs under these label prefixes:
  F.  b1_score.py --parts SD          batch 1 SD block (tags _b1s0.._b1s9), frozen with prereg/b1_batch1.md
  A.  b1a_score.py                    k = 8 addendum (tags _b1a000.._b1a099), frozen with prereg/b1a_k8_addendum.md
  B.  b1b_score.py                    addendum B, fixed-s controls (tags _b1s0.._b1s9), frozen with prereg/b1b_fixed_s_controls.md
  X.  analysis/sd_paper_extra.py      post-scoring numbers (s trajectories, within-population spread, recovery share)
  Y.  analysis/sd_xclass.py           exploratory cross-class check: core arms re-run on intel-1 (section 5b)
  D.  this script                     amd-3 determinism check: byte identity of 3 rerun jobs with their amd-1/2 twins
  M.  b16_score.py                    version 2: batch 16, mutation SD on s from calibrated founders (tags _b16s0.._b16s9),
                                      frozen with prereg/b16_spread_mutation.md; M.mancheck = its registered gate;
                                      M.X = analysis/b16_extra.py, exploratory post-scoring numbers
  C.  this script                     run counts and scorer hashes
A label such as [F.SD6] in the paper is a key of numbers.json. Interval values are {mean, ci: [2.5%, 97.5%], n}
(percentile bootstrap over seed tags, B 10000, seed 12345).
"""
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
REG = {"b1_score.py": "prereg/b1_batch1.sha256", "b1a_score.py": "prereg/b1a_k8_addendum.sha256",
       "readout_guard.py": "prereg/b1a_k8_addendum.sha256", "b1b_score.py": "prereg/b1b_fixed_s_controls.sha256",
       "sim/j2b5.py": "prereg/b1b_fixed_s_controls.sha256", "sim/sim2_b5.py": "prereg/b1b_fixed_s_controls.sha256",
       "b16_score.py": "prereg/b16_spread_mutation.sha256", "sim/j2b8.py": "prereg/b16_spread_mutation.sha256",
       "sim/cfg_guard.py": "prereg/b16_spread_mutation.sha256", "mancheck.py": "prereg/b16_spread_mutation.sha256"}
OUT = {}


def hash_match(path, reg_hash):
    """Version 2: the registered hashes were taken over the files as they were on the authors' Windows machine, some
    with CRLF line endings. A checkout may convert line endings, so a file is accepted if its raw bytes, its
    LF-normalised bytes or its CRLF form hash to the registered value. Returns the matching form or None."""
    raw = open(path, "rb").read()
    lf = raw.replace(b"\r\n", b"\n")
    for mode, b in (("raw", raw), ("lf", lf), ("crlf", lf.replace(b"\n", b"\r\n"))):
        if hashlib.sha256(b).hexdigest() == reg_hash:
            return mode
    return None


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def registered(name, regfile):
    for line in open(os.path.join(H, "..", regfile)):
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*").endswith(os.path.basename(name)):
            return parts[0]
    raise SystemExit(f"{name} not registered in {regfile}")


def run(args):
    subprocess.run([sys.executable] + args, cwd=H, check=True, stdout=subprocess.DEVNULL,
                   env=dict(os.environ, PYTHONIOENCODING="utf-8"))


def flat(prefix, d, depth=0):
    for k, v in d.items():
        key = f"{prefix}.{k}"
        if isinstance(v, dict) and not ({"mean", "ci"} <= set(v)) and depth < 3:
            flat(key, v, depth + 1)
        else:
            OUT[key] = v


def main():
    for name, reg in REG.items():
        h = sha(os.path.join(H, name))
        mode = hash_match(os.path.join(H, name), registered(name, reg))
        ok = mode is not None
        OUT[f"C.sha.{name}"] = dict(sha256=h, matches_registered=ok, match=mode)
        if not ok:
            raise SystemExit(f"{name} does not match its registered hash")
    run(["b1_score.py", "--parts", "SD", "--out", "runs/b1_score_SD.json"])
    flat("F", json.load(open(os.path.join(H, "runs", "b1_score_SD.json")))["SD"])
    run(["analysis/sd_paper_extra.py", "--root", "runs/j2live", "--out", "runs/sd_paper_extra.json"]
        + (["--figs", "../figs"] if "--figs" in sys.argv else []))
    flat("X", json.load(open(os.path.join(H, "runs", "sd_paper_extra.json"))))
    if os.path.exists(os.path.join(H, "runs", "j2live", "sd8v_b1a099")):
        run(["b1a_score.py", "--out", "runs/b1a_score.json"])
        flat("A", json.load(open(os.path.join(H, "runs", "b1a_score.json"))))
    if os.path.exists(os.path.join(H, "runs", "j2live", "sd2v_fv_b1s9")):  # B. addendum B (fixed-s controls)
        run(["b1b_score.py", "--out", "runs/b1b_score.json"])
        flat("B", json.load(open(os.path.join(H, "runs", "b1b_score.json"))))
    if os.path.exists(os.path.join(H, "runs", "j2live", "sd4v_f0_b16s9")):  # M. version 2, batch 16
        r = subprocess.run([sys.executable, "mancheck.py", os.path.join("..", "prereg", "mancheck_b16.json"), "--root", "runs/j2live"],
                           cwd=H, capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        OUT["M.mancheck"] = dict(passed=r.returncode == 0, lines=[ln for ln in r.stdout.splitlines() if not ln.startswith("PASS field")])
        run(["b16_score.py", "--out", "runs/b16_score.json"])
        flat("M", json.load(open(os.path.join(H, "runs", "b16_score.json"))))
        run(["analysis/b16_extra.py"])  # M.X: exploratory post-scoring numbers for section 5d (after red-team review v2-1)
        flat("M.X", json.load(open(os.path.join(H, "runs", "b16_extra.json"))))
    jd = os.path.join(H, "runs", "j2live")
    if os.path.isdir(os.path.join(H, "runs", "xclass_intel1")):  # Y. exploratory intel-1 cross-class check
        run(["analysis/sd_xclass.py"])
        flat("Y", json.load(open(os.path.join(H, "runs", "sd_xclass.json"))))
    b1b = ("sd4s_f0", "sd2s_f0", "sd2v_f0", "sd2v_fv")
    OUT["C.runs.b1"] = sum(1 for d in os.listdir(jd) if "_b1s" in d and not d.startswith(b1b))
    OUT["C.runs.b1b"] = sum(1 for d in os.listdir(jd) if "_b1s" in d and d.startswith(b1b))
    dc = os.path.join(H, "runs", "determinism_check")  # D. amd-3 (PIT) reruns of 3 addendum A jobs vs their amd-1/2 twins
    if os.path.isdir(dc):
        same = [open(os.path.join(dc, d, f), "rb").read() == open(os.path.join(jd, d[len("pitchk_"):], f), "rb").read()
                for d in sorted(os.listdir(dc)) for f in ("log.csv", "diag.csv")]
        OUT["D.amd3_files_identical"] = dict(identical=sum(same), of=len(same))
    OUT["C.runs.b1a"] = sum(1 for d in os.listdir(jd) if "_b1a" in d)
    OUT["C.runs.b16"] = sum(1 for d in os.listdir(jd) if "_b16s" in d)
    json.dump(OUT, open(os.path.join(H, "numbers.json"), "w"), indent=1, default=float)
    for k, v in OUT.items():
        print(k, json.dumps(v, default=float))


if __name__ == "__main__":
    main()
