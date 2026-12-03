# Pre-registrations
- `b1_batch1.md` + `b1_batch1.sha256`: the batch 1 pre-registration, frozen 2026-12-02 before any scored run (code
  commit 7d4a678, frozen at b7d62fb). This paper uses its SD block (section 1). The other blocks (RS, ETA, MS2, GK,
  TSH) are other experiments and are not reported here.
- `b1_deviations.md`: dated deviations for batch 1. D1 concerns the MS2 block, not SD. The reporting rulings at its
  end include SD-1 stays a MISS.
- `b1a_k8_addendum.md` + `b1a_k8_addendum.sha256`: addendum A (k = 8, 100 new seeds), frozen 2026-12-02 (commit
  809283d) before any of its runs.
- `b1b_fixed_s_controls.md` + `b1b_fixed_s_controls.sha256` + `b1b_RESULTS.md`: addendum B (fixed-s controls),
  frozen 2026-12-02 (commit bf5f268) before any of its runs. Its registered queue files are in `../repro/runs/`.
- `b1b_deviations.md`: the dated corrections to addendum B's framing (after red-team review 2).
- `TIMELINE.md`: freeze commits and run windows for the main study, both addenda and (version 2) batch 16.
- Version 2: `b16_spread_mutation.md` + `.sha256` (batch 16, frozen 2026-12-03, commit 8c2d6f0, before any of its
  runs), `b16_RESULTS.md`, `b16_deviations.md`, `mancheck_b16.json` (registered manipulation-check spec),
  `b16_smoke/` (pre-freeze smoke runs and the byte check), `PREREG_CHECKLIST.md` (the stricter protocol),
  `runner_logs_v2/` (PIT runner log; the withdrawn nucbox pool log).
- `run_hosts.csv`: the host of every shipped run, from the queue logs.

Machine names. The frozen files keep the original names: `nucbox` is amd-1 and `laptop` is amd-2 (the AMD
determinism class), `msi` is the Intel class (intel-1), and `PIT` is amd-3 (Ryzen 7 9800X3D), which ran 16 of the 40
addendum B runs. amd-3 joins the AMD class on the evidence in `../repro/runs/determinism_check/`: three addendum A
jobs re-run on amd-3 are byte-identical to their amd-1/amd-2 originals (log.csv and diag.csv).
Addendum A runs started at workers checked out at later commits (5cf667a, 68f8893) of the research repository; the
simulator files are byte-identical at all of these commits (`git diff 809283d 68f8893 -- sim2.py j2live.py expR.py
f1_crossing.py r9_arena.py sim.py archive.py` is empty). Addendum B: 2 pool jobs ran at the freeze commit and 22 at
the later commit 83f50c6; j2b5.py, sim2_b5.py, sim2.py and b1_score.py are identical at both.

Note (version 2): files registered in a `.sha256` as `designs/<name>` are shipped here as `prereg/<name>`; files registered
by bare name (scorers, simulator, `mancheck.py`) are in `repro/` or `repro/sim/`. `repro/reproduce_numbers.py` checks them.
